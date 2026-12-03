#!/usr/bin/env python3
"""Sum enstrophy across the dyadic receivers of the fixed PR22 trajectory."""
import argparse
from fractions import Fraction as Q
from hashlib import sha256
import json
from math import factorial, isqrt
from pathlib import Path
from runpy import run_path

flow = run_path(str(Path(__file__).with_name("dyadic_transfer.py")))
fixed, fixture = flow["fixed"], flow["fixture"]
ref = fixture["ref"]
check = ref["check"]
N, A = fixed["N"], fixed["A"]
ROOTS = (Q(3, 2)*fixed["ORIGIN_ROOT"], 2*fixed["ORIGIN_ROOT"])
RADII = (Q(13, 10), Q(9, 5))


def sqrt_upper(value, bits=180):
    scale = 2**bits
    root = isqrt((value * scale**2).__floor__())
    return Q(root if root**2 == value * scale**2 else root + 1, scale)


def show(value, upper=True):
    direction = 1 if upper else -1
    return str(direction*flow["side"]["upward"](direction*value, 900))


def shell_event(base, waves, epoch=0):
    # Each positive sine k has Fourier pair of total squared norm waves[k]/2.
    # The source is a Parseval reading on the entire annulus (32,64].
    shell_square = sum(sum(z.abs_squared() for z in v) for (_,k),v in base.items()
                       if 32**2 < fixed["dot"](k,k) <= N*N)
    shell_square += sum(w/2 for k,w in waves.items() if 32 < k <= N)
    signature = [(list(k), [[str(z.re),str(z.im)] for z in v])
                 for (_,k),v in sorted(base.items())]
    source = sha256(json.dumps([signature, sorted((k,str(w)) for k,w in waves.items()),
                                "positive-sine-z"], separators=(",",":")).encode()).hexdigest()
    tag = (ref["PIN"],source,"nu=1","scale=32","unit-radius-(32,64]","physical-t=0",epoch)
    code = 2*N**4*shell_square
    check(code in (0,1), "source outside declared shell readout domain")
    integer = int(code)*ref["M"]
    primary = tuple(integer % p for p in ref["LANES"])
    return (tag,primary), (tag,integer % (ref["M"]+1))


def decode(f, events, tag):
    (bp,p), (bs,s) = events
    check(bp == bs == tag, "source/operation/scale/epoch binding mismatch")
    value = f.signed_star_readout(p,s)
    check(value in (0,ref["M"]), "undeclared shell mass")
    return Q(value,ref["M"]*2*N**4)


def profiles(c,f):
    base = {k:c.scale_vector(v,A) for k,v in f.velocity(1,fixed["PHASE"]).items()}
    check(all(fixed["dot"](k,k)<=9 for _,k in base), "base support")
    check(sum(sqrt_upper(sum(z.abs_squared() for z in v)) for v in base.values())<=708,
          "base Wiener budget")
    sets = {"compensated":fixture["weights"](N),
            "low-only":{k:fixture["BASE_WEIGHT"] for k in fixture["FIXED"]}}
    events = {name:shell_event(base,w) for name,w in sets.items()}
    check(events["compensated"][0][1]==events["low-only"][0][1], "missing saturation")
    p,s = events["compensated"]
    ref["rejected"](lambda:decode(f,(p,events["low-only"][1]),p[0]))
    stale = shell_event(base,sets["compensated"],1)[1]
    check(stale[1]==s[1], "stale control differs in value")
    ref["rejected"](lambda:decode(f,(p,stale),p[0]))
    check(fixture["moments"](sets["compensated"])==fixture["moments"](sets["low-only"]),
          "ordinary initial energy, gradient or Laplace moments differ")
    snapshots = [fixture["snapshot"](c,f,fixed["PHASE"],waves,name)[0]
                 for name,waves in sets.items()]
    check(snapshots[0]==snapshots[1],"legacy displaced observation differs")
    result = {}
    for name,waves in sets.items():
        check(set(waves)<=set((*fixture["FIXED"],N)), "uncovered initial support")
        check(all(waves[k] < Q(1,256) for k in fixture["FIXED"]), "low amplitude")
        primary,sister = events[name]
        measured = decode(f,events[name],primary[0])
        # At most the two conjugate far coefficients occupy the observed shell.
        high = sqrt_upper(2*measured)
        check(high**2==2*measured and high**2==waves.get(N,0), "Fourier oracle")
        candidates = [(r,708*r**3+Q(3,16)*r**16+high*r**N) for r in RADII]
        admissible = [(r,size) for r,size in candidates if 4*size*ROOTS[-1]<1]
        check(bool(admissible), "no tested radius is contractive")
        r,size = max(admissible)
        result[name] = dict(radius=r,size=size,far_amplitude=high/2,
                            source=primary[0][1],primary=primary[1],sister=sister[1])
    return result


