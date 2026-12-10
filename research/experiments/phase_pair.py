#!/usr/bin/env python3
"""Independent heat-factor audit of a populated conjugate Fourier pair."""
import argparse
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path

PRIMES = (2, 3, 5, 7, 11, 13)


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def two_pi():
    # Machin's identity and alternating even/odd partial sums for arctan.
    def arctan(n):
        x = Q(1,n)
        lower = sum((-1)**k*x**(2*k+1)/(2*k+1) for k in range(16))
        return lower, lower+x**33/33
    a, b = arctan(5)
    c, d = arctan(239)
    lo, hi = Q(62831853071795,10**13), Q(62831853071796,10**13)
    require(lo < 32*a-8*d <= 32*b-8*c < hi, "two-pi enclosure")
    return lo, hi


def heat(rate_lo, rate_hi, dt, mean):
    # Alternating cubic and quartic bounds on exp(-x). For the time mean
    # over [0,dt], each degree k acquires a factor 1/(k+1).
    def polynomial(x, degree):
        term = Q(1)
        total = term
        for k in range(1,degree+1):
            term *= -x/k
            total += term/(k+1) if mean else term
        return total
    require(0 <= rate_lo <= rate_hi and rate_hi*dt < 1, "heat range")
    return polynomial(rate_hi*dt,3), polynomial(rate_lo*dt,4)


def outward(lo, hi):
    require(lo <= hi, "reversed interval")
    scale = 2**110
    return [str(Q((scale*lo).__floor__(),scale)), str(Q((scale*hi).__ceil__(),scale))]


def signed_packet(data, phase, r, second=0):
    # v_1=1/2 and z_0=1/2 are real; Im z_1=phase*r from the specified datum.
    # -4 Re(conj(z_1) i v_1 z_0)/r is exactly ±1 on this input contract.
    vr, zr, zi = Q(data["shear_coefficient"]), Q(data["donor_coefficient"]), phase*r
    code = -4*zi*vr*zr/r
    require(code in (-1,1), "quantizer domain")
    datum = [data["J"],data["viscosity"],str(vr),str(zr),str(zi),str(second)]
    identity = hashlib.sha256(json.dumps(datum,separators=(",",":")).encode()).hexdigest()
    binding = [identity,"unit-periodic","t=0","initial signed triad","scale=4/r",str(r)]
    return {"binding":binding,"primary":[int(code)%p for p in PRIMES]}


def decode(packet, expected):
    require(packet["binding"]==expected, "wrong source or epoch")
    candidates = [x for x in (-1,1) if [x%p for p in PRIMES]==packet["primary"]]
    require(len(candidates)==1,"unresolved phase code")
    return candidates[0]


def bounds(J, dt, r, phase):
    lo, hi = two_pi()
    # Remove the common y diffusion from z_n. The two shifts have combined
    # l1 operator norm at most beta*J; a single coefficient costs half as much.
    rate = hi*J
    mass0 = Q(1,2)+r
    require(rate*dt<1,"row growth")
    mass = mass0/(1-rate*dt)
    shift = rate*dt*mass/2
    d1 = hi**2*dt*r + shift
    product_err = d1*mass + 2*r*shift
    require(product_err < r/2 and d1 < r,"interval no longer resolves phase")
    A, B = heat(lo**2*(2*J*J+1),hi**2*(2*J*J+1),dt,True)
    mag_lo = dt*lo*J*A*(r/2-product_err)
    mag_hi = dt*hi*J*B*(r/2+product_err)
    # z_2 starts empty. Its contribution is internal to the upper shell.
    # Removing its possible signed work cannot change the sign from donor z_0.
    internal_upper = dt*hi*J*B*(r+d1)*shift
    require(internal_upper < mag_lo, "low-to-receiver work unresolved")
    work = (mag_lo,mag_hi) if phase==-1 else (-mag_hi,-mag_lo)
    A, B = heat(2*lo**2*J*J,2*hi**2*J*J,dt,True)
    loss = (2*dt*lo**2*(1+J*J)*A*(r-d1)**2, 2*dt*hi**2*(1+J*J)*B*(r+d1)**2)
    balance = (work[0]-loss[1],work[1]-loss[0])

    # The n=1 integrating factor exactly cancels the decaying shear factor.
    # At time t, |w0+w2-1/2| <= beta*J*t*mass, giving this Duhamel remainder.
    remainder = rate**2*dt**2*mass/4
    centre_lo, centre_hi = phase*r-hi*J*dt/4, phase*r-lo*J*dt/4
    require(centre_lo*centre_hi>0, "endpoint sign ambiguity")
    lower = min(abs(centre_lo),abs(centre_hi))-remainder
    upper = max(abs(centre_lo),abs(centre_hi))+remainder
    require(lower>0, "endpoint lower bound")
    A, B = heat(2*lo**2*(J*J+1),2*hi**2*(J*J+1),dt,False)
    endpoint = (A*lower**2-r*r, B*upper**2-r*r)
    require(max(balance[0],endpoint[0])<=min(balance[1],endpoint[1]),"inconsistent energy balance")
    return {"initial_pair_energy":str(r*r),"initial_work_over_beta":str(-phase*J*r/2),
            "work":outward(*work),"loss":outward(*loss),"net_by_balance":outward(*balance),
            "net_by_endpoint":outward(*endpoint)}


