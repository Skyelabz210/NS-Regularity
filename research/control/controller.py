#!/usr/bin/env python3
"""Single-writer Git ledger. Workers submit JSON. Only the controller moves the ref."""
import argparse
import copy
import hashlib
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

BRANCH = "codex/ns-research-control-v1"
REF = "refs/heads/" + BRANCH
ROOT = "research/control"
LEDGER = ROOT + "/ledger.json"
REPOS = {"NS-Regularity", "Theory-of-the-One", "ns-lean", "NS-3D-solver_n32-ntt6"}
SCIENCE = {"OPEN", "SCOPED_RESULT", "REFUTED"}
CHECKS = {"PASS", "FAIL", "INFRA_BLOCKED", "NOT_RUN"}


class Reject(ValueError):
    pass


def need(ok, message):
    if not ok:
        raise Reject(message)


def dump(value):
    return (json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(",", ":"),
                       allow_nan=False) + "\n").encode("ascii")


def digest(value):
    return hashlib.sha256(dump(value)).hexdigest()


def hexstr(s, size):
    return isinstance(s, str) and re.fullmatch("[0-9a-f]{%d}" % size, s) is not None


def nonempty(s):
    return isinstance(s, str) and bool(s.strip())


def natural(n):
    return type(n) is int and n >= 0


def identifier(s):
    return isinstance(s, str) and re.fullmatch("[a-z0-9][a-z0-9._-]{0,95}", s) is not None


def safe_path(p):
    return isinstance(p, str) and all(re.fullmatch(r"[A-Za-z0-9_.-]+", s) and
        s not in ("", ".", "..", ".git") for s in p.split("/"))


def fresh():
    return {"format": 1, "tickets": {}, "events": {}, "last_time": 0}


def add(state, name, spec):
    need(identifier(name) and name not in state["tickets"], "duplicate or invalid ticket")
    for key in ("statement", "hypotheses", "inputs", "normalization", "method", "next_question"):
        need(nonempty(spec.get(key)), "missing " + key)
    need(spec.get("repo") in REPOS and all(hexstr(spec.get(k), 40) for k in ("baseline", "candidate")), "bad source pins")
    need(isinstance(spec.get("command"), list) and spec["command"] and all(nonempty(s) for s in spec["command"]), "command")
    need(isinstance(spec.get("paths"), list) and all(safe_path(p) for p in spec["paths"]), "invalid ownership")
    need(all(natural(spec.get(k)) and spec[k] > 0 for k in ("attempts", "strategies")), "invalid budgets")
    key = digest({k: spec[k] for k in ("repo", "baseline", "candidate", "statement", "hypotheses", "inputs", "normalization", "method", "command")})
    need(all(t["key"] != key for t in state["tickets"].values()), "duplicate experiment")
    state["tickets"][name] = {"spec": spec, "key": key, "version": 1, "state": "queued",
        "science": "OPEN", "engineering": "NOT_RUN", "attempts_left": spec["attempts"],
        "strategies_left": spec["strategies"], "history": []}


def overlap(a, b):
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def verify_receipt(receipt, ticket, worker):
    s = ticket["spec"]
    for k in ("statement", "hypotheses", "baseline", "candidate", "repo", "command",
              "inputs", "normalization"):
        need(receipt.get(k) == s[k], "receipt differs from ticket: " + k)
    need(receipt.get("worker") == worker and receipt.get("key") == ticket["key"], "receipt identity")
    for k in ("toolchain", "checker", "output", "result", "observations", "limits", "next_fork"):
        need(nonempty(receipt.get(k)), "receipt missing " + k)
    deps = receipt.get("dependencies")
    need(isinstance(deps, dict) and deps and all(safe_path(p) and hexstr(h, 64) for p,h in deps.items()), "dependency hashes")
    need(nonempty(receipt.get("input_artifact")) and hexstr(receipt.get("input_sha256"), 64), "input artifact")
    need(hexstr(receipt.get("output_sha256"), 64) and
         hashlib.sha256(receipt["output"].encode()).hexdigest() == receipt["output_sha256"], "stdout digest")
    need(receipt.get("science") in SCIENCE and receipt.get("engineering") in CHECKS, "receipt status")
    need(receipt["science"] == "OPEN" or receipt["engineering"] == "PASS", "unsupported science status")
    if receipt["science"] == "REFUTED":
        need(nonempty(receipt.get("counterexample")), "exact witness required")
    need(isinstance(receipt.get("cost"), dict) and receipt["cost"] and all(
        nonempty(k) and natural(v) for k,v in receipt["cost"].items()), "costs")