def exterior(norm, r, cutoff):
    # x/r^x decreases from cutoff onwards since log(r) >= (r-1)/r.
    check(r>1 and cutoff*(r-1)>r, "radial multiplier monotonicity")
    return (cutoff*norm/(r**cutoff*A))**2


def majorant(size, root, sharpen=False):
    x=4*size*root
    if x>=1:
        return None
    # Catalan_n <= 4^(n-1) for n>=1, from successive ratios <4.
    return size*(1+x/(4*(1-x))) if sharpen else size/(1-x)


def leading_bound(start, b, tau, beta):
    # |v_j| <= |B|^j (71+j*N*50), also valid with heat integrals <= tau^j/j!.
    z=beta*b*tau
    ratio=Q(start+1,start**2)*z
    first=(N*start+3)*(71+start*N*50)*z**start/(A*factorial(start))
    check(0<=ratio<1,"geometric leading sum")
    return first**2/(1-ratio**2)


def summed(c,f,profiles):
    _,_,vec,initial=flow["routes"](c,f)
    target,control=flow["CROSS"],flow["CONTROL"]
    coeff=fixed["coefficients"](initial,targets=(target,control))
    centers={k:flow["quartic_center"](c,f,k,initial)[0] for k in (target,control)}
    beta,eps=c.two_pi_bounds()
    rows=[]
    for root in ROOTS:
        tau=root**2
        pair=flow["explicit_crossing"](c,vec,coeff,root,2,centers,True)
        lo,hi=map(Q,pair["energy"])
        tail={}
        leading={}
        for name,p in profiles.items():
            norm=majorant(p["size"],root)
            check(norm is not None,"weighted contraction failed")
            # j>=4 receivers lie outside radius 256. For low-only use radius 128
            # to cover the ENTIRE j>=2 sum, including the first receiver.
            cutoff=4*N if name=="compensated" else 2*N
            tail[name]=exterior(norm,p["radius"],cutoff)
            leading[name]={str(j):show(leading_bound(j,p["far_amplitude"],tau,beta+eps))
                           for j in (2,4,8)}
        check(tail["low-only"]<lo, "matched actual dyadic-sum comparison unresolved")
        rows.append({"physical_time":str(tau/ref["N"]**2),
                     "first_pair":pair["energy"],"compensated_sum":[show(lo,False),show(hi+tail["compensated"])],
                     "compensated_exterior_256_upper":show(tail["compensated"]),
                     "low_only_exterior_128_upper":show(tail["low-only"]),
                     "minimal_chain_sum_upper":leading})
    gain=Q(rows[1]["compensated_sum"][0])-Q(rows[0]["compensated_sum"][1])
    check(gain>0,"aggregate gain unresolved")
    return {"rows":rows,"net_gain_lower":show(gain,False)}


def carry(profiles):
    # This experiment intentionally preserves the noncompact upper spectrum
    # at the incoming endpoint. No refitting low and far leaves after restart.
    a,b=ROOTS
    duration=sqrt_upper(b*b-a*a)
    data={}
    for name,p in profiles.items():
        row={}
        for policy in ("geometric","catalan"):
            sharp=policy=="catalan"
            incoming=majorant(p["size"],a,sharpen=sharp)
            check(incoming is not None,"incoming weighted norm unavailable")
            outgoing=majorant(incoming,duration,sharpen=sharp)
            row[policy]={"incoming_norm_upper":show(incoming),"restart_ratio_upper":show(4*incoming*duration),
                         "status":"enclosed" if outgoing is not None else "inconclusive"}
            if outgoing is not None:
                cutoff=4*N if name=="compensated" else 2*N
                row[policy]["terminal_exterior_upper"]=show(exterior(outgoing,p["radius"],cutoff))
        data[name]=row
    return data


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",required=True,type=Path)
    parser.add_argument("--task",choices=("sum","carry"),required=True)
    args=parser.parse_args()
    c,f=ref["load_pinned"](args.pr22_scripts)
    data=profiles(c,f)
    result=summed(c,f,data) if args.task=="sum" else carry(data)
    print(json.dumps({"task":args.task,"initial_observations":data,"result":result},
                     default=str,separators=(",",":"),sort_keys=True))


if __name__=="__main__":
    main()
