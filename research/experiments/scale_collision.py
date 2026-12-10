#!/usr/bin/env python3
"""Exact instantaneous observation collisions and a separate heat-only time control."""
import argparse
from fractions import Fraction as Q
from itertools import product
import json
from math import prod
from pathlib import Path
from runpy import run_path

ref = run_path(str(Path(__file__).with_name("pr22_windows.py")))
require = ref["check"]
A = ref["A0"]
FIXED = (8, 12, 16)
BASE_WEIGHT = Q(1, 1024)
FREQUENCIES = (64, 128, 256, 1024)


def weights(frequency):
    """Squared amplitudes of e_z sine waves, varying three weights by interpolation."""
    require(frequency >= 64, "far wavenumber")
    far = Q(1, frequency**4)
    result = {frequency: far}
    for k in FIXED:
        others = [j for j in FIXED if j != k]
        denominator = prod(k*k - j*j for j in others)
        require(Q(1, abs(denominator)) < BASE_WEIGHT, "uniform positivity margin")
        lagrange = Q(prod(frequency**2 - j*j for j in others), denominator)
        result[k] = BASE_WEIGHT - far*lagrange
    require(all(w > 0 for w in result.values()), "squared amplitudes must be positive")
    return result


def moments(waves):
    # Twice the added squared velocity, gradient, and high-pass Laplacian norms,
    # removing the factors of 2*pi from differentiated fields.
    return [sum(w*k**power for k, w in waves.items()) for power in (0, 2, 4)]


def mixed_triads(base, waves):
    shear = {(0, sign*k, 0) for k in waves for sign in (-1, 1)}
    modes = {k for _, k in base}
    require(not modes & shear, "overlapping Parseval supports")
    count = 0
    for left, right in product(modes | shear, repeat=2):
        out = tuple(a+b for a,b in zip(left,right))
        if out in modes | shear and 0 < sum(k in shear for k in (left,right,out)) < 3:
            count += 1
    require(count == 0, "mixed cubic contribution possible")
    return count


def snapshot(c, f, b, waves, source):
    base = {key: c.scale_vector(vec,A) for key,vec in f.velocity(1,b).items()}
    high = {key:vec for key,vec in base.items() if c.norm_squared(key[1]) > 4}
    lap = c.positive_laplacian(high)
    mixed = mixed_triads(base, waves)
    # Pure shear advects in z and depends on y, hence has zero self-advection.
    work = -f.inner(lap, c.nonlinear(base))
    mass, grad, loss = moments(waves)
    diss = (f.inner(lap,lap) + loss/2)/A**2
    work_coefficient = Q(work,A**2)
    require(work_coefficient == -A*b/2, "base transfer changed")
    q, eps = c.two_pi_bounds()
    endpoints = [work_coefficient/v - diss for v in (q-eps,q+eps)]
    # Added shear has identically zero x component, at every location.
    unit = 4*f.displaced_x_velocity(base, 1)/A
    require(unit in (-1,1), "sensor calibration")
    context = (ref["PIN"], source, str(b), "nu=1", ref["N"], ref["SENSOR"], "t=0")
    primary, sister = ref["observe"](int(unit),context)
    label = ref["classify"](f,primary,sister,context)
    require(min(endpoints)>0 if label=="growth" else max(endpoints)<0, "oracle mismatch")
    observation = {"scaled_velocity_squared": str((f.inner(base,base)+mass/2)/A**2),
                   "scaled_gradient_squared": str((f.inner(base,c.positive_laplacian(base))+grad/2)/A**2),
                   "coefficient_of_inverse_two_pi": str(work_coefficient),
                   "viscous_loss_normalized": str(diss), "rate_interval": ref["outward_pair"](min(endpoints),max(endpoints)),
                   "site_unit": str(unit), "primary": primary[1], "sister": sister[1], "decision": label}
    return observation, primary, sister, mixed


