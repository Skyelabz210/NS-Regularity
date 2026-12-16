#!/usr/bin/env python3
"""Compare two upper bounds for forcing across a fixed Fourier cutoff."""
import argparse
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path
from runpy import run_path

tail = run_path(str(Path(__file__).with_name("fixed_radius_tail.py")))
check, show = tail["check"], tail["show"]
CAP = 512
MOMENT_SCALE = 16


def moment(k):
    return 1 + Q(min(sum(map(abs, k)), CAP), MOMENT_SCALE)


def compare(slabs, J, beta, localized):
    lo, hi = beta
    incoming = Q(0)
    rows = []
    for left, right, P, G, e, h2, m in slabs:
        H = isqrt(h2) + int(isqrt(h2)**2 != h2)
        budget = 2*e
        rate = lo*(lo*J*J - J*(P+e+budget) - G-J*e)
        if rate <= 0 or 4*h2 > J*J:
            return {"pass": False, "time": str(left/tail["n2"]),
                    "failed": "damping" if rate <= 0 else "support",
                    "decay_lower": show(rate, False)}
        # Interactions P x R and R x P can cross J only for |k_R| > J-H.
        # R here is the difference between the true low projection and P.
        edge = min(e, m/(1+Q(J-H, MOMENT_SCALE))) if localized else e
        d_all = min(J*e, MOMENT_SCALE*m) if localized else J*e
        d_edge = min(J*edge, d_all)
        force = hi*(P*d_edge + G*edge + e*d_all)
        row = {"time": str(left/tail["n2"]), "end": str(right/tail["n2"]),
               "incoming": show(incoming), "budget": show(budget),
               "forcing_upper": show(force), "decay_lower": show(rate, False),
               "forcing_over_capacity": show(force/(rate*budget)),
               "edge_error_upper": show(edge), "edge_derivative_upper": show(d_edge)}
        if force > rate*budget or incoming > budget:
            return dict(row, **{"pass": False, "failed": "forcing" if force > rate*budget else "incoming"})
        dt = right-left
        equilibrium = force/rate
        upper = min(max(incoming, equilibrium), incoming/(1+rate*dt) + force*min(dt,1/rate))
        incoming = Q(show(upper))
        row["outgoing"] = str(incoming)
        rows.append(row)
    return {"pass": True, "slabs": rows}


def successful(slabs, K, beta, localized):
    passed = [j for j in range(K, CAP+1) if compare(slabs,j,beta,localized)["pass"]]
    check(passed and passed == list(range(passed[0], CAP+1)), "noncontiguous threshold")
    return passed[0]


def experiment(c, f):
    out, packets = {}, {}
    q, eps = c.two_pi_bounds()
    beta = (q-eps, q+eps)
    times = [tail["b"], tail["b"]+tail["h"]]
    for name, profile in tail["ep"]["sums"]["profiles"](c,f).items():
        s, K = (Q(121,100),100) if name == "compensated" else (Q(31,20),45)
        full, _, pairs = tail["oracle"](c,f,name,s,K)
        capped, base, _ = tail["oracle"](c,f,name,s,K,CAP)
        _, weighted, _ = tail["oracle"](c,f,name,s,K,CAP,moment)
        check(all(x[:2]==y[:2] for x,y in zip(base,weighted)) and len(base)==len(weighted)==4,
              "unmatched inherited slabs")
        slabs = [(*x,y[4]) for x,y in zip(base,weighted)]
        start, current, old_read, new_read = tail["common_packets"](f,capped,profile["source"],s,K)
        packets[name] = current
        old = successful(slabs,K,beta,False)
        new = successful(slabs,K,beta,True)
        check(new < old, "edge bound did not lower the sufficient cutoff")
        coarse_failure = compare(slabs,old-1,beta,False)
        repaired = compare(slabs,old-1,beta,True)
        check(coarse_failure["failed"]=="forcing" and repaired["pass"], "matched adjacent control")
        at_new = compare(slabs,new,beta,True)
        midpoint_tail = capped[times[1]][1] + Q(at_new["slabs"][2]["outgoing"])
        _, stride = tail["cov"]["segment"](new_read+midpoint_tail,tail["h"],s,beta[1])
        check(Q(stride["duration"])==tail["h"]/tail["n2"],"stride duration")
        out[name] = {
            "source": profile["source"], "radius": str(s), "low_observation_cutoff": K,
            "unit_time_per_physical_time": tail["n2"], "beta_bounds": list(map(str,beta)),
            "at_previous_and_current": [
                {"physical_time": str(t/tail["n2"]), "primary": frame[0][1], "sister": frame[1][1],
                 "tag": frame[0][0], "low_readout": str(read), "full_oracle": tail["pair_interval"](full[t][0]["full"])}
                for t, frame, read in zip(times,(start,current),(old_read,new_read))],
            "old_first_pass": old, "new_first_pass": new, "old_adjacent_failure": coarse_failure,
            "new_at_old_failure": repaired, "new_adjacent_failure": compare(slabs,new-1,beta,True),
            "new_at_threshold": at_new, "new_lattice_cardinality": tail["lattice"](new),
            "previous_lattice_cardinality": tail["lattice"](old), "restart": stride,
            "midpoint_middle_upper": show(capped[times[1]][1]), "midpoint_combined_tail": show(midpoint_tail),
            "matched_slabs": [[str(a) for a in block] for block in slabs],
            "cost": {"source_epochs": 2, "reference_events_including_duplicate": 3, "lanes_per_event": 7,
                     "live_sensor_queries": 0, "additional_packets_for_edge": 0,
                     "residual_assemblies": 3, "defect_pairs_per_assembly": pairs,
                     "nonzero_midpoint_predictor_vectors": full[times[1]][0]["retained"],
                     "integer_guards_per_rule": CAP-K+1}}
    tail["ref"]["rejected"](lambda: tail["decode"](f,(packets["compensated"][0],packets["low-only"][1]),
                                                  packets["compensated"][0][0]))
    return out


