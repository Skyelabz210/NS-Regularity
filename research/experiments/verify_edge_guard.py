#!/usr/bin/env python3
"""Independent polarized moment enclosure and scalar threshold checks."""
import argparse
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path
from runpy import run_path

polar = run_path(str(Path(__file__).with_name("verify_fixed_radius_tail.py")))


def require(test, message):
    if not test:
        raise ValueError(message)


def audit(c, f, name, result):
    s = Q(result["radius"])
    K = result["low_observation_cutoff"]
    alternate = polar["verify"](c,f,name,s,K,with_moment=True)
    slabs = [list(map(Q, row)) for row in result["matched_slabs"]]
    beta, beta_hi = map(Q,result["beta_bounds"])
    centre, error = c.two_pi_bounds()
    require((beta,beta_hi)==(centre-error,centre+error),"viscosity coefficient")
    require(len(alternate)==len(slabs)==4 and all(0<a<=r[-1] for a,r in zip(alternate,slabs)),
            "independent weighted residual exceeds reported uniform bounds")
    require(all(l[1]==r[0] and l[4]<=r[4] for l,r in zip(slabs,slabs[1:])),
            "gaps in time or decreasing barrier budget")

    def valid(j, local, slab):
        _,_,mass,deriv,e,square,m = slab
        if 4*square>j*j:
            return False
        H = 1+isqrt(int(square)-1)
        # Divide the barrier test by e. Cap on the derivative is in the low ball.
        b = min(Q(1),16*m/((16+j-H)*e)) if local else Q(1)
        d = min(Q(j),16*m/e) if local else Q(j)
        a = min(j*b,d)
        f_over_e = beta_hi*(mass*a+deriv*b+e*d)
        two_rate = 2*beta*(beta*j*j - (mass+4*e)*j - deriv)
        return two_rate>0 and f_over_e<=two_rate

    for localized, key in ((False,"old_first_pass"),(True,"new_first_pass")):
        j = result[key]
        mask = [all(valid(i,localized,s) for s in slabs) for i in range(K,513)]
        require(mask == [i>=j for i in range(K,513)], "threshold set differs")
    for event in result["at_previous_and_current"]:
        r = Q(event["low_readout"])
        tag = event["tag"]
        require(tag[1]==result["source"] and tag[5]==str(s) and tag[6]==K and tag[7]==event["physical_time"],
                "source/epoch mismatch")
        x = (r-Q(tag[-1]))*tag[-2]
        require(x.denominator==1 and [int(x)%p for p in (2,3,5,7,11,13)]==event["primary"]
                and x % 30031==event["sister"], "reference readings")
    verdict = polar["verify"](c,f,name,s,K)
    mid = list(map(Q,verdict["midpoint"]))
    public = list(map(Q,result["at_previous_and_current"][1]["full_oracle"]))
    require(public[0]<=mid[0]<=mid[1]<=public[1], "full Fourier cross-check")
    return {"old":result["old_first_pass"],"new":result["new_first_pass"],
            "moment_slabs":len(alternate),"max_independent_over_claimed_moment":
                str(max(a/r[-1] for a,r in zip(alternate,slabs)))}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",type=Path,required=True)
    parser.add_argument("--results",type=Path,required=True)
    args = parser.parse_args()
    data = json.loads(args.results.read_bytes())
    require(data["task"]=="edge-split" and set(data["results"])=={"compensated","low-only"},"input profiles")
    c,f = polar["end"]["ref"]["load_pinned"](args.pr22_scripts)
    print(json.dumps({k:audit(c,f,k,v) for k,v in data["results"].items()},sort_keys=True))