def collisions(c,f):
    baseline = {k:BASE_WEIGHT for k in FIXED}
    rows = []
    for b in (Q(-1,4),Q(1,4)):
        reference, p0, _, _ = snapshot(c,f,b,baseline,"fixed-shears")
        for n in FREQUENCIES:
            waves = weights(n)
            require(moments(waves)==moments(baseline), "energy, gradient or loss mismatch")
            uncompensated = {**baseline, n:waves[n]}
            require(all(x>y for x,y in zip(moments(uncompensated),moments(baseline))),
                    "uncompensated mode must change all three moments")
            observed, _, sister, mixed = snapshot(c,f,b,waves,"compensated-shears-"+str(n))
            require(observed==reference, "different numeric observation")
            ref["rejected"](lambda: ref["classify"](f,p0,sister,p0[0]))
            require(all(k <= n//2 for k in baseline), "baseline tail is populated")
            high_loss = sum(w*k**4 for k,w in waves.items() if 2*k>n)/(2*A**2)
            require(high_loss==Q(1,2*A**2), "unresolved far dissipation")
            rows.append({"b":str(b),"N":n,"physical_tail_cutoff":ref["N"]*n//2,
                         "waves_squared":{str(k):str(w) for k,w in waves.items()},
                         "common_reading":observed,"mixed_triads":mixed,"wrong_source_rejected":True,
                         "base_far_loss":"0","family_far_loss":str(high_loss),
                         "far_mode_A3":str(Q((1+n)**3,n*n))})
    return rows


def heat_only(c):
    """Bound the time integral for an isolated shear; its exact flow is the heat flow."""
    q,eps=c.two_pi_bounds()
    step=ref["DELTA"]
    rows=[]
    for n in (*FREQUENCIES, 2**16, 2**20):
        # I = D0 (1-exp(-lambda*step))/lambda, in unit time.
        # x/(1+x) <= 1-exp(-x) <= min(x,1) for x >= 0.
        rate_lo=2*(q-eps)**2*n*n
        rate_hi=2*(q+eps)**2*n*n
        initial=Q(1,2*A**2)
        lower=initial*step/(1+rate_hi*step)
        upper=initial*min(step,1/rate_lo)
        require(0 < lower <= upper, "heat integral interval")
        rows.append({"N":n,"unit_duration":str(step),"initial_loss":str(initial),
                     "integral_lower":str(lower),"integral_upper":str(upper),
                     "all_time_integral_upper":str(initial/rate_lo)})
    return rows


def sideband(c, f, frequencies=FREQUENCIES):
    """Initial curvature of enstrophy in one previously empty conjugate mode pair."""
    rows = []
    for b in (Q(-1,4), Q(1,4)):
        base = {key:c.scale_vector(v,A) for key,v in f.velocity(1,b).items()}
        for n in frequencies:
            # The three low shear amplitudes can be irrational. Check by support
            # that none enters either derivative before omitting those terms.
            low = {(0,sign*k,0) for k in FIXED for sign in (-1,1)}
            far = (0,n,0)
            full = {k for _,k in base} | low | {far,(0,-n,0)}
            mode = (1,n+1,1)
            control = (1,n+5,1)
            require(mode not in full and control not in full, "receiving mode occupied")
            for target in (mode,control):
                pairs = {(p,tuple(y-x for x,y in zip(p,target))) for p in full}
                actual = {(p,q) for p,q in pairs if q in full}
                expected = {((1,1,1),far),(far,(1,1,1))} if target==mode else set()
                require(actual==expected, "initial source support changed")
            field = dict(base)
            for sign in (-1,1):
                g = c.GaussianRational
                c.add_term(field,0,(0,sign*n,0),(g(),g(),g(im=Q(-sign,2*n*n))))
            c.validate_poly(field)
            rhs = c.nonlinear(field)
            require(rhs.get((0,control),c.ZERO)==c.ZERO, "negative control has a source")
            amplitude_sq = sum(z.abs_squared() for z in rhs[(0,mode)])
            square = c.norm_squared(mode)
            curvature = 2*square*amplitude_sq/A**2
            formula = Q(square*(n*n+2)-4*n*n,128*n**4)
            require(curvature==formula and curvature>0, "sideband curvature mismatch")
            rows.append({"b":str(b),"N":n,"unit_mode":mode,"initial_energy":"0",
                         "initial_enstrophy_rate":"0","normalized_curvature":str(curvature),
                         "empty_control":control,"control_curvature":"0"})
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts",type=Path,required=True)
    p.add_argument("--task",choices=("collision","heat","sideband"),required=True)
    args=p.parse_args()
    c,f=ref["load_pinned"](args.pr22_scripts)
    if args.task=="heat":
        rows=heat_only(c)
    elif args.task=="sideband":
        rows=sideband(c,f)
    else:
        rows=collisions(c,f)
    print(json.dumps({"task":args.task,"baseline":ref["PIN"],"n":ref["N"],"rows":rows},
                     sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
