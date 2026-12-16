#!/usr/bin/env python3
"""Certified signed work on successive exterior cutoffs of one periodic solution."""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
from runpy import run_path

experiment = run_path(str(Path(__file__).with_name("dyadic_sum.py")))
ref, fixed = experiment["ref"], experiment["fixed"]
check = experiment["check"]
bound = experiment["show"]
A = fixed["A"]
M = ref["M"]
THRESHOLD = Q(1,10**48)
a, b = (root**2 for root in experiment["ROOTS"])
h = b-a


def advance(size, duration):
    root = experiment["sqrt_upper"](duration)
    ratio = 4*size*root
    return ratio, experiment["majorant"](size, root, sharpen=True)


def budget(size, radius, cutoff, duration, beta):
    """One weighted bound on all times and all Fourier pairs in this slab."""
    # u^p/r^(2u) decreases on u>=K for p<=4.
    check(2*cutoff*(radius-1)>4*radius, "cutoff below decreasing multiplier")
    energy = experiment["exterior"](size,radius,cutoff)
    return {"energy":energy, "loss":2*beta**2*duration*cutoff**2*energy,
            "absolute_work":2*beta*duration*cutoff*size*energy}


def accumulated(initial, final, shells, losses):
    return final-initial+sum(shells)+sum(losses)


def shear_control():
    # One exact shear pair at radius 192 has zero advection. Choose the
    # switch at its enstrophy half-life and normalize initial enstrophy to 1.
    half=Q(1,2)
    full=accumulated(1,0,[half],[half,0])
    omitted=accumulated(1,0,[],[half,0])
    check(full==0 and omitted==-half, "moving cutoff sign or loss convention")
    return {"nonlinear_work":str(full),"without_switch_shell":str(omitted)}


def threshold_event(lo, hi, source, tau):
    check(0 <= lo <= hi, "invalid shell enclosure")
    bit = 1 if lo>THRESHOLD else 0 if hi<=THRESHOLD else None
    check(bit is not None, "shell reading unresolved")
    tag = (ref["PIN"],source,"nu=1","physical-scale=32","128<|k|<=256",
           "normalized E > 10^-48", str(tau/ref["N"]**2))
    value = bit*M
    return (tag,tuple(value%p for p in ref["LANES"])), (tag,value%(M+1))


def read(f, primary, sister):
    if sister is None:
        return None
    check(primary[0]==sister[0], "source/operation/scale/epoch binding mismatch")
    val=f.signed_star_readout(primary[1],sister[1])
    check(val in (0,M), "unadmitted shell bit")
    return val//M


def third(p, outgoing, beta):
    full_ratio, full=advance(outgoing,h)
    quarter_ratio, short=advance(outgoing,h/4)
    check(full is None and full_ratio>1 and short is not None, "third-slab controls")
    K=512
    limits=budget(short,p["radius"],K,h/4,beta)
    return {"incoming_norm_upper":bound(outgoing),"full_step_ratio_upper":bound(full_ratio),
            "full_step_enclosed":False,"quarter_step_ratio_upper":bound(quarter_ratio),
            "physical_end":str((b+h/4)/ref["N"]**2),
            "terminal_norm_upper":bound(short),"third_slab":{k:bound(v) for k,v in limits.items()}}


