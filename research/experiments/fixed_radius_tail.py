#!/usr/bin/env python3
"""Fixed-radius residual oracle and low-mode renewal on the populated fixtures."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
from runpy import run_path
import json

ep=run_path(str(Path(__file__).with_name("unweighted_endpoint.py")))
cov,work,ref=ep["coverage"],ep["work"],ep["ref"]
b,h,a,n2=ep["b"],ep["h"],ep["a"],ep["n2"]
check,show=ep["check"],ep["show"]
BITS=112
GRID=1<<BITS


def lattice(K):
    return sum(2*isqrt(K*K-i*i-j*j)+1 for i in range(-K,K+1)
               for j in range(-isqrt(K*K-i*i),isqrt(K*K-i*i)+1))


@lru_cache(None)
def roots(s):
    lo=hi=int(s*GRID)
    if Q(hi,GRID)<s: hi+=1
    below=[];above=[]
    for _ in range(64):
        lo=isqrt(lo*GRID)
        x=hi*GRID
        hi=isqrt(x)
        if hi*hi!=x: hi+=1
        below.append(lo);above.append(hi)
    return below,above


@lru_cache(None)
def weight(s,k2):
    unit=1<<64
    v=k2*unit**2
    lo=isqrt(v);hi=lo+(lo*lo!=v)
    lows,highs=roots(s)
    def evaluate(e,powers,up):
        integer,mask=divmod(e,unit)
        value=GRID
        for j,w in enumerate(powers):
            if mask & (1<<(63-j)):
                value=(value*w+(GRID-1 if up else 0))//GRID
        return s**integer*Q(value,GRID)
    return evaluate(lo,lows,False),evaluate(hi,highs,True)


def magnitude(v):
    square=ep["vector_norm_squared"](v)
    low=ep["coverage"]["lower_root"](square,2,BITS)
    return low,low if low**2==square else low+Q(1,GRID)


def norm_rows(poly,s,cap=None,extra_weight=None):
    rows=[]
    for (power,k),v in poly.items():
        k2=sum(t*t for t in k)
        rlo,rhi=weight(s,k2 if cap is None else min(k2,cap**2))
        if extra_weight is not None:
            factor = extra_weight(k)
            rlo, rhi = rlo * factor, rhi * factor
        lo,hi=magnitude(v)
        rows.append((power,k2,rlo*lo,rhi*hi))
    return rows


def residual_data(c,f,name,s,cap=None,extra_weight=None):
    P,V,*_=ep["reference"](c,f,name)
    q,eps=c.two_pi_bounds()
    p=dict(P)
    c.add_scaled(p,V,1,degree_offset=1)
    lap=c.positive_laplacian(p)
    nonlinear=c.nonlinear(p)
    defect=dict(V)
    c.add_scaled(defect,lap,q*q)
    c.add_scaled(defect,nonlinear,q)
    out=[Q(0)]*3
    for block,factor in ((defect,1),(lap,eps*(2*q+eps)),(nonlinear,eps)):
        for m,_,_,hi in norm_rows(block,s,cap,extra_weight):
            out[m]+=factor*hi
    waves=ep["fixture"]["weights"](64) if name=="compensated" else {
        k:ep["fixture"]["BASE_WEIGHT"] for k in ep["fixture"]["FIXED"]}
    initial_error=sum(s**k * (extra_weight((0,k,0)) if extra_weight else 1) * Q(1,2**128)
                      for k,w in waves.items()
                      if ep["coverage"]["lower_root"](w,2,128)**2!=w)
    return P,V,out,initial_error,len(defect)


def mode_bands(c,P,V,t,s,K,eta,cap=None,extra_weight=None):
    field=dict(P)
    c.add_scaled(field,V,t)
    rows=norm_rows(field,s,cap,extra_weight)
    low=sum(x for _,k,x,_ in rows if k<=K*K)
    low_hi=sum(y for _,k,_,y in rows if k<=K*K)
    high=sum(x for _,k,x,_ in rows if k>K*K)
    high_hi=sum(y for _,k,_,y in rows if k>K*K)
    return {"low":[max(0,low-eta),low_hi+eta],"high":[max(0,high-eta),high_hi+eta],
            "full":[max(0,low+high-eta),low_hi+high_hi+eta],
            "grad":sum(ep["sums"]["sqrt_upper"](Q(k))*y for _,k,_,y in rows),
            "highest":max(k for _,k,_,_ in rows),"retained":sum(k<=K*K for _,k,_,_ in rows)}


def oracle(c,f,name,s,K,cap=None,extra_weight=None):
    P,V,res,eta,defect_terms=residual_data(c,f,name,s,cap,extra_weight)
    left=Q(0); rows={}
    centre=mode_bands(c,P,V,left,s,K,0,cap,extra_weight)
    rows[left]=(mode_bands(c,P,V,left,s,K,eta,cap,extra_weight),eta)
    envelopes=[]
    for t in (a,b,b+h,b+2*h):
        hstep=t-left
        R=sum(v*t**j for j,v in enumerate(res))
        end=mode_bands(c,P,V,t,s,K,0,cap,extra_weight)
        large=max(centre["full"][1],end["full"][1])
        gradient=max(centre["grad"],end["grad"])
        root=ep["sums"]["sqrt_upper"](hstep)
        # Factor two gives an invariant ball only if both explicit gates pass.
        rad=Q(show(2*(eta+hstep*R)))
        check(root*(2*large+rad)<=Q(1,2) and 2*root*(large+rad)<1,"weighted residual gate")
        envelopes.append((left,t,large,gradient,rad,max(centre["highest"],end["highest"])))
        eta=rad
        rows[t]=(mode_bands(c,P,V,t,s,K,eta,cap,extra_weight),eta)
        centre=end;left=t
    return rows,envelopes,defect_terms


def packet(scale,centre,norm,tag):
    lo,hi=norm
    X=(scale*(lo-centre)).__ceil__()
    check((scale*(hi-centre)).__ceil__()==X and abs(X)<=ref["M"],"unresolved low-mode code")
    tagged=tag+(scale,str(centre))
    return (tagged,tuple(X%p for p in ref["LANES"])),(tagged,X%(ref["M"]+1))


def decode(f,pair,expected):
    p,s=pair
    if s is None: return None
    check(p[0]==s[0]==expected,"source/operation/scale/epoch binding mismatch")
    scale,centre=expected[-2:]
    return Q(centre)+Q(f.signed_star_readout(p[1],s[1]),scale)


def common_packets(f,rows,source,s,K):
    initial=rows[Q(0)][0]["low"]
    centre=Q((8*initial[0]).__floor__(),8)
    check(centre<=initial[1]<centre+Q(1,8),"ambiguous calibration")
    times=(b,b+h)
    def tag(t,seq):
        return (ref["PIN"],source,"nu=1","n=32","low weighted Wiener",str(s),K,str(t/n2),seq)
    scale=4096  # Same public grid used by the previous Wiener packet interface.
    start,end=(packet(scale,centre,rows[t][0]["low"],tag(t,0)) for t in times)
    stale=packet(scale,centre,rows[b+h][0]["low"],tag(b+h,1))
    check(stale[1][1]==end[1][1],"same-value epoch control")
    for other in (start,stale):
        ref["rejected"](lambda:decode(f,(end[0],other[1]),end[0][0]))
    check(decode(f,(end[0],None),end[0][0]) is None,"missing sister")
    return start,end,decode(f,start,start[0][0]),decode(f,end,end[0][0])


def pair_interval(bounds):
    return [show(bounds[0],False),show(bounds[1])]


def viscous_guard(slabs,J,beta_lo,beta_hi):
    """Propagate the tail from time zero by paying the forcing from low modes."""
    incoming=Q(0)
    report=[]
    for left,t,P,G,e,max2 in slabs:
        dt=t-left
        low=P+e;gradient=G+J*e
        delta=2*e
        # P has no low-low forcing into >J when J >= twice its support radius.
        # Allow input from both orders involving the certified low error.
        rate=beta_lo*(beta_lo*J**2-J*(low+delta)-gradient)
        if rate<=0:
            return {"pass":False,"failed":"nonpositive_decay_margin","time":str(left/n2),
                    "margin_lower":show(rate,False)}
        if 4*max2>J**2:
            return {"pass":False,"failed":"predictor_pair_support","time":str(left/n2)}
        forcing=beta_hi*e*(J*P+G+J*e)
        if incoming>delta or forcing>rate*delta:
            return {"pass":False,"failed":"forcing_or_incoming_over_budget","time":str(left/n2)}
        equilibrium=forcing/rate
        outgoing=min(max(incoming,equilibrium),
                     incoming/(1+rate*dt)+forcing*min(dt,1/rate))
        report.append({"left":str(left/n2),"right":str(t/n2),"incoming":show(incoming),
                       "budget":show(delta),"decay_lower":show(rate,False),
                       "forcing_upper":show(forcing),"equilibrium_upper":show(equilibrium),
                       "outgoing":show(outgoing)})
        incoming=Q(show(outgoing))
    return {"pass":True,"slabs":report}


def forced_high_witness(c,f,t):
    # Complete compensated cubic from the earlier dyadic experiment, evaluated
    # at the actual nonsquare time: charge the monotone remainder at an upper
    # rational square while retaining the exact leading time factor.
    dy=ep["sums"]["flow"];k=dy["CROSS"]
    _,_,vec,initial=dy["routes"](c,f)
    coeff=dy["fixed"]["coefficients"](initial,targets=(k,))
    centre=dy["quartic_center"](c,f,k,initial)[0]
    q,eps=c.two_pi_bounds();hi=q+eps;lo=q-eps
    root=ep["sums"]["sqrt_upper"](t);T=root**2
    cap=max(2+(i*64+1)**2+(2-i)*64**2 for i in range(3))
    norm=ep["coverage"]["lower_root"](sum(x*x for x in vec))
    lead=lo**2*t**2*norm*(1-hi**2*cap*T)/2
    err=dy["mode_error"](coeff,k,T,root,4,centre,hi,True)
    check(lead>err and 0<=t<=T,"doubled mode not resolved at midpoint")
    return {"mode":k,"amplitude_lower":show(lead-err,False)}


def omitted_shear_control(s,K,t,beta_hi):
    # Add a sine at K+1 of amplitude s^(-(K+1)) to a parallel low shear.
    # The full positive/negative Fourier pair contributes one weighted unit
    # at time zero and exp(-beta^2*(K+1)^2*t) at the actual midpoint.
    n=K+1
    lower=1-beta_hi**2*n*n*t
    check(lower>0 and s**n*s**(-n)==1,"matched heat control")
    return {"radius":str(s),"time":str(t/n2),"mode":[0,n,0],
            "all_retained_modes_identical":True,"full_norm_difference_lower":show(lower,False)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",required=True,type=Path)
    parser.add_argument("--task",choices=("controls","guard-scan"),required=True)
    args=parser.parse_args()
    c,f=ref["load_pinned"](args.pr22_scripts)
    profiles=ep["sums"]["profiles"](c,f)
    out={};packets={}
    for name,p in profiles.items():
        s,K=(Q(121,100),100) if name=="compensated" else (Q(31,20),45)
        rows,slabs,terms=oracle(c,f,name,s,K)
        current=rows[b+h][0]; old=rows[b][0]
        previous,event,held,now=common_packets(f,rows,p["source"],s,K)
        packets[name]=event
        q,eps=c.two_pi_bounds();beta=q+eps
        guard_rows,guard_slabs,_=oracle(c,f,name,s,K,cap=512)
        check(guard_slabs==slabs,"capped evidence changed on the finite predictor")
        guard=viscous_guard(guard_slabs,512,q-eps,beta)
        failed=viscous_guard(guard_slabs,K,q-eps,beta)
        check(guard["pass"] and not failed["pass"],"guard comparison")
        guard_in=Q(guard["slabs"][2]["outgoing"])
        # At this epoch P vanishes in (K,512]. The entire low residual ball
        # pays for that intermediate band even if all omitted modes are populated.
        check(current["highest"]<=K*K and 512>K,"intermediate centre support")
        middle=guard_rows[b+h][1]
        tail=middle+guard_in
        valid=now+tail
        _,slab=cov["segment"](valid,h,s,beta)
        check(held+tail<current["full"][0] and now>=current["full"][1],
              "matched current / stale / omission controls have changed")
        out[name]={"source":p["source"],"radius":str(s),"K":K,"endpoint":str((b+2*h)/n2),
            "previous_low":pair_interval(old["low"]),"current_low":pair_interval(current["low"]),
            "current_full":pair_interval(current["full"]),"oracle_tail":pair_interval(current["high"]),
            "middle_band_upper":show(middle),"guard_tail_upper":show(guard_in),"paid_tail_upper":show(tail),
            "viscous_guard_512":guard,"failed_original_guard":failed,
            "previous_decoded":str(held),"current_decoded":str(now),"current_paid_upper":show(valid),
            "hypothetical_stale_plus_same_tail":show(held+tail),"omitted_tail_candidate":str(now),
            "first_full_oracle_minus_stale_upper":show(current["full"][0]-(held+tail),False),
            "matched_precision":event[0][0][-2],"current_primary":event[0][1],"current_sister":event[1][1],
            "previous_primary":previous[0][1],"previous_sister":previous[1][1],
            "omission_rounding_slack_over_oracle":show(now-current["full"][1],False),
            "initial_weighted_error":show(rows[0][1]),"incoming_weighted_error":show(rows[b][1]),
            "midpoint_weighted_error":show(rows[b+h][1]),"terminal_weighted_error":show(rows[b+2*h][1]),
            "total_lattice_vectors":lattice(K),"nonzero_low_predictor_vectors":current["retained"],
            "residual_power_modes":terms,"sparse_oracle_restart":slab,
            "all_steps_low_uncertainty_carried":True,"universal_omission_control":omitted_shear_control(s,K,b+h,beta)}
        # Derive counts from the actual public field, not a dense FFT grid.
        n0=rows[0][0]["retained"]
        n1=current["retained"]
        out[name]["reference_cost"]={"distinct_low_epochs":2,"events_including_duplicate_epoch_control":3,
            "residue_lanes_per_event":7,"live_instrument_queries":0,"signed_lattice_vectors_including_origin":lattice(K),
            "nonzero_midpoint_predictor_vectors":n1,"nonzero_initial_vectors":n0,
            "residual_assemblies_uncapped_and_capped":2,"residual_time_power_modes_per_assembly":terms}
        # Advance the previous-epoch evidence over its own physical slab as well.
        past_budget=held+guard_rows[b][1]+Q(guard["slabs"][1]["outgoing"])
        out[name]["preceding_same_radius_slab"]=cov["segment"](past_budget,h,s,beta)[1]
        if name=="compensated":
            witness=forced_high_witness(c,f,b+h)
            k2=sum(x*x for x in witness["mode"])
            witness["weighted_pair_lower"]=show(2*weight(s,k2)[0]*Q(witness["amplitude_lower"]),False)
            out[name]["positive_omitted_mode"]=witness
        if args.task=="guard-scan":
            # The cap-512 residual bounds also bound every smaller measured low band.
            # Test sufficiency of the same conservative P,G,e inputs for each J.
            # Only use candidate J that contain the entire predictor.
            first_failure_counts={}
            successful=[]
            for J in range(K,513):
                if any(block[-1]>J*J for block in guard_slabs):
                    first_failure_counts["incomplete_predictor"]=first_failure_counts.get("incomplete_predictor",0)+1
                    continue
                z=viscous_guard(guard_slabs,J,q-eps,beta)
                if z["pass"]: successful.append(J)
                else: first_failure_counts[z["failed"]]=first_failure_counts.get(z["failed"],0)+1
            check(bool(successful) and min(successful)>K,"threshold control")
            out[name]["guard_scan"]={"first_passing_tested":min(successful),
                "passing_count":len(successful),"failed_counts":first_failure_counts,
                "lattice_vectors_at_first":lattice(min(successful))}
    ref["rejected"](lambda:decode(f,(packets["compensated"][0],packets["low-only"][1]),
                                   packets["compensated"][0][0]))
    print(json.dumps({"task":args.task,"profiles":out},sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
