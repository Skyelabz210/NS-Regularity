#!/usr/bin/env python3
"""Compare elapsed-time coverage for full-spectrum positive tree estimates."""
import argparse
import json
from fractions import Fraction as Q
from math import isqrt
from pathlib import Path
from runpy import run_path

work = run_path(str(Path(__file__).with_name("restart_work.py")))
sums = work["experiment"]
check, outward = work["check"], work["bound"]
a, b, h = work["a"], work["b"], work["h"]
n2 = work["ref"]["N"]**2
M = work["M"]


def lower_root(value, degree=2, bits=192):
    """Floor 2^bits times a nonnegative real root, returned as a rational."""
    check(value>=0 and degree>=1,"root domain")
    scale = 2**bits
    integer = (value * scale**degree).__floor__()
    if degree==2:
        root=isqrt(integer)
    else:
        lo,hi=0,1 << ((integer.bit_length()+degree-1)//degree)
        while lo<hi:
            mid=(lo+hi+1)//2
            if mid**degree<=integer:
                lo=mid
            else:
                hi=mid-1
        root=lo
    return Q(root,scale)


def exact_step(incoming, elapsed):
    ratio=4*incoming*sums["sqrt_upper"](elapsed)
    check(0<ratio<1,"exact Catalan contraction fails")
    lower=lower_root(1-ratio)
    size=2*incoming/(1+lower)
    return ratio,Q(outward(size))


def caps(incoming):
    lo=lower_root(Q(5)); hi=lo+Q(1,2**192)
    squared=incoming**2
    short=1/(16*squared)
    lower=(5*lo-11)/(2*squared)
    upper=(5*hi-11)/(2*squared)
    check(short<h<lower<upper<2*h,"unexpected elapsed-time comparison")
    # With x=3/4, the coarse carry multiplies the old norm by 7/4.
    zeno=Q(9,256)/(squared*(1-Q(4,7)**2))
    check(zeno<short,"infinite schedule exceeded ceiling")
    return {"coarse_physical_cap":outward(short/n2),
            "exact_physical_supremum":[outward(lower/n2,False),outward(upper/n2)],
            "all_steps_pass_but_total_physical_time":outward(zeno/n2)}


def signed_jump(old,new,mass):
    return ((new>old)-(new<old))*mass


def check_potential_identities():
    # Polynomial identities up to degree four. Five distinct rational evaluations
    # certify coefficients; signs and maximization on [0,1] are in the derivation.
    for n in range(5):
        z=Q(n,4)
        check(8-7*z-z*(4-3*z)**2==(1-z)*((3*z-Q(5,2))**2+Q(7,4)),
              "coarse potential factorization")
        numerator=1+z-z*z-z**3
        derivative=1-2*z-3*z*z
        check(derivative*(3+z)-numerator==-2*(1+z)*(z*z+4*z-1),
              "exact potential critical point")
    z=Q(1,4)
    ratio=(1-z)*(1+z)**2/(4*(3+z))
    check(ratio==Q(75,832),"rational repeating-clock control")


def shear_controls():
    # Both shear pairs solve the heat equation exactly. The shared time unit is
    # the enstrophy half-life of radius 192, so the second pair decays 16-fold.
    def exterior(k,t):
        return sum(Q(1,2**(power*t)) for mode,power in ((192,1),(384,4)) if mode>k)
    cuts=(128,256,512,128)
    losses=[]; switches=[]; prefixes=[]
    for i,k in enumerate(cuts):
        losses.append(exterior(k,i)-exterior(k,i+1))
        if i:
            old=cuts[i-1]
            annulus=exterior(min(k,old),i)-exterior(max(k,old),i)
            switches.append(signed_jump(old,k,annulus))
        net=work["accumulated"](exterior(cuts[0],0),exterior(k,i+1),switches,losses)
        check(net==0,"wrong signed heat balance")
        prefixes.append(str(net))
    check(switches==[Q(1,2),Q(1,256),-Q(513,4096)],"bad annular correction")
    return {"cutoffs":cuts,"switches":list(map(str,switches)),"losses":list(map(str,losses)),
            "prefix_work":prefixes,"work_if_shells_omitted":str(-sum(switches))}


def segment(incoming,dt,rad,beta):
    ratio,size=exact_step(incoming,dt)
    limits=work["budget"](size,rad,512,dt,beta)
    return size,{"duration":str(dt/n2),"ratio_upper":outward(ratio),"norm_upper":outward(size),
                 **{key:outward(val) for key,val in limits.items()}}


def combine(row,exterior_segments):
    lo1,hi1=map(Q,row["actual_shell_at_switch"])
    lo2,hi2=map(Q,row["third"]["second_switch_shell"])
    slabs=[row["first_slab"],row["second_slab"],*exterior_segments]
    loss=sum(Q(v["loss"]) for v in slabs)
    absolute=sum(Q(v["absolute_work"]) for v in slabs)
    terminal=Q(slabs[-1]["energy"])
    # Increasing cutoffs; initial full exterior is empty and all losses nonnegative.
    low=work["accumulated"](0,0,[lo1,lo2],[])
    upper=min(work["accumulated"](0,terminal,[hi1,hi2],[loss]),absolute)
    check(low<=upper,"signed enclosures inconsistent")
    return {"work":[outward(low,False),outward(upper)],"total_loss_upper":outward(loss),
            "terminal_exterior_upper":outward(terminal),"annuli":[row["actual_shell_at_switch"],[str(lo2),str(hi2)]]}


def second_shell(f,row):
    # Actual reference event at b, distinct from the threshold at the first switch.
    lo,hi=map(Q,row["third"]["second_switch_shell"])
    threshold=Q(1,10**50)
    check(0==lo<hi<threshold,"second annulus bit unresolved")
    tag=(work["ref"]["PIN"],row["source"],"nu=1","physical-scale=32",
         "256<|k|<=512","normalized E > 10^-50",str(b/n2))
    integer=M*int(lo>threshold)
    event=((tag,tuple(integer%p for p in work["ref"]["LANES"])),(tag,integer%(M+1)))
    first=work["threshold_event"](*map(Q,row["actual_shell_at_switch"]),row["source"],a)
    check(first[0][1]==tuple(row["primary"]) and first[1][1]==row["sister"],"prior event changed")
    work["ref"]["rejected"](lambda:work["read"](f,event[0],first[1]))
    check(work["read"](f,*event)==0 and work["read"](f,event[0],None) is None,"second bit semantics")
    return event


def radius_refresh(S,r,beta):
    # Fresh endpoint evidence at weight 1 comes from the original finite input
    # propagated through b; no support bound is assumed at b.
    check(sums["flow"]["side"]["SIZE"]==710,"initial Wiener budget changed")
    unweighted=sums["majorant"](Q(710),sums["ROOTS"][1],sharpen=True)
    # Holder: at any s^4 <= r^3, S_s <= S_1^(1/4) S_r^(3/4).
    cents=lower_root(r**3*100**4,4,0)
    radius=cents/100
    check(1<radius<r and radius**4<=r**3<(radius+Q(1,100))**4,"refresh radius")
    new=lower_root(unweighted*S**3,4)+Q(1,2**192)
    check(new**4>=unweighted*S**3,"inward norm rounding")
    _,slab=segment(new,2*h,radius,beta)
    return {"radius":str(radius),"unweighted_all_modes_upper":outward(unweighted),
            "inherited_new_weight_upper":outward(new),"physical_end":str((b+2*h)/n2),"slab":slab}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",required=True,type=Path)
    parser.add_argument("--task",choices=("reblock","refresh"),required=True)
    args=parser.parse_args()
    check_potential_identities()
    c,f=work["ref"]["load_pinned"](args.pr22_scripts)
    beta=sum(c.two_pi_bounds())
    prior=work["report"](args.pr22_scripts,"third-slab")
    profiles=sums["profiles"](c,f)
    samples={}; result={}
    for name,row in prior["profiles"].items():
        incoming=Q(row["third"]["incoming_norm_upper"]); rad=profiles[name]["radius"]
        check(incoming==Q(row["outgoing_norm_upper"]),"omitted inherited uncertainty")
        samples[name]=second_shell(f,row)
        cap=caps(incoming)
        s1,first=segment(incoming,3*h/4,rad,beta)
        _,second=segment(s1,h/4,rad,beta)
        check(Q(first["duration"])+Q(second["duration"])==h/n2,"time coverage")
        result[name]={"source":row["source"],"original_radius":str(rad),"incoming_norm_upper":str(incoming),
                      "first_sister":row["sister"],"second_sister":samples[name][1][1],
                      "quarter_stride_end":row["third"]["physical_end"],
                      "previous_quarter_balance":combine(row,[row["third"]["third_slab"]]),
                      "limits":cap,"full_stride_end":str((b+h)/n2),"full_stride_segments":[first,second],
                      "full_stride_balance":combine(row,[first,second])}
        if args.task=="refresh":
            fresh=radius_refresh(incoming,rad,beta)
            fresh["signed_balance"]=combine(row,[fresh["slab"]])
            result[name]["refresh"]=fresh
    one,two=samples.values()
    check(one[1][1]==two[1][1],"same-value splice control")
    work["ref"]["rejected"](lambda:work["read"](f,one[0],two[1]))
    print(json.dumps({"task":args.task,"physical_full_stride":str(h/n2),"shear_control":shear_controls(),
                      "profiles":result},sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
