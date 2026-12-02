#!/usr/bin/env python3
"""Compare a bound displaced readout with two certified high-pass NS rates."""
import argparse
import hashlib
import json
import sys
from fractions import Fraction as Q
from math import prod
from pathlib import Path
from types import ModuleType

PIN = "8e70480ad30004b945cd57077e871f890de58fcd"
HASHES = {
    "verify_continuation": "2118853744a14c04e009dad4030ae5fce46ca22522b903dd93213670fa1c0c16",
    "verify_stretching_observation": "3544013f775b8e1204010a2b273128fa887881a49cc454ac1926edfff3b06225",
}
LANES = (2, 3, 5, 7, 11, 13)
M = prod(LANES)
N = 32
A0 = 400
DELTA = Q(1, 2**38)  # τ = n² t for ν=1
SENSOR = ("1/256", "1/128", "0")


def check(condition, message):
    if not condition:
        raise ValueError(message)


def load_pinned(directory):
    # Execute exactly the bytes that were hashed, including the internal dependency.
    for name, expected in HASHES.items():
        path = directory / (name + ".py")
        source = path.read_bytes()
        check(hashlib.sha256(source).hexdigest() == expected, "dependency mismatch: " + name)
        module = ModuleType(name)
        module.__file__ = str(path)
        sys.modules[name] = module
        exec(compile(source, str(path), "exec"), module.__dict__)
    return tuple(sys.modules[name] for name in HASHES)


def upward(q, scale=1000):
    return Q(-((-q*scale).__floor__()), scale)


def outward_pair(lower, upper):
    return [str(-upward(-lower)), str(upward(upper))]


def positions(size):
    """Physical location on the origin-aligned size^3 grid, or None."""
    indices = tuple(Q(x)*size for x in SENSOR)
    if all(i.denominator == 1 for i in indices):
        return tuple(int(i) for i in indices)
    return None


def context(b, epoch):
    return (PIN, "nu=1", N, str(b), SENSOR, "round(4*u_x/A)*30030",
            str(epoch*DELTA / N**2), str((epoch+1)*DELTA / N**2))


def observe(unit, binding):
    check(unit in (-1, 1), "calibration domain")
    source = unit*M  # declared encoding of a certified spatial measurement
    return (binding, tuple(source % p for p in LANES)), (binding, source % (M+1))


def classify(f, primary_event, sister_event, expected):
    bp, primary = primary_event
    bs, sister = sister_event
    check(bp == bs == expected, "source/operation/scale/epoch binding mismatch")
    check(len(primary) == len(LANES) and all(0 <= r < p for r,p in zip(primary, LANES)),
          "primary domain")
    check(0 <= sister <= M, "sister domain")
    reading = f.signed_star_readout(primary, sister)
    check(reading in (-M, M), "observation outside the calibrated pair")
    return "growth" if reading < 0 else "decay"


def rejected(operation):
    try:
        operation()
    except ValueError as error:
        check(str(error) == "source/operation/scale/epoch binding mismatch", "wrong rejection reason")
        return True
    raise ValueError("mismatched event accepted")


def audit(f):
    primary = {}
    sisters = {}
    for b in (Q(-1,4), Q(1,4)):
        shape = f.velocity(N, b)
        f.check_sample_symmetries(shape, (32,))
        unit = 4*f.displaced_x_velocity(shape, N)
        check(unit == 4*b, "initial physical sample")
        for epoch in (0,1):
            key = context(b, epoch)
            primary[key], sisters[key] = observe(int(unit), key)
    a, later, other = context(Q(-1,4),0), context(Q(-1,4),1), context(Q(1,4),0)
    check(primary[a][1] == primary[other][1] == (0,)*6, "primary collision")
    check(sisters[a][1] == sisters[later][1], "stale control must have the same value")
    check((-M) % 4 == M % 4, "mod-4 saturation control")
    check(classify(f,primary[a],sisters[a],a) == "growth", "matching event")
    check(classify(f,primary[other],sisters[other],other) == "decay", "matching opposite phase")
    rejected(lambda: classify(f,primary[a],sisters[other],a))
    rejected(lambda: classify(f,primary[later],sisters[a],later))
    return {"primary_collision": list(primary[a][1]), "mod4_collision": M%4,
            "opposite_source_rejected": True, "same_value_wrong_epoch_rejected": True,
            "sister_readings": [sisters[a][1],sisters[other][1]],
            "cost_per_classification": {"physical_displaced_scalars":1, "primary_lanes":6,
                                        "sister_lanes":1}}