def step(prior, event, now, make_token=lambda: secrets.token_hex(16)):
    """Pure transition except for explicit clock/token injection. Failures leave prior intact."""
    state = copy.deepcopy(prior)
    eid = event["id"]
    need(identifier(eid), "event identifier")
    fingerprint = digest(event)
    if eid in state["events"]:
        old = state["events"][eid]
        need(old["hash"] == fingerprint, "event identifier reused with different content")
        return state, old["result"], {}
    need(natural(now) and now >= state["last_time"], "controller clock went backwards")
    op = event["op"]
    if op == "dispatch":
        worker = event["worker"]
        need(identifier(worker), "invalid worker")
        live = [t for t in state["tickets"].values() if t["state"] == "leased" and t["lease"]["until"] > now]
        need(all(t["lease"]["worker"] != worker for t in live), "worker already has a live lease")
        ready = [(name, t) for name, t in sorted(state["tickets"].items())
                 if (t["state"] == "queued" or (t["state"] == "leased" and t["lease"]["until"] <= now))
                 and not any(t["spec"]["repo"] == other["spec"]["repo"] and
                     any(overlap(a, b) for a in t["spec"]["paths"] for b in other["spec"]["paths"]) for other in live)]
        need(ready, "no eligible discovery work")
        name, selected = ready[0]
        event = {**event, "ticket": name, "version": selected["version"]}
        op = "claim"
    else:
        name = event["ticket"]
    files = {}
    if op == "enqueue":
        add(state, name, event["spec"])
        t = state["tickets"][name]
    else:
        t = state["tickets"][name]
        need(natural(event.get("version")) and t["version"] == event["version"], "stale ticket version")
        if op == "claim":
            worker, ttl = event["worker"], event["ttl"]
            need(identifier(worker) and natural(ttl) and 1 <= ttl <= 86400, "invalid lease")
            need(t["state"] == "queued" or (t["state"] == "leased" and now >= t["lease"]["until"]), "not available")
            for other in state["tickets"].values():
                if other is t or other["state"] != "leased" or other["lease"]["until"] <= now:
                    continue
                need(other["lease"]["worker"] != worker, "worker already has a live lease")
                if t["spec"]["repo"] == other["spec"]["repo"]:
                    need(not any(overlap(a,b) for a in t["spec"]["paths"] for b in other["spec"]["paths"]), "write ownership conflict")
            t.update(state="leased", lease={"worker": worker, "until": now + ttl, "token": make_token()})
        elif op == "submit":
            lease = t.get("lease", {})
            need(t["state"] == "leased" and lease.get("token") == event["token"] and
                 lease["worker"] == event["worker"] and now < lease["until"], "expired or stale lease")
            r = event["receipt"]
            verify_receipt(r, t, event["worker"])
            rid = digest(r)
            files[ROOT + "/receipts/" + rid + ".json"] = dump(r)
            t["pending"] = {"digest": rid, "worker": event["worker"], "science": r["science"], "engineering": r["engineering"]}
            t["state"] = "verify"
            t.pop("lease")
        elif op == "verify":
            need(t["state"] == "verify", "no pending receipt")
            pending = t["pending"]
            need(event["receipt"] == pending["digest"] and identifier(event["verifier"]) and
                 event["verifier"] != pending["worker"], "independent verification required")
            need(event["engineering"] in CHECKS and nonempty(event.get("audit")), "missing verification")
            need(hexstr(event.get("audit_sha256"), 64) and hashlib.sha256(event["audit"].encode()).hexdigest() ==
                 event["audit_sha256"], "audit digest mismatch")
            need(natural(event.get("checker_ms")), "missing checker cost")
            audit = {k: event[k] for k in ("verifier","receipt","engineering","audit","audit_sha256","checker_ms")}
            files[ROOT + "/audits/" + digest(audit) + ".json"] = dump(audit)
            t["history"].append({"receipt": pending["digest"], "audit": digest(audit)})
            t.pop("pending")
            t["engineering"] = pending["engineering"] if event["engineering"] == "PASS" else event["engineering"]
            t["science"] = pending["science"] if t["engineering"] == "PASS" else "OPEN"
            t["attempts_left"] -= 1
            if t["engineering"] == "PASS" and t["science"] != "OPEN":
                t["state"] = "done"
            elif t["attempts_left"] > 0:
                t["state"] = "queued"
            else:
                fork = event["fork"]
                need(fork["spec"]["method"] != t["spec"]["method"], "fork must change method")
                if t["strategies_left"] > 1:
                    need(fork["spec"]["strategies"] == t["strategies_left"]-1, "strategy budget")
                else:
                    need(fork["spec"]["statement"] != t["spec"]["statement"], "exhausted strategy must change question")
                add(state, fork["ticket"], fork["spec"])
                t["state"], t["successor"] = "exhausted", fork["ticket"]
        elif op == "invalidate":
            need(nonempty(event.get("assumption_diff")), "describe changed assumptions or dependencies")
            successor = event["fork"]
            need(successor["spec"]["candidate"] != t["spec"]["candidate"] or
                 successor["spec"]["hypotheses"] != t["spec"]["hypotheses"], "no pin or hypothesis change")
            add(state, successor["ticket"], successor["spec"])
            t["history"].append({"invalidated": event["assumption_diff"], "prior_science": t["science"],
                                 "prior_verification": t["engineering"], "pending": t.pop("pending", None)})
            t.pop("lease", None)
            t.update(state="superseded", science="OPEN", engineering="NOT_RUN", successor=successor["ticket"])
        else:
            raise Reject("unknown operation")
        t["version"] += 1
    result = {"ticket": name, "state": t["state"], "version": t["version"]}
    if op == "claim":
        result.update(token=t["lease"]["token"], until=t["lease"]["until"], spec=t["spec"])
    if op == "submit":
        result["receipt"] = t["pending"]["digest"]
    state["events"][eid] = {"hash": fingerprint, "result": result, "time": now, "order": len(state["events"])+1}
    state["last_time"] = now
    return state, result, files