def signed_pair(c):
    # Matched control for the next ticket. Half squared velocity norm of ±k.
    J = 256
    zero = c.GaussianRational()
    half = c.GaussianRational(re=Q(1,2))
    result = {}
    for phase in (-1, 1):
        field = {}
        for sign in (-1,1):
            c.add_term(field,0,(sign,0,0),(zero,half,zero))
            c.add_term(field,0,(0,sign*J,0),(zero,zero,half))
            receiver = c.GaussianRational(im=Q(sign*phase,2))
            c.add_term(field,0,(sign,sign*J,0),(zero,zero,receiver))
        c.validate_poly(field)
        interaction = c.nonlinear(field)
        energy = Q(0)
        work = Q(0)
        for sign in (-1,1):
            k = (0,(sign,sign*J,0))
            for a, n in zip(field[k],interaction[k]):
                energy += a.abs_squared()/2
                work -= a.re*n.re + a.im*n.im
        check(energy==Q(1,4) and work==-Q(phase*J,4),"complete projected triad")
        result[str(phase)] = {"receiver_pair_half_energy": str(energy),
                              "pair_nonlinear_work_over_two_pi": str(work)}
    # For these solutions V_y=exp(-beta^2*t) cos(beta*x), and the vertical
    # velocity is a passive scalar. For y frequency J the two shifts in x
    # have combined l1 operator norm at most beta*J.
    dt = Q(1,2**29)
    centre, eps = c.two_pi_bounds()
    lo, hi = centre-eps, centre+eps
    rate = hi*J
    check(rate*dt < 1, "carrier growth bound")
    mass = 1/(1-rate*dt)
    def variation(n, initial):
        return hi**2*(n*n+J*J)*dt*initial + rate*dt*mass
    d0, d1, d2 = variation(0,Q(1,2)), variation(1,Q(1,2)), variation(2,0)
    # Product error for -a Re(conj(z_1) i (z_0+z_2)). Both conjugates included.
    work_error = hi**2*dt/4 + d1*mass + (d0+d2)/2
    check(d1 < Q(1,2) and work_error < Q(1,4),"phase sign not enclosed")
    work_lo = dt*lo*J*(Q(1,4)-work_error)
    work_hi = dt*hi*J*(Q(1,4)+work_error)
    loss_lo = 2*dt*lo**2*(1+J*J)*(Q(1,2)-d1)**2
    loss_hi = 2*dt*hi**2*(1+J*J)*(Q(1,2)+d1)**2
    check(loss_lo > work_hi, "viscous loss does not decide net pair energy")
    for phase in (-1,1):
        signed = (work_lo,work_hi) if phase==-1 else (-work_hi,-work_lo)
        result[str(phase)]["integrated_signed_work"] = list(map(str,signed))
        result[str(phase)]["integrated_viscous_loss"] = list(map(str,(loss_lo,loss_hi)))
        result[str(phase)]["pair_energy_change"] = list(map(str,(signed[0]-loss_hi,signed[1]-loss_lo)))
    return {"J": J, "unit_time_interval": ["0",str(dt)], "matched_phase_control": result}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts", type=Path, required=True)
    parser.add_argument("--task", choices=("edge-split","signed-pair"), required=True)
    args = parser.parse_args()
    c, f = tail["ref"]["load_pinned"](args.pr22_scripts)
    report = experiment(c,f) if args.task=="edge-split" else signed_pair(c)
    print(json.dumps({"task":args.task,"results":report},sort_keys=True,separators=(",",":")))
