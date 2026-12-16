#!/usr/bin/env python3
"""Finite-time Fourier sideband enclosure for the compensated PR22 family."""
import argparse
import json
from fractions import Fraction as Q
from math import comb
from pathlib import Path
from runpy import run_path

fixture = run_path(str(Path(__file__).with_name("scale_collision.py")))
ref = fixture["ref"]
check = ref["check"]
A = ref["A0"]
SIZE = 710
LAST_DEGREE = 12
DIVISORS = (8, 16, 32, 64, 128, 256, 512, 1024, 2048, 4096)


def source_contract(n):
    weights = fixture["weights"](n)
    check(weights[n] == Q(1,n**4), "wrong high-mode amplitude")
    check(all(weights[k] < Q(1,256) for k in fixture["FIXED"]), "low shear size")
    # The base contributes 500*sqrt(2), three low sines < 3/16 and the far sine N^-2.
    check(Q(99,70)**2 > 2 and 500*Q(99,70)+Q(3,16)+Q(1,n*n) < SIZE, "Wiener norm")


def remainder(n, duration, root_time, first_low):
    """Sum all trees beyond degree two, separating low-only and marked far inputs."""
    x = 4*SIZE*root_time
    if x >= 1:
        return None
    far = Q(1,n*n)
    low_terms = Q(0)
    marked_terms = Q(0)
    for m in range(3, LAST_DEGREE+1):
        trees = comb(2*m-2,m-1)//m
        # A subtree of an m-leaf term has support |k| <= m*max_initial_frequency.
        marked_factor = SIZE * min(root_time, 7*m*n*duration)
        marked_terms += m*trees*far*marked_factor**(m-1)
        if m >= first_low:
            low_factor = SIZE * min(root_time, 7*m*16*duration)
            low_terms += trees*SIZE*low_factor**(m-1)
    # Sum the geometric tails using Catalan_{m-1} <= 4^{m-1}.
    j = LAST_DEGREE
    marked_terms += far*x**j*((j+1)-j*x)/(1-x)**2
    # Cap the exponent only to bound integer arithmetic; x<1 makes this conservative.
    low_terms += SIZE*x**max(j,min(first_low-1,32))/(1-x)
    return low_terms, marked_terms


def upward(x, bits=100):
    scale = 2**bits
    return Q(-(-x*scale).__floor__(),scale)


def compact(x):
    return str(upward(x))


def interval(c,n,divisor):
    root = Q(1,divisor*n)
    duration = root**2
    row = {"divisor":divisor,"unit_time":str(duration),"physical_time":str(duration/ref["N"]**2)}
    # At every subtree containing only low inputs, |k_y| <= 16 per leaf.
    first_low = (n+1+15)//16
    errors = remainder(n,duration,root,first_low)
    if errors is None:
        return dict(row, status="majorant_not_contractive")
    low,marked = errors
    q,eps = c.two_pi_bounds()
    qlo,qhi = q-eps,q+eps
    square = (n+1)**2+2
    # The projected z component of (-1,1,N) is N*(1-2/square).
    lower_force = qlo*Q(A,16*n)*(1-Q(2,square))
    upper_force = qhi*Q(A,16*n)*(1+Q(1,n*n))
    # The Duhamel kernel is exp(-q^2*[square*(T-s)+(N^2+3)*s]).
    heat_lower = max(0,1-qhi**2*square*duration)
    leading_lower = lower_force*duration*heat_lower
    leading_upper = upper_force*duration
    error = low+marked
    target_low = max(0,leading_lower-error)
    target_high = leading_upper+error
    # Distinct Laplace weights for the target pair and the control pair.
    enstrophy_min = square*target_low**2/A**2
    enstrophy_max = square*target_high**2/A**2
    control_square = (n+5)**2+2
    control_enstrophy_max = control_square*error**2/A**2
    lower = -upward(-enstrophy_min,160)
    ctrl_upper = upward(control_enstrophy_max,160)
    status = "separated" if lower > ctrl_upper else "enclosures_overlap"
    row.update(status=status, low_only_amplitude_error_upper=compact(low),
               far_input_amplitude_error_upper=compact(marked),
               leading_amplitude_lower=str(-upward(-leading_lower)),
               endpoint_pair_enstrophy_lower=str(lower),
               whole_window_pair_enstrophy_upper=str(upward(enstrophy_max,160)),
               whole_window_control_enstrophy_upper=str(ctrl_upper))
    return row


def integrated_budget(c,n,divisor,pieces=16):
    """Monotone subinterval bounds for viscosity loss and integrated nonlinear work."""
    # Use a uniform partition in sqrt(time), so every endpoint is rational square time.
    root = Q(1,n*divisor)
    q,eps = c.two_pi_bounds()
    qlo,qhi=q-eps,q+eps
    d=(n+1)**2+2
    energy_lo=Q(0)
    energy_hi=Q(0)
    first_low=(n+16)//16
    for j in range(1,pieces+1):
        r0,r1=root*Q(j-1,pieces),root*Q(j,pieces)
        a,b=r0**2,r1**2
        errors=remainder(n,b,r1,first_low)
        check(errors is not None, "time partition outside contraction")
        err=sum(errors)
        flo=qlo*Q(A,16*n)*(1-Q(2,d))*max(0,1-qhi**2*d*b)
        fhi=qhi*Q(A,16*n)*(1+Q(1,n*n))
        energy_lo+=(b-a)*d*max(0,flo*a-err)**2/A**2
        energy_hi+=(b-a)*d*(fhi*b+err)**2/A**2
    # For this normalized pair enstrophy, viscous loss is 2*(2*pi)^2*d*E.
    endpoint=interval(c,n,divisor)
    loss_lo=2*qlo**2*d*energy_lo
    loss_hi=2*qhi**2*d*energy_hi
    return {"panels":pieces,"integrated_loss_lower":str(-upward(-loss_lo,180)),
            "integrated_loss_upper":str(upward(loss_hi,180)),
            "integrated_work_lower":str(-upward(-(Q(endpoint["endpoint_pair_enstrophy_lower"])+loss_lo),180)),
            "integrated_work_upper":str(upward(Q(endpoint["whole_window_pair_enstrophy_upper"])+loss_hi,180))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts",type=Path,required=True)
    p.add_argument("--task",choices=("window","budget"),required=True)
    args=p.parse_args()
    c,f=ref["load_pinned"](args.pr22_scripts)
    # Recheck the source pair, full compensated support, and projected coefficient.
    frequencies = (*fixture["FREQUENCIES"],2**20)
    controls=fixture["sideband"](c,f,frequencies)
    check(len(controls)==2*len(frequencies), "missing phase controls")
    rows=[]
    for n in frequencies:
        source_contract(n)
        cases=[]
        for divisor in DIVISORS:
            row=interval(c,n,divisor)
            cases.append(row)
            if row["status"]=="separated":
                if args.task=="budget":
                    row["unit_time_budget"]=integrated_budget(c,n,divisor)
                break
        common = interval(c,n,1024)
        rows.append({"N":n,"both_phases":["-1/4","1/4"],"trials":cases,
                     "common_window":common})
    print(json.dumps({"task":args.task,"baseline":ref["PIN"],"rows":rows},
                     separators=(",",":"),sort_keys=True))


if __name__=="__main__":
    main()