def git(repo, *args, data=None, env=None):
    return subprocess.run(["git", "-C", str(repo), *args], input=data, capture_output=True,
                          check=True, env=env).stdout


def transact(repo, remote, event=None):
    # Use a private temporary index and immutable Git objects. The worktree is never edited.
    need(identifier(remote), "use a configured remote name")
    tip = git(repo, "ls-remote", "--exit-code", "--refs", remote, REF).decode().split()[0]
    need(hexstr(tip, 40), "invalid remote tip")
    git(repo, "fetch", "--quiet", "--no-tags", "--no-write-fetch-head", remote, tip)
    state = json.loads(git(repo, "show", tip + ":" + LEDGER))
    if event is None:
        return {"tip": tip, "tickets": state["tickets"]}
    updated, result, files = step(state, event, int(time.time()))
    if state == updated:
        return result
    files[LEDGER] = dump(updated)
    files[ROOT + "/events/" + event["id"] + ".json"] = dump(event)
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp)/"index")}
        git(repo, "read-tree", tip, env=env)
        for path, content in files.items():
            # A content-addressed file or event may only be re-used byte-for-byte.
            if path != LEDGER and git(repo, "ls-tree", tip, "--", path):
                need(git(repo, "show", tip + ":" + path) == content, "immutable artifact conflict")
            blob = git(repo, "hash-object", "-w", "--stdin", data=content).decode().strip()
            git(repo, "update-index", "--add", "--cacheinfo", "100644," + blob + "," + path, env=env)
        tree = git(repo, "write-tree", env=env).decode().strip()
    commit = git(repo, "commit-tree", tree, "-p", tip, "-m", "Research ledger " + event["id"]).decode().strip()
    # A crash before the push leaves no published transition. Retrying after a push replays the id.
    git(repo, "push", "--porcelain", "--force-with-lease=" + REF + ":" + tip, remote, commit + ":" + REF)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path("."))
    p.add_argument("--remote", default="origin")
    sub = p.add_subparsers(dest="op", required=True)
    sub.add_parser("status")
    sub.add_parser("apply").add_argument("event", type=Path)
    dispatch = sub.add_parser("dispatch", help="lease one eligible job to a bounded worker")
    dispatch.add_argument("request_id")
    dispatch.add_argument("worker")
    dispatch.add_argument("--ttl", type=int, default=1800)
    args = p.parse_args()
    event = json.loads(args.event.read_bytes()) if args.op == "apply" else None
    if args.op == "dispatch":
        event = {"op":"dispatch", "id":args.request_id, "worker":args.worker, "ttl":args.ttl}
    print(json.dumps(transact(args.repo, args.remote, event), sort_keys=True, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (Reject, KeyError, TypeError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit("controller rejected operation: " + str(exc))
