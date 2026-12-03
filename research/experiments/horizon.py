#!/usr/bin/env python3
"""Bounded consecutive-slab horizon for the frozen PR #22 observation."""
import argparse
import json
from fractions import Fraction as Q
from pathlib import Path
from runpy import run_path

# Load the reviewed sibling even with isolated Python, without amending sys.path.
replay = run_path(str(Path(__file__).with_name("pr22_windows.py")))
N, A0, DELTA = (replay[name] for name in ("N", "A0", "DELTA"))
CAP = 24


def advance(c, f, b, limit):
    shape = f.velocity(1, b)
    field = {key:c.scale_vector(vec,A0) for key,vec in shape.items()}
    high = {key:vec for key,vec in field.items() if c.norm_squared(key[1]) > 4}
    lap = c.positive_laplacian(high)
    work = -f.inner(lap, c.nonlinear(field))
    loss = f.inner(lap, lap)
    g = sum(sum(map(abs,k))*sum(z.upper_abs() for z in vec) for (_,k),vec in field.items())
    v = sum(z.upper_abs() for vec in field.values() for z in vec)
    ell = sum(z.upper_abs() for vec in lap.values() for z in vec)
    q,eps = c.two_pi_bounds()
    lo,hi = q-eps,q+eps
    sample = 4*f.displaced_x_velocity(shape,1)
    c.require(sample in (-1,1), "initial sample outside calibration")
    expected = "growth" if sample < 0 else "decay"
    eta = Q(0)
    rows = []
    reason = "window_cap_reached"
    for epoch in range(limit):
        rho = Q(2**epoch,128)  # same radii as the first replay; frozen search policy
        binding = replay["context"](b,epoch)
        entry = {"epoch":epoch,"physical_window":list(binding[-2:]),"eta":str(eta),"rho":str(rho)}
        rows.append(entry)
        report = c.slab_report(field,1,DELTA,eta,Q(1,2**19),rho)
        if report is None:
            reason = "residual_slab_not_certified"
            entry["slab"] = "inconclusive"
            break
        entry["slab"] = "certified"
        entry["residual_upper"] = str(replay["upward"](report[1]))
        eta = rho
        work_err = ((ell+4*rho/27)*(v+rho)*(g+rho/8) - ell*v*g)/lo
        loss_err = (2*ell+4*rho/27)*4*rho/27
        lower = (min(work/lo,work/hi)-loss-work_err-loss_err)/A0**2
        upper = (max(work/lo,work/hi)-loss+work_err+loss_err)/A0**2
        entry["rate_interval"] = replay["outward_pair"](lower,upper)
        entry["band_population_certified"] = f.inner(high,high)>rho**2
        entry["quantization_certified"] = 4*rho/A0 < Q(1,2)
        entry["oracle"] = "growth" if lower>0 else "decay" if upper<0 else "unresolved"
        if not entry["band_population_certified"]:
            reason = "band_population_not_certified"
            break
        if not entry["quantization_certified"]:
            reason = "quantizer_margin_unresolved"
            break
        signals = replay["observe"](int(sample),binding)
        entry["decision"] = replay["classify"](f,*signals,binding)
        if entry["oracle"] == "unresolved":
            reason = "signed_rate_enclosure_contains_zero"
            break
        if entry["oracle"] != expected or entry["oracle"] != entry["decision"]:
            reason = "opposite_sign_certified_for_calibrated_prediction"
            break
    return {"b":str(b),"stop":reason,"windows":rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",type=Path,required=True)
    parser.add_argument("--max-windows",type=int,default=16)
    args = parser.parse_args()
    if not 1 <= args.max_windows <= CAP:
        parser.error(f"--max-windows must be between 1 and {CAP} per branch")
    c,f = replay["load_pinned"](args.pr22_scripts)
    result = {"baseline":replay["PIN"],"n":N,"viscosity":1,"max_windows":args.max_windows,
              "trajectory":advance(c,f,Q(-1,4),args.max_windows),
              "matched_control":advance(c,f,Q(1,4),args.max_windows)}
    print(json.dumps(result,sort_keys=True,separators=(",",":")))


if __name__ == "__main__":
    main()