def report(scripts,task):
    c,f=ref["load_pinned"](scripts)
    profiles=experiment["profiles"](c,f)
    carry=experiment["carry"](profiles)
    summed=experiment["summed"](c,f,profiles)
    beta=sum(c.two_pi_bounds())
    results={}
    samples={}
    for name,p in profiles.items():
        r=p["radius"]
        incoming=Q(carry[name]["catalan"]["incoming_norm_upper"])
        ratio,outgoing=advance(incoming,h)
        check(outgoing is not None and ratio<1, "inherited spectrum cannot advance")
        check(16*h*(p["size"]/(1-4*p["size"]*experiment["ROOTS"][0]))**2>1,
              "geometric negative control did not fail")
        # Freeze the ACTUAL positive-time tail at the switch. A tree of at
        # most J leaves cannot reach past 256 on this source at the origin.
        max_leaf=64 if name=="compensated" else 16
        J=256//max_leaf
        origin_ratio=4*p["size"]*experiment["ROOTS"][0]
        same_radius_tail=p["size"]*origin_ratio**J/(4*(1-origin_ratio))
        weaker=Q(6,5)
        incoming_tail=(weaker/r)**256*same_radius_tail
        # Mark one changed leaf in every tree: m choices at degree m.
        tail_effect=incoming_tail/(1-ratio)**2
        first=budget(incoming,r,128,a,beta)
        second=budget(outgoing,r,256,h,beta)
        compensated=name=="compensated"
        lower=[Q(row["first_pair"][0]) if compensated else Q(0) for row in summed["rows"]]
        upper=[first["energy"], budget(outgoing,r,128,h,beta)["energy"]]
        if not compensated:
            upper=[min(v,Q(row["low_only_exterior_128_upper"])) for v,row in zip(upper,summed["rows"])]
        start=threshold_event(lower[0],upper[0],p["source"],a)
        end=threshold_event(lower[1],upper[1],p["source"],b)
        flag=read(f,*start)
        check(read(f,*end)==flag==int(compensated),"shell classification")
        check(read(f,start[0],None) is None,"missing evidence accepted")
        ref["rejected"](lambda:read(f,start[0],end[1]))
        samples[name]=start
        # Initially the full exterior >128 is empty on both certified sources.
        # Sum of signed works = terminal exterior + shell at switch + both losses.
        positive_bit=THRESHOLD if flag else Q(0)
        telescoping_hi=accumulated(0,second["energy"],[upper[0]],[first["loss"],second["loss"]])
        work_cap=first["absolute_work"]+second["absolute_work"]
        upper_work=min(telescoping_hi,work_cap)
        check(positive_bit<=lower[0]<=upper_work, "inconsistent signed budget")
        subtracted=upper[0]-positive_bit
        direct=experiment["exterior"](incoming,r,256)
        check(0 <= direct < subtracted, "annulus budget comparison changed")
        result={"initial_weighted_size_upper":bound(p["size"]),"incoming_norm_upper":bound(incoming),
                "incoming_nonlinear_error_upper":bound(incoming-p["size"]),
                "inherited_exterior_256":{"radius":str(r),"weighted_tail_upper":bound(same_radius_tail),
                                          "weaker_radius":str(weaker),"weaker_tail_upper":bound(incoming_tail),
                                          "restart_effect_of_removing_tail_upper":bound(tail_effect)},
                "incoming_exterior_256_upper":bound(direct),
                "outgoing_norm_upper":bound(outgoing),"restart_ratio_upper":bound(ratio),
                "first_slab":{k:bound(v) for k,v in first.items()},
                "second_slab":{k:bound(v) for k,v in second.items()},
                "actual_shell_at_switch":[bound(lower[0],False),bound(upper[0])],
                "complement_by_shell_subtraction_upper":bound(subtracted),
                "source":p["source"],"primary":start[0][1],"sister":start[1][1],
                "bit_only_cumulative_lower":str(positive_bit),
                "cumulative_work":[bound(lower[0],False),bound(upper_work)],
                "control_missing_sister":"undetermined", "control_same_value_wrong_time":"rejected"}
        if compensated:
            # The terminal first-pair upper also bounds it throughout [a,b]:
            # the leading upper and every chosen positive error envelope increase with time.
            E1=Q(summed["rows"][1]["first_pair"][1])
            ksq=fixed["dot"]((1,129,1),(1,129,1))
            selected_loss=2*beta**2*h*ksq*E1+second["loss"]
            low=Q(summed["net_gain_lower"])
            hi=Q(summed["rows"][1]["compensated_sum"][1])-Q(summed["rows"][0]["compensated_sum"][0])+selected_loss
            check(low>0 and hi>=low,"selected-family balance")
            result["selected_restart_work"]=[bound(low,False),bound(hi)]
            result["selected_restart_loss_upper"]=bound(selected_loss)
        if task=="third-slab":
            fresh=third(p,outgoing,beta)
            # The second switch at b transfers the annulus (256,512] into the low side.
            # Its upper enclosure already includes every populated pair at b.
            fresh["second_switch_shell"]=["0",bound(second["energy"])]
            result["third"]=fresh
        results[name]=result
    pos,neg=samples["compensated"],samples["low-only"]
    check(pos[0][1]==neg[0][1],"primary controls distinguish sources")
    ref["rejected"](lambda:read(f,pos[0],neg[1]))
    check(Q(results["compensated"]["cumulative_work"][0])>Q(results["low-only"]["cumulative_work"][1]),
          "whole-exterior signed work controls overlap")
    return {"task":task,"physical_switch":str(a/ref["N"]**2),"physical_end_of_restart":str(b/ref["N"]**2),
                      "threshold":str(THRESHOLD),"controls":{"cross_source":"rejected","separate_exact_shear":shear_control()},"profiles":results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",required=True,type=Path)
    parser.add_argument("--task",required=True,choices=("balance","third-slab"))
    args=parser.parse_args()
    print(json.dumps(report(args.pr22_scripts,args.task),sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
