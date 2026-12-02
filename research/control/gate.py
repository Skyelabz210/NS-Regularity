#!/usr/bin/env python3
"""Trusted controller-side Git preflight and isolated Lean axiom comparison."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


class GateError(Exception):
    pass


class InfrastructureError(GateError):
    pass


def require(test, message):
    if not test:
        raise GateError(message)


def run(argv, cwd=None, env=None, stdin=None):
    try:
        result = subprocess.run(argv, cwd=cwd, env=env, input=stdin,
                                capture_output=True, timeout=300, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise InfrastructureError(str(exc)) from exc
    if result.returncode:
        detail = (result.stderr + result.stdout).decode(errors="replace")[-3000:]
        raise GateError(f"{argv[0]} exited {result.returncode}: {detail}")
    return result.stdout


def digest(data):
    return hashlib.sha256(data).hexdigest()


def clean_path(path):
    require(isinstance(path, str) and path and "\\" not in path and
            all(ord(ch) >= 32 and ord(ch) != 127 for ch in path) and
            all(part not in ("", ".", "..") and part.lower() != ".git"
                for part in path.split("/")), f"unsafe path {path!r}")
    return path


def git(repo, *args):
    # The controller supplies a dedicated local object store. Disable replace
    # objects and inherited repository selectors when checking its contents.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return run(["git", "--no-replace-objects", "-C", str(repo), *args], env=env)


def tree(repo, rev):
    require(re.fullmatch(r"[0-9a-f]{40}([0-9a-f]{24})?", rev), "full commit SHA required")
    require(git(repo, "cat-file", "-t", rev) == b"commit\n", "expected a commit object")
    rows = {}
    for record in git(repo, "ls-tree", "-rz", "--full-tree", rev).split(b"\0"):
        if not record:
            continue
        meta, name = record.split(b"\t", 1)
        mode, kind, sha = meta.decode("ascii").split()
        path = clean_path(name.decode("utf-8"))
        rows[path] = (mode, kind, sha)
    return rows


def regular(row):
    return row[0] in ("100644", "100755") and row[1] == "blob"


def blob(repo, rows, path):
    require(path in rows and regular(rows[path]), f"expected regular file {path}")
    return git(repo, "cat-file", "blob", rows[path][2])


def under(path, root):
    return path == root or path.startswith(root + "/")


PROTECTED = (".github", "research/control")
TRUSTED_NAMES = {"AGENTS.md", "lean-toolchain", "lake-manifest.json", "lakefile.lean",
                 "lakefile.toml", ".gitattributes", ".gitmodules"}
PATTERNS = {
    ".lean": r"\b(sorry|admit|axiom|Float|Float32)\b",
    ".rs": r"\b(f32|f64)\b",
    ".py": r"\b(float|complex)\b|\b\d+\.\d+\b",
}


def preflight(repo, base, candidate, owned):
    require(owned, "at least one controller-approved owned path required")
    owned = [clean_path(p) for p in owned]
    before, after = tree(repo, base), tree(repo, candidate)
    changes = []
    for path in sorted(set(before) | set(after)):
        old, new = before.get(path), after.get(path)
        if old == new:
            continue
        require(any(under(path, root) for root in owned), f"outside ticket ownership: {path}")
        require(not any(under(path, root) for root in PROTECTED) and
                not set(path.split("/")) & TRUSTED_NAMES, f"requires controller-owner review: {path}")
        require(all(regular(row) for row in (old, new) if row), f"symlink or gitlink change: {path}")
        change = {"path": path, "base_blob": old[2] if old else None,
                  "candidate_blob": new[2] if new else None}
        pattern = PATTERNS.get(Path(path).suffix)
        if pattern and new:
            source = blob(repo, after, path).decode("utf-8")
            change["source_review_hits"] = [
                i for i, line in enumerate(source.splitlines(), 1) if re.search(pattern, line)
            ]
        changes.append(change)
    return {"changes": changes, "source_scan_only": True,
            "requires_source_review": any(c.get("source_review_hits") for c in changes)}


NAME = r"[A-Za-z_][A-Za-z_0-9']*(?:\.[A-Za-z_][A-Za-z_0-9']*)*"


def parse_axioms(name, output):
    message = output.decode().strip()
    if message == f"'{name}' does not depend on any axioms":
        return []
    match = re.fullmatch(rf"'{re.escape(name)}' depends on axioms:\s*\[([^\]]+)\]", message)
    require(match, f"unrecognized axiom report for {name}: {message[:300]}")
    names = [s.strip() for s in match[1].split(",")]
    require(all(re.fullmatch(NAME, s) for s in names) and len(names) == len(set(names)),
            "unsupported or ambiguous axiom name")
    require("sorryAx" not in names, f"{name} uses sorryAx")
    return sorted(names)


def deps(path, expected):
    if path is None:
        require(expected is None, "dependency digest requires a dependency directory")
        return None
    require(path.is_dir() and not path.is_symlink(), "invalid dependency root")
    h = hashlib.sha256()
    def walk_error(error):
        raise error
    for root, dirs, files in os.walk(path, onerror=walk_error):
        dirs.sort()
        for d in dirs:
            require(not (Path(root) / d).is_symlink(), "symlink in dependency directory")
        for file in sorted(files):
            p = Path(root) / file
            require(not p.is_symlink() and p.is_file(), f"nonregular dependency {p}")
            name = clean_path(p.relative_to(path).as_posix())
            with p.open("rb") as stream:
                h.update(name.encode() + b"\0" + hashlib.file_digest(stream, "sha256").digest())
    require(h.hexdigest() == expected, "immutable dependency bundle digest mismatch")
    return h.hexdigest()


def audit_snapshot(repo, rev, package, modules, names, pin, binary, dep_path):
    rows = tree(repo, rev)
    prefix = "" if package == "." else clean_path(package) + "/"
    require(blob(repo, rows, prefix + "lean-toolchain").decode().strip() == pin, "toolchain pin mismatch")
    require(all(re.fullmatch(NAME, s) for s in [*modules, *names]), "invalid Lean module or declaration")
    if dep_path:
        for path in rows:
            if path.startswith(prefix) and path.endswith(".lean"):
                compiled = path[len(prefix):-5] + ".olean"
                require(not (dep_path / compiled).exists(), f"cached project module {compiled}")
    with tempfile.TemporaryDirectory(prefix="ns-axioms-") as private:
        env = {k: v for k, v in os.environ.items() if not k.startswith(("LEAN_", "LAKE_", "ELAN_"))}
        env.update({"ELAN_TOOLCHAIN": pin, "LEAN_PATH": private + (
            os.pathsep + str(dep_path.resolve()) if dep_path else "")})
        version = run([str(binary), "--version"], cwd=private, env=env).decode().strip()
        require(re.search(r"\bversion " + re.escape(pin.split(":v")[1]) + r"(?=[, )]|$)", version),
                f"wrong Lean binary version: {version}")
        for mod in modules:
            sub = mod.replace(".", "/")
            path = Path(private) / (sub + ".lean")
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(blob(repo, rows, prefix + sub + ".lean"))
            run([str(binary), "-o", sub + ".olean", sub + ".lean"], cwd=private, env=env)
        imports = "".join(f"import {mod}\n" for mod in modules)
        def probe(query):
            return run([str(binary), "--stdin"], cwd=private, env=env,
                       stdin=(imports + query + "\n").encode())
        reports = {}
        for name in names:
            axioms = parse_axioms(name, probe(f"#print axioms {name}"))
            reports[name] = {
                "signature": probe(f"#check @{name}").decode().strip(),
                "axioms": {ax: probe(f"#check @{ax}").decode().strip() for ax in axioms},
            }
        return {"version": version, "declarations": reports}


def compare(base_report, candidate_report, pairs, allow):
    for old, new in pairs:
        old_ax = base_report["declarations"][old]["axioms"]
        new_ax = candidate_report["declarations"][new]["axioms"]
        for ax, signature in new_ax.items():
            if ax in old_ax:
                require(signature == old_ax[ax], f"changed type of baseline assumption {ax}")
            else:
                permitted = ax + "=" + digest(signature.encode())
                require(permitted in allow, f"new unapproved assumption {ax} in {new}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--base", required=True)
    parser.add_argument("--candidate", required=True)
    sub = parser.add_subparsers(dest="gate", required=True)
    pre = sub.add_parser("preflight")
    pre.add_argument("--owned", action="append", required=True)
    lean = sub.add_parser("lean")
    lean.add_argument("--package", required=True)
    lean.add_argument("--pin", required=True)
    lean.add_argument("--lean-bin", type=Path, required=True)
    lean.add_argument("--lean-sha256", required=True)
    lean.add_argument("--module", action="append", required=True, help="local dependency-first compilation order")
    lean.add_argument("--base-module", action="append", help="defaults to candidate module list")
    lean.add_argument("--pair", nargs=2, action="append", required=True, metavar=("OLD", "NEW"))
    lean.add_argument("--allow-axiom", action="append", default=[], metavar="NAME=SIGNATURE_SHA256")
    lean.add_argument("--deps", type=Path)
    lean.add_argument("--deps-sha256")
    args = parser.parse_args()
    report = {"gate": args.gate, "baseline": args.base, "candidate": args.candidate}
    try:
        if args.gate == "preflight":
            report.update(preflight(args.repo, args.base, args.candidate, args.owned))
            report["status"] = "requires_review" if report["requires_source_review"] else "passed_preflight"
        else:
            require(re.fullmatch(r"leanprover/lean4:v4\.\d+\.\d+(?:-rc\d+)?", args.pin),
                    "immutable tagged Lean toolchain required")
            if not args.lean_bin.is_file() or (args.deps and not args.deps.is_dir()):
                raise InfrastructureError("pinned Lean executable or dependency bundle unavailable")
            require(args.lean_bin.is_absolute() and not args.lean_bin.is_symlink() and
                    not args.lean_bin.resolve().is_relative_to(args.repo.resolve()),
                    "expected supervisor-provisioned Lean binary outside candidate checkout")
            with args.lean_bin.open("rb") as file:
                actual = hashlib.file_digest(file, "sha256").hexdigest()
            require(actual == args.lean_sha256, "Lean binary hash mismatch")
            if args.deps:
                require(not args.deps.resolve().is_relative_to(args.repo.resolve()), "dependencies inside candidate")
            report.update(pin=args.pin, lean_sha256=actual, deps_sha256=deps(args.deps, args.deps_sha256))
            old, new = zip(*args.pair)
            for label, rev, mods, names in (("base_audit", args.base, args.base_module or args.module, old),
                                            ("candidate_audit", args.candidate, args.module, new)):
                report[label] = audit_snapshot(args.repo, rev, args.package, mods, names, args.pin,
                                               args.lean_bin, args.deps)
            compare(report["base_audit"], report["candidate_audit"], args.pair, args.allow_axiom)
            report["status"] = "verified_named_axioms"
    except InfrastructureError as error:
        report.update(status="infra_blocked", error=str(error))
    except (GateError, OSError, ValueError) as error:
        report.update(status="check_failed", error=str(error))
    print(json.dumps(report, sort_keys=True))
    return int(report["status"] not in ("passed_preflight", "verified_named_axioms"))


if __name__ == "__main__":
    sys.exit(main())