def adjacent_donor(data):
    # At t=0 the shear has exactly two Fourier coefficients. At (1,J,0)
    # they multiply z_0 and z_2. In both controls z_1=-i*r.
    r, J = Q(data["contrast_receiver"]), data["J"]
    rows = {}
    for donor in (-1,1):
        measured = signed_packet(data,-1,r,second=donor)
        decoded = decode(measured,measured["binding"])
        first = J*r*Q(1,2)
        second = J*r*donor
        total = first+second
        require(decoded==1 and (total>0)==(donor==1),"adjacent donor collision")
        rows[str(donor)] = {"first_work_over_beta":str(first),"second_work_over_beta":str(second),
                             "full_work_over_beta":str(total),"first_triad_primary":measured}
    require(rows["-1"]["first_triad_primary"]["primary"]==rows["1"]["first_triad_primary"]["primary"],
            "retained numeric observations differ")
    return {"J":J,"time":"0","receiver_magnitude":str(r),"controls":rows,
            "initial_phase_packets":2,"primary_lanes_per_packet":6,"sisters":0,"live_queries":0}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fixture",type=Path)
    parser.add_argument("--task",choices=("audit","contrast","adjacent-donor"),required=True)
    args = parser.parse_args()
    data = json.loads(args.fixture.read_bytes())
    J, dt = data["J"], Q(data["duration"])
    require(J==256 and dt==Q(1,2**29) and data["viscosity"]==1 and
            Q(data["shear_coefficient"])==Q(data["donor_coefficient"])==Q(1,2),"frozen test")
    if args.task=="adjacent-donor":
        print(json.dumps(adjacent_donor(data),sort_keys=True,separators=(",",":")))
        return
    r = Q(data["base_receiver"] if args.task=="audit" else data["contrast_receiver"])
    require(r>0,"positive receiver magnitude")
    rows = {str(s):bounds(J,dt,r,s) for s in (-1,1)}
    for phase in (-1,1):
        row = rows[str(phase)]
        require(all(-phase*Q(x)>0 for x in row["work"]),"work sign")
        for key in ("net_by_balance","net_by_endpoint"):
            want_gain = args.task=="contrast" and phase==-1
            require(all((Q(x)>0 if want_gain else Q(x)<0) for x in row[key]),"net sign")
    output = {"J":J,"interval":["0",str(dt)], "receiver_magnitude":str(r),"phases":rows,
              "reference_initial_modes_per_source":3,"conjugates_per_source":3,
              "live_queries":0,"initial_phase_packets":0}
    if args.task=="contrast":
        packets = {s:signed_packet(data,s,r) for s in (-1,1)}
        for s,p in packets.items():
            require(decode(p,p["binding"])==-s,"readout")
            try:
                decode(p,packets[-s]["binding"])
            except ValueError:
                pass
            else:
                raise ValueError("wrong source accepted")
        output.update(initial_phase_packets=2,primary_lanes_per_packet=6,sisters=0,packets=packets)
    print(json.dumps(output,sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
