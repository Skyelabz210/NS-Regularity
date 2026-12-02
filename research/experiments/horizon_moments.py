#!/usr/bin/env python3
"""Bound the PR22 high-pass rate using physical L2 and Linfinity moments."""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
from runpy import run_path

ref = run_path(str(Path(__file__).with_name("pr22_windows.py")))
A = ref["A0"]
DT = ref["DELTA"]
SMOOTHING = Q(1, 2**19)
RADIUS_CAP = 512


def paid_radius(c, poly, eta):
    """Sufficient dyadic tube via the same full nonlinear residual as the slab test."""
    size = c.majorant(poly)
    residual = c.residual_majorant(poly, 1, DT)
    margin = 1 - SMOOTHING*(2*size + RADIUS_CAP)
    if margin <= 0:
        return None
    rho = c.round_up((eta + DT*residual)/margin, 2**20)
    return rho if 0 < rho <= RADIUS_CAP else None


def base_moments(c, f, field, b):
    lap = c.positive_laplacian(field)
    high = {key: vec for key, vec in field.items() if c.norm_squared(key[1]) > 4}
    high_lap = c.positive_laplacian(high)
    work = -f.inner(high_lap, c.nonlinear(field))
    loss = f.inner(high_lap, high_lap)
    c.require(f.inner(field, lap) == A**2 and loss == 2*A**2, "derivative L2 identities")
    c.require(work == -A**3*b/2, "high-pass nonlinear pairing")
    return work, loss, f.inner(high, high)


def rate_enclosure(c, work, loss, radius):
    q, eps = c.two_pi_bounds()
    lo, hi = q-eps, q+eps
    # L∞ velocity, L2 gradient and high-pass L2 Laplacian bounds of f0.
    vel, grad, lap = Q(5*A,4), A, 566
    c.require(lap**2 >= loss, "Laplacian majorant")
    dz = radius/8  # mean-free velocity L∞ and gradient L2 errors
    dl = 4*radius/27
    work_error = ((lap+dl)*(vel+dz)*(grad+dz) - lap*vel*grad)/lo
    loss_error = (2*lap+dl)*dl
    transfer = (min(work/lo,work/hi)-work_error, max(work/lo,work/hi)+work_error)
    viscous = (max(0,loss-loss_error), loss+loss_error)
    return tuple(x/A**2 for x in (transfer[0]-viscous[1], transfer[1]-viscous[0]))


def endpoint_bound(c, eta, radius, report):
    """Mean-zero endpoint rule from NS_CONTINUATION_CERTIFICATE.md, in unit variables."""
    size, residual = report
    q, eps = c.two_pi_bounds()
    decay = 1/(1+(q-eps)**2*DT)
    bound = decay*eta + DT*residual + SMOOTHING*(2*size*radius + radius**2)
    return min(radius, c.round_up(bound, 2**96))


def trial(c, f, b, kind, limit, early_tight, heat=False):
    shape = f.velocity(1,b)
    base = {key:c.scale_vector(vec,A) for key,vec in shape.items()}
    c.require((0,(0,0,0)) not in base, "nonzero mean")
    work, loss, population = base_moments(c, f, base, b)
    sample = 4*f.displaced_x_velocity(shape,1)
    c.require(sample == 4*b, "displaced sensor calibration")
    expected = "growth" if sample < 0 else "decay"

    # Change predictor at t=8*DT in unit time, continuously from the same base.
    increment = {}
    if kind == "linear":
        q, _ = c.two_pi_bounds()
        c.add_scaled(increment, c.positive_laplacian(base), -DT*q*q)
        c.add_scaled(increment, c.nonlinear(base), -DT*q)
    c.require((0,(0,0,0)) not in increment, "predictor changes the mean")

    eta = Q(0)
    endpoint = base
    rows = []
    reason = "requested_horizon"
    scale = ref["outward_pair"]
    for epoch in range(limit):
        poly = dict(base)
        if epoch >= 8 and increment:
            c.add_scaled(poly, increment, epoch-8)
            c.add_scaled(poly, increment, 1, degree_offset=1)
        start = {k:v for k,v in poly.items() if k[0] == 0}
        c.require(start == endpoint, "unpaid candidate jump")
        radius = Q(2**epoch,128) if epoch <= 8 and not early_tight else paid_radius(c, poly, eta)
        binding = ref["context"](b, epoch)
        row = {"window":epoch+1, "time":list(binding[-2:]), "eta":str(eta),
               "rho":None if radius is None else str(radius)}
        rows.append(row)
        if radius is None:
            reason = "radius_policy_cap"
            break
        report = c.slab_report(poly, 1, DT, eta, SMOOTHING, radius)
        if report is None:
            reason = "residual_slab_unresolved"
            break
        row["residual_upper"] = str(ref["upward"](report[1]))
        row["unrepresented_candidate_A3_tail_upper"] = str(radius)
        drift = max(epoch-7,0) * c.majorant(increment)
        effective = radius + drift
        bounds = rate_enclosure(c, work, loss, effective)
        row["rate_interval"] = scale(*bounds)
        row["drift_A3_upper"] = str(ref["upward"](drift))
        row["occupied"] = population > (effective/8)**2
        row["quantized"] = 4*(effective/8)/A < Q(1,2)
        if not row["occupied"] or not row["quantized"]:
            reason = "occupancy_unresolved" if not row["occupied"] else "sensor_margin_unresolved"
            break
        primary, sister = ref["observe"](int(sample), binding)
        row["sister"] = sister[1]
        row["decision"] = ref["classify"](f, primary, sister, binding)
        row["oracle"] = "growth" if bounds[0]>0 else "decay" if bounds[1]<0 else "unresolved"
        if row["oracle"] == "unresolved":
            reason = "signed_rate_enclosure_contains_zero"
            break
        c.require(expected == row["decision"] == row["oracle"], "certified sensor disagreement")
        eta = endpoint_bound(c, eta, radius, report) if heat else radius
        if heat:
            row["endpoint_A3_upper"] = str(eta)
        endpoint = c.end_field(poly)
    return {"b":str(b), "stop":reason, "rows":rows}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts", type=Path, required=True)
    p.add_argument("--predictor", choices=("constant","linear"), required=True)
    p.add_argument("--max-windows", type=int, choices=range(9,33), required=True)
    p.add_argument('--early-tight', action='store_true',
                   help='apply the sufficient radius selection from the initial slab')
    p.add_argument("--compare-endpoint", action="store_true",
                   help="repeat the paid chain with the certified mean-zero endpoint rule")
    args = p.parse_args()
    c, f = ref["load_pinned"](args.pr22_scripts)
    grids = {str(k):ref["positions"](k) for k in (32,256,512)}
    c.require(grids == {"32":None, "256":(1,2,0), "512":(2,4,0)}, "fixed sensor layout")
    result = {"baseline":ref["PIN"], "n":ref["N"], "viscosity":1, "grids":grids,
              "predictor":args.predictor, "cap":args.max_windows}
    if args.early_tight:
        result["early_tight"] = True
    for name, b in (("trajectory",Q(-1,4)), ("matched_control",Q(1,4))):
        result[name] = trial(c,f,b,args.predictor,args.max_windows,args.early_tight)
    if args.compare_endpoint:
        result["heat_endpoint"] = {name:trial(c,f,b,args.predictor,args.max_windows,args.early_tight,heat=True)
                                   for name,b in (("trajectory",Q(-1,4)),("matched_control",Q(1,4)))}
    print(json.dumps(result,sort_keys=True,separators=(",",":")))


if __name__ == "__main__":
    main()