def certify(c, f, b):
    # Unit-scale solution U, u(x,t) = n U(nx,n²t), n=32 throughout.
    shape = f.velocity(1,b)
    field = {key:c.scale_vector(v,A0) for key,v in shape.items()}
    high = {key:v for key,v in field.items() if c.norm_squared(key[1]) > 4}
    high_lap = c.positive_laplacian(high)
    adv = c.nonlinear(field)
    work = -f.inner(high_lap,adv)
    diss = f.inner(high_lap,high_lap)
    check(work == -A0**3*b/2 and diss == A0**2*32*b*b, "independent Fourier identity")
    v = sum(z.upper_abs() for vec in field.values() for z in vec)
    g = sum(sum(map(abs,k))*sum(z.upper_abs() for z in vec) for (_,k),vec in field.items())
    ell = sum(z.upper_abs() for vec in high_lap.values() for z in vec)
    q,eps = c.two_pi_bounds()
    lo,hi = q-eps,q+eps
    unit0 = 4*f.displaced_x_velocity(shape,1)
    eta = Q(0)
    windows = []
    for epoch,rho in enumerate((Q(1,128),Q(1,64))):
        report = c.slab_report(field,1,DELTA,eta,Q(1,2**19),rho)
        check(report is not None, "slab residual/chain failure")
        work_err = ((ell+4*rho/27)*(v+rho)*(g+rho/8)-ell*v*g)/lo
        diss_err = (2*ell+4*rho/27)*4*rho/27
        err = work_err + diss_err
        lower = (min(work/lo,work/hi)-diss-err)/A0**2
        upper = (max(work/lo,work/hi)-diss+err)/A0**2
        check(lower>5 if b<0 else upper < -9, "full-field enclosure")
        check(f.inner(high,high)>rho**2, "populated high band could contain zero")
        check(abs(unit0-4*b) + 4*rho/A0 < Q(1,2), "quantization not stable")
        binding = context(b,epoch)
        p,s = observe(int(unit0),binding)
        oracle = "growth" if lower>0 else "decay"
        grids = []
        for size in (32,256,512):
            ijk = positions(size)
            if ijk is None:
                check(size == N, "coarse-grid alias not proved")
                result = "indeterminate"
            else:
                result = classify(f,p,s,binding)
                check(result == oracle, "displaced readout disagrees with full-state reference")
            omitted = {key:vec for key,vec in field.items()
                       if 2*N*max(map(abs,key[1])) >= size}
            grids.append({"size":size, "node":ijk, "decision":result,
                          "subnyquist_cube_A3_tail_upper":str(c.majorant(omitted)+rho),
                          "candidate_modes_outside_cube":len(omitted)})
        windows.append({
            "physical_window":list(binding[-2:]), "input_A3_error":str(eta),
            "output_A3_error":str(rho), "candidate_A3_residual_upper":str(upward(report[1])),
            "unrepresented_A3_tail_upper":str(rho),
            "rate_interval_outward":outward_pair(lower,upper),
            "nonlinear_transfer_interval":outward_pair((min(work/lo,work/hi)-work_err)/A0**2,
                                                      (max(work/lo,work/hi)+work_err)/A0**2),
            "viscous_loss_interval":outward_pair((diss-diss_err)/A0**2,(diss+diss_err)/A0**2),
            "oracle":oracle, "grids":grids,
        })
        eta = rho   # next window starts from the same endpoint with paid, nonzero error
    return {"b":str(b),"full_candidate_modes":len(field),"high_modes":len(high),
            "ordered_convolution_pairs_per_evaluation":len(field)**2,"windows":windows}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",type=Path,required=True)
    parser.add_argument("--task",choices=("binding","restart"),required=True)
    args=parser.parse_args()
    c,f=load_pinned(args.pr22_scripts)
    result={"task":args.task,"baseline":PIN,"n":N,"viscosity":1}
    if args.task == "binding":
        result["controls"]=audit(f)
    else:
        result["trajectory"],result["matched_control"] = (
            certify(c,f,b) for b in (Q(-1,4),Q(1,4)))
    print(json.dumps(result,sort_keys=True,separators=(",",":")))


if __name__ == "__main__":
    main()
