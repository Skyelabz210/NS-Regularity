"""Exercise the control branch's trusted verifier against immutable Git fixtures."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

import gate


class TreeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name)
        self.git("init", "-q")
        self.git("config", "user.name", "Fixture")
        self.git("config", "user.email", "fixture@example.invalid")
        self.write("work/old.py", "n=1\n")
        self.write("historic/legacy.py", "n=float(1)\n")
        self.base = self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-C", self.repo, *args]).decode().strip()

    def write(self, path, data):
        dest = self.repo / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(data)

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def test_added_renamed_and_dirty_worktree(self):
        self.git("mv", "work/old.py", "work/renamed.py")
        self.write("work/new.py", "x=float(1)\n")
        head = self.commit()
        self.write("work/new.py", "x=1\n")
        result = gate.preflight(self.repo, self.base, head, ["work"])
        files = {row["path"]: row for row in result["changes"]}
        self.assertEqual(set(files), {"work/old.py", "work/renamed.py", "work/new.py"})
        self.assertIsNone(files["work/old.py"]["candidate_blob"])
        self.assertEqual(files["work/new.py"]["source_review_hits"], [1])
        self.assertTrue(result["requires_source_review"])

    def test_stays_within_file_ownership(self):
        self.git("mv", "historic/legacy.py", "work/moved.py")
        with self.assertRaisesRegex(gate.GateError, "outside ticket"):
            gate.preflight(self.repo, self.base, self.commit(), ["work"])

    def test_nested_toolchain_change(self):
        self.write("work/lean-toolchain", "nightly\n")
        with self.assertRaisesRegex(gate.GateError, "controller-owner"):
            gate.preflight(self.repo, self.base, self.commit(), ["work"])

    def test_control_code_reserved(self):
        self.write("research/control/gate.py", "# replaced\n")
        with self.assertRaisesRegex(gate.GateError, "controller-owner"):
            gate.preflight(self.repo, self.base, self.commit(), ["research"])

    def test_symlink_rejected(self):
        (self.repo / "work/shortcut").symlink_to("../historic")
        with self.assertRaisesRegex(gate.GateError, "symlink"):
            gate.preflight(self.repo, self.base, self.commit(), ["work"])

    def test_invalid_revision_and_git_error(self):
        for bad in ("HEAD", "f" * 40):
            with self.subTest(bad=bad), self.assertRaises(gate.GateError):
                gate.preflight(self.repo, self.base, bad, ["work"])

    def test_missing_lean_is_infra(self):
        cli = Path(gate.__file__).resolve()
        result = subprocess.run([sys.executable, cli, "--repo", self.repo,
                                 "--base", self.base, "--candidate", self.base, "lean",
                                 "--package", ".", "--pin", "leanprover/lean4:v4.27.0-rc1",
                                 "--lean-bin", self.repo / "absent", "--lean-sha256", "0"*64,
                                 "--module", "A", "--pair", "A.demo", "A.demo"], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["status"], "infra_blocked")


class AuditTests(unittest.TestCase):
    def test_axiom_reports(self):
        self.assertEqual(gate.parse_axioms("F", b"'F' does not depend on any axioms\n"), [])
        self.assertEqual(gate.parse_axioms("F", b"'F' depends on axioms: [propext,\n Quot.sound]\n"),
                         ["Quot.sound", "propext"])
        for bad in (b"", b"'F' depends on axioms: [sorryAx]\n", b"'G' does not depend on any axioms",
                    b"Lean version 4.27.0", b"'F' depends on axioms: [X, X]"):
            with self.subTest(bad=bad), self.assertRaises(gate.GateError):
                gate.parse_axioms("F", bad)

    def test_per_declaration_approval_and_type(self):
        def view(mapping):
            return {"declarations": {k: {"axioms": v} for k, v in mapping.items()}}
        old = view({"A": {"X": "X : True"}, "B": {}})
        approval = "X=" + hashlib.sha256(b"X : True").hexdigest()
        for new, permit in (({"A": {"X": "X : False"}, "B": {}}, [approval]),
                            ({"A": {}, "B": {"X": "X : True"}}, [])):
            with self.assertRaises(gate.GateError):
                gate.compare(old, view(new), [("A", "A"), ("B", "B")], permit)
        gate.compare(old, view({"A": {}, "B": {"X": "X : True"}}),
                     [("A", "A"), ("B", "B")], [approval])

    def test_dependency_digest_and_symlinks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "A.olean").write_bytes(b"fixture")
            expected = hashlib.sha256(b"A.olean\0" + hashlib.sha256(b"fixture").digest()).hexdigest()
            self.assertEqual(gate.deps(root, expected), expected)
            with self.assertRaisesRegex(gate.GateError, "digest mismatch"):
                gate.deps(root, "0"*64)
            (root / "B.olean").symlink_to("A.olean")
            with self.assertRaisesRegex(gate.GateError, "nonregular"):
                gate.deps(root, expected)


if __name__ == "__main__":
    unittest.main()
