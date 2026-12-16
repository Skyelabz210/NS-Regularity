#!/usr/bin/env python3
"""Run directly. Includes a bare-remote CLI test and an actual competing Git push."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from controller import BRANCH, REF, LEDGER, Reject, digest, dump, fresh, step

BASE = "a"*40
NEXT = "b"*40
CLI = Path(__file__).with_name("controller.py")


def spec(label, paths=None, attempts=1, strategies=1):
    return dict(repo="NS-Regularity", baseline=BASE, candidate=BASE, statement=label,
                hypotheses="integer input", inputs="fixture", normalization="signed units",
                method="exact replay", next_question="refine", command=["python3","fixture.py"],
                paths=["worker/a"] if paths is None else paths, attempts=attempts, strategies=strategies)


def event(op, name, eid, **other):
    return dict(op=op, ticket=name, id=eid, **other)


class Protocol(unittest.TestCase):
    def setUp(self):
        self.s = fresh()
        self.now = 100
        self.add("alpha")

    def apply(self, e):
        self.s, res, files = step(self.s, e, self.now, lambda: e["id"])
        return res, files

    def add(self, name, **kw):
        self.apply(event("enqueue", name, "add-"+name, spec=spec(name, **kw)))

    def claim(self, name="alpha", worker="w1", eid="claim", version=1):
        return self.apply(event("claim",name,eid,version=version,worker=worker,ttl=20))[0]

    def receipt(self, eid="r1", status="PASS", science="SCOPED_RESULT"):
        ticket = self.s["tickets"]["alpha"]
        fields = ("statement","hypotheses","repo","baseline","candidate","inputs","normalization","command")
        r = {k:ticket["spec"][k] for k in fields}
        r.update(key=ticket["key"],worker="w1",toolchain="test",checker="test",result="test result",
                 output="7\n",output_sha256=hashlib.sha256(b"7\n").hexdigest(),input_artifact="test.json",
                 input_sha256="f"*64,dependencies={"fixture.py":"0"*64},cost={"cases":1},
                 observations="seven",limits="finite",next_fork="new datum",engineering=status,science=science)
        return event("submit","alpha",eid,version=2,worker="w1",token="claim",receipt=r)

    def audit(self, rid, **kw):
        return event("verify","alpha","audit",version=3,verifier="v1",receipt=rid,engineering="PASS",
                     audit="replayed",audit_sha256=hashlib.sha256(b"replayed").hexdigest(),checker_ms=1,**kw)

    def test_replay_dedupe_ownership_and_crash(self):
        self.claim()
        self.add("beta", paths=["worker/a/file"])
        self.add("gamma", paths=["worker/g"])
        with self.assertRaises(Reject): self.claim("beta","w2","c2")
        with self.assertRaises(Reject): self.claim("gamma","w1","c3")
        self.claim("gamma","w2","c4")
        with self.assertRaises(Reject): self.claim(eid="again", version=2)
        self.s = json.loads(dump(self.s))  # restart
        self.now = 121
        self.claim(eid="renew",version=2)
        with self.assertRaises(Reject): self.apply(self.receipt())
        stale = self.receipt(); stale["version"] = 3
        with self.assertRaises(Reject): self.apply(stale)
        self.assertEqual(self.claim(eid="renew",version=2)["version"],3)
        with self.assertRaises(Reject): self.claim(worker="different",eid="renew",version=2)

    def test_dispatch_restarts_with_same_result(self):
        self.add("beta", paths=["other"])
        e = dict(id="wake-1",op="dispatch",worker="w1",ttl=15)
        first,_ = self.apply(e)
        self.assertEqual(first["ticket"],"alpha")
        self.s = json.loads(dump(self.s))
        self.assertEqual(self.apply(e),(first,{}))
        self.assertEqual(self.apply(dict(e,id="wake-2",worker="w2"))[0]["ticket"],"beta")

    def test_receipt_verification_rebase(self):
        self.claim()
        e = self.receipt()
        bad = self.receipt(); bad["receipt"]["candidate"] = NEXT
        with self.assertRaises(Reject): self.apply(bad)
        bad = self.receipt(); bad["receipt"]["science"] = "REFUTED"
        with self.assertRaises(Reject): self.apply(bad)
        got, files = self.apply(e)
        self.assertEqual(len(files),1)
        self.assertEqual(self.apply(e),(got,{}))
        self.assertEqual(self.s["tickets"]["alpha"]["engineering"],"NOT_RUN")
        audit=self.audit(got["receipt"]); audit["verifier"]="w1"
        with self.assertRaises(Reject): self.apply(audit)
        future=spec("alpha"); future["candidate"]=NEXT
        self.apply(event("invalidate","alpha","rebase",version=3,assumption_diff="new baseline tree",
                         fork={"ticket":"alpha2","spec":future}))
        with self.assertRaises(Reject): self.apply(self.audit(got["receipt"]))
        self.assertEqual(self.s["tickets"]["alpha2"]["state"],"queued")

    def test_budget_advances_another_job(self):
        self.claim()
        rec,_=self.apply(self.receipt(status="INFRA_BLOCKED",science="OPEN"))
        fork=spec("alpha")
        fork["method"]="independent construction"
        with self.assertRaises(Reject):
            self.apply(self.audit(rec["receipt"],fork=dict(ticket="next",spec=fork)))
        fork["statement"]="different question"
        self.apply(self.audit(rec["receipt"],fork=dict(ticket="next",spec=fork)))
        self.assertEqual((self.s["tickets"]["alpha"]["engineering"],self.s["tickets"]["next"]["state"]),("INFRA_BLOCKED","queued"))
        self.claim("next","w2","dispatch-next")
        with self.assertRaises(Reject):
            self.apply(event("enqueue","dupe","dupe",spec=fork))


class Remote(unittest.TestCase):
    def test_cli_after_restart_and_stale_git_lease(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            origin=tmp/"origin.git"
            def run(*args, cwd=tmp, data=None, check=True):
                return subprocess.run(args,cwd=cwd,input=data,text=True,capture_output=True,check=check)
            run("git","init","--bare",str(origin))
            w=tmp/"w"; run("git","init","-b",BRANCH,str(w))
            def git(*args, **kw): return run("git",*args,cwd=w,**kw).stdout.strip()
            git("config","user.name","Test controller"); git("config","user.email","test@example.invalid")
            (w/LEDGER).parent.mkdir(parents=True); (w/LEDGER).write_bytes(dump(fresh()))
            git("add",LEDGER); git("commit","-m","seed"); git("remote","add","origin",str(origin))
            git("push","origin",REF)
            initial=git("rev-parse","HEAD")
            e=tmp/"event.json"
            def apply(value):
                e.write_bytes(dump(value))
                return json.loads(run(sys.executable,"-B",str(CLI),"--repo",str(w),"apply",str(e)).stdout)
            queued=event("enqueue","alpha","enqueue",spec=spec("alpha"))
            first=apply(queued)
            self.assertEqual(first,apply(queued))
            status=json.loads(run(sys.executable,"-B",str(CLI),"--repo",str(w),"status").stdout)
            head=status["tip"]
            self.assertNotEqual(head,initial)
            alternative=git("commit-tree",git("rev-parse","HEAD^{tree}"),"-p",initial,"-m","competing")
            rejected=run("git","push","--force-with-lease="+REF+":"+initial,"origin",alternative+":"+REF,cwd=w,check=False)
            self.assertNotEqual(rejected.returncode,0)
            self.assertEqual(git("ls-remote","origin",REF).split()[0],head)
            self.assertEqual(git("show",head+":research/control/events/enqueue.json"),dump(queued).decode().strip())


if __name__ == "__main__":
    unittest.main(verbosity=2)
