#!/usr/bin/env python3
"""Replay registered public experiments using immutable Git blobs."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from controller import Reject, hexstr, need

EXP = "research/experiments/"
DIV = EXP + "signed_division.py"
WINDOW = EXP + "pr22_windows.py"
HORIZON = EXP + "horizon.py"
MOMENTS = EXP + "horizon_moments.py"
PR22 = "8e70480ad30004b945cd57077e871f890de58fcd"
BASE_DEPS = ("scripts/verify_continuation.py", "scripts/verify_stretching_observation.py")


def extract(repo, commit, path, dest, expected):
    need(hexstr(commit, 40), "full commit SHA required")
    def git(*args):
        return subprocess.run(["git","--no-replace-objects","-C",str(repo),*args],
                              capture_output=True,check=True).stdout
    need(git("cat-file","-t",commit) == b"commit\n", "pin is not a commit")
    row = git("ls-tree",commit,"--",path).split(b"\t",1)
    need(len(row)==2 and row[1].rstrip(b"\n").decode()==path, "incomplete tree")
    mode, kind, blob = row[0].decode().split()
    need(mode in ("100644","100755") and kind=="blob", "expected ordinary file")
    data = git("cat-file","blob",blob)
    need(hashlib.sha256(data).hexdigest() == expected, "dependency digest mismatch: "+path)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)


def replay(repo, baseline, receipt, trusted):
    r = receipt
    cmd = r["command"]
    need(r["repo"]=="NS-Regularity", "unsupported repository")
    division = cmd == ["python3","-IB",DIV,EXP+"signed_division.json"]
    window = cmd in (["python3","-IB",WINDOW,"--pr22-scripts","baseline/scripts","--task",t] for t in ("binding","restart"))
    scale_path = EXP + "scale_collision.py"
    scale = cmd in (["python3","-IB",scale_path,"--pr22-scripts","baseline/scripts","--task",task]
                    for task in ("collision","heat","sideband"))
    side_path = EXP + "sideband_window.py"
    side = cmd in (["python3","-IB",side_path,"--pr22-scripts","baseline/scripts","--task",task]
                   for task in ("window","budget"))
    fixed_path = EXP + "fixed_sideband.py"
    fixed = cmd in (["python3","-IB",fixed_path,"--pr22-scripts","baseline/scripts","--task",task]
                    for task in ("relay","populated"))
    dyadic_path = EXP + "dyadic_transfer.py"
    dyadic = cmd in (["python3","-IB",dyadic_path,"--pr22-scripts","baseline/scripts","--task",task]
                     for task in ("doubling","next-cutoff"))
    sum_path = EXP + "dyadic_sum.py"
    sum_cmd = cmd in (["python3","-IB",sum_path,"--pr22-scripts","baseline/scripts","--task",task]
                      for task in ("sum","carry"))
    work_path = EXP + "restart_work.py"
    work_cmd = cmd in (["python3","-IB",work_path,"--pr22-scripts","baseline/scripts","--task",task]
                       for task in ("balance","third-slab"))
    coverage_path = EXP + "restart_coverage.py"
    coverage = cmd in (["python3","-IB",coverage_path,"--pr22-scripts","baseline/scripts","--task",task]
                       for task in ("reblock","refresh"))
    endpoint_path = EXP + "unweighted_endpoint.py"
    endpoint = cmd in (["python3","-IB",endpoint_path,"--pr22-scripts","baseline/scripts","--task",task]
                       for task in ("inherit","heat-radius","split-reset"))
    tail_path = EXP + "fixed_radius_tail.py"
    tail = cmd in (["python3","-IB",tail_path,"--pr22-scripts","baseline/scripts","--task",task]
                   for task in ("controls","guard-scan"))
    edge_path = EXP + "edge_guard.py"
    edge = cmd in (["python3","-IB",edge_path,"--pr22-scripts","baseline/scripts","--task",task]
                   for task in ("edge-split","signed-pair"))
    tail = tail or edge
    endpoint = endpoint or tail
    coverage = coverage or endpoint
    work_cmd = work_cmd or coverage
    sum_cmd = sum_cmd or work_cmd
    dyadic = dyadic or sum_cmd
    horizon_prefix = ["python3","-IB",HORIZON,"--pr22-scripts","baseline/scripts","--max-windows"]
    horizon = (isinstance(cmd, list) and len(cmd) == len(horizon_prefix)+1 and
               cmd[:-1] == horizon_prefix and cmd[-1] in {str(k) for k in range(1,25)})
    moment_prefix = ["python3","-IB",MOMENTS,"--pr22-scripts","baseline/scripts","--predictor"]
    moment_cmd = cmd
    if isinstance(cmd, list) and ("--origin-tail" in cmd or "--fine-radius" in cmd):
        origin = moment_prefix + ["linear", "--max-windows"]
        choices = [origin + [str(n), "--early-tight", "--origin-tail"] + fine
                   for n in range(9,33) for fine in ([], ["--fine-radius"])]
        need(cmd in choices, "unregistered origin-tail configuration")
    for flag in ("--fine-radius", "--origin-tail", "--compare-endpoint", "--early-tight"):
        if isinstance(moment_cmd, list) and moment_cmd[-1:] == [flag]:
            moment_cmd = moment_cmd[:-1]
    moments = (isinstance(moment_cmd,list) and len(moment_cmd) == len(moment_prefix)+3 and
               moment_cmd[:len(moment_prefix)] == moment_prefix and moment_cmd[-3] in ("constant","linear") and
               moment_cmd[-2] == "--max-windows" and moment_cmd[-1] in {str(k) for k in range(9,33)})
    pair_script, pair_input = EXP+"phase_pair.py", EXP+"phase_pair.json"
    pair = cmd in (["python3","-IB",pair_script,pair_input,"--task",task]
                   for task in ("audit","contrast","adjacent-donor"))
    need(pair or division or window or horizon or moments or scale or side or fixed or dyadic, "unregistered command")
    files = [DIV, EXP+"signed_division.json"] if division else [WINDOW, *BASE_DEPS]
    if pair:
        files = [pair_script, pair_input]
    if horizon:
        files.append(HORIZON)
    if moments:
        files.append(MOMENTS)
    if edge:
        files.append(edge_path)
    if tail:
        files.append(tail_path)
    if endpoint:
        files.append(endpoint_path)
    if coverage:
        files.append(coverage_path)
    if work_cmd:
        files.append(work_path)
    if sum_cmd:
        files.append(sum_path)
    if dyadic:
        files.append(dyadic_path)
    if fixed or dyadic:
        files.append(fixed_path)
    if side or fixed or dyadic:
        files.append(side_path)
    if scale or side or fixed or dyadic:
        files.append(scale_path)
    if window or horizon or moments or scale or side or fixed or dyadic:
        need(r["baseline"] == PR22, "PR22 baseline required")
    need(set(files)==set(r["dependencies"]), "dependency closure mismatch")
    need(r["input_artifact"] in files and r["input_sha256"]==r["dependencies"][r["input_artifact"]], "input digest")
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        for p in files:
            h = r["dependencies"][p]
            if p.endswith(".py"):
                need(h in trusted, "source hash not approved by independent verifier")
            is_base = p in BASE_DEPS
            extract(baseline if is_base else repo,r["baseline"] if is_base else r["candidate"],
                    p,work/("baseline" if is_base else ".")/p,h)
        start=time.monotonic_ns()
        run=subprocess.run([sys.executable,*cmd[1:]],cwd=work,capture_output=True,timeout=120,check=True)
        ms=(time.monotonic_ns()-start)//1000000
        actual=hashlib.sha256(run.stdout).hexdigest()
        need(not run.stderr and run.stdout.decode()==r["output"] and actual==r["output_sha256"],"replay output mismatch")
        return {"result":"PASS","sha256":actual,"checker_ms":ms,"source_files":len(files)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("receipt",type=Path)
    p.add_argument("--repo",type=Path,required=True)
    p.add_argument("--baseline-repo",type=Path,required=True)
    p.add_argument("--allow-source",action="append",required=True)
    args=p.parse_args()
    try:
        print(json.dumps(replay(args.repo,args.baseline_repo,json.loads(args.receipt.read_bytes()),
                                set(args.allow_source)),sort_keys=True))
    except (OSError, KeyError, Reject, subprocess.SubprocessError) as err:
        sys.exit("independent replay did not pass: "+str(err))
