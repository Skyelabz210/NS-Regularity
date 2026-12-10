#!/usr/bin/env python3
"""Audit independent unweighted endpoint bounds and their reuse at a restart."""
import argparse
from fractions import Fraction as Q
import json
from math import isqrt
from pathlib import Path
from runpy import run_path

coverage=run_path(str(Path(__file__).with_name("restart_coverage.py")))
work, sums = coverage["work"], coverage["sums"]
a,b,h=work["a"],work["b"],work["h"]
ref,fixture=sums["ref"],sums["fixture"]
check,show=work["check"],work["bound"]
n2=ref["N"]**2


def vector_norm_squared(v):
    return sum(z.abs_squared() for z in v)


def moment_bounds(field):
    mass=gradient=laplace=Q(0)
    for (_,k),v in field.items():
        square=sum(x*x for x in k)
        size=sums["sqrt_upper"](vector_norm_squared(v))
        mass+=size
        gradient+=sums["sqrt_upper"](square)*size
        laplace+=square*size
    return mass,gradient,laplace


def reference(c,f,name):
    field={k:c.scale_vector(v,sums["A"]) for k,v in f.velocity(1,sums["fixed"]["PHASE"]).items()}
    waves=(fixture["weights"](64) if name=="compensated"
           else {k:fixture["BASE_WEIGHT"] for k in fixture["FIXED"]})
    eta=Q(0)
    for k,w in waves.items():
        amplitude=coverage["lower_root"](w,2,128)
        eta+=Q(1,2**128) if amplitude**2!=w else 0
        for sign in (-1,1):
            c.add_term(field,0,(0,sign*k,0),(c.GaussianRational(),c.GaussianRational(),
                        c.GaussianRational(im=-sign*amplitude/2)))
    c.validate_poly(field)
    q,eps=c.two_pi_bounds()
    slope={}
    c.add_scaled(slope,c.positive_laplacian(field),-q*q)
    c.add_scaled(slope,c.nonlinear(field),-q)
    c.validate_poly(slope)
    V,G,D=moment_bounds(field)
    v,g,d=moment_bounds(slope)
    beta=q+eps
    residual=(eps*((2*q+eps)*D+V*G), beta**2*d+beta*(V*g+v*G), beta*v*g)
    return field,slope,eta,(V,v),residual


def centre_norm(c,field,slope,t):
    at=dict(field)
    c.add_scaled(at,slope,t)
    squares=[vector_norm_squared(v) for v in at.values()]
    lo=sum(coverage["lower_root"](s,2,160) for s in squares)
    return lo,lo+Q(len(squares),2**160)


def residual_path(c,f,name):
    field,slope,eta,(size,speed),(R0,R1,R2)=reference(c,f,name)
    initial=centre_norm(c,field,slope,0)
    rows={}
    left=Q(0)
    for right in (a,b,b+h,b+2*h):
        dt=right-left
        root=sums["sqrt_upper"](dt)
        residual=R0+right*R1+right**2*R2
        incoming=eta
        eta=Q(show(Q(5,4)*(incoming+dt*residual)))
        star=size+right*speed
        check(root*(2*star+eta)<=Q(1,5) and 2*root*(star+eta)<1,
              "residual ball does not close")
        lo,hi=centre_norm(c,field,slope,right)
        rows[right]={"time":str(right/n2),"residual_upper":show(residual),
                     "incoming_error":show(incoming),"outgoing_error":show(eta),
                     "unweighted":[show(max(0,lo-eta),False),show(hi+eta)]}
        left=right
    return {"initial_norm_centre":[show(initial[0],False),show(initial[1])],
            "initial_modes":len(field),"slope_modes":len(slope),"rows":rows}


def packet(row,source):
    lo,hi=map(Q,row["unweighted"])
    a,b=((4096*(v-710)).__ceil__() for v in (lo,hi))
    check(a==b and -ref["M"]<=a<=ref["M"],"uncertified Wiener code")
    tag=(ref["PIN"],source,"unit Wiener norm, scale 32, nu=1",
         "ceil(4096*(norm-710))",row["time"])
    return (tag,tuple(a%p for p in ref["LANES"])),(tag,a%(ref["M"]+1))


def read_bound(f,primary,sister,expected):
    if sister is None:
        return None
    check(primary[0]==sister[0]==expected,"source/operation/scale/epoch binding mismatch")
    return 710+Q(f.signed_star_readout(primary[1],sister[1]),4096)


def mixed_input(B,S,power,degree):
    radicand=B**(degree-power)*S**power
    upper=coverage["lower_root"](radicand,degree)+Q(1,2**192)
    check(upper**degree>=radicand, "inward interpolation")
    return Q(show(upper))


def comparison(S,r,s,B0,B1,beta):
    mid=coverage["lower_root"](r**7,8,48)
    check(mid**8<=r**7 and s**7<=mid**6,"intermediate radius is incompatible")
    bound=S
    steps=[]
    for B,rad,p,d in ((B0,mid,7,8),(B1,s,6,7)):
        blended=mixed_input(B,bound,p,d)
        new,row=coverage["segment"](blended,h,rad,beta)
        row.update(inherited_weighted=show(bound),unweighted=show(B),interpolated=show(blended),
                   radius=str(rad),physical_start=str((b+len(steps)*h)/n2))
        steps.append(row)
        bound=new
    return steps


def heat_radius(B,dt,eta):
    # Use beta>=6, heat split 1/2, e^(eta^2/2)<=2 for eta=1.
    # e^(1/4)<=4/3, e^(1/2)<=2 by e^y<=1/(1-y).
    check(eta==1, "unregistered smoothing parameter")
    root=sums["sqrt_upper"](dt)
    heat_input=Q(4,3)*B
    kernel=4*root  # derivative integral <=2*sqrt(dt)*e^(1/2)
    ratio=4*kernel*heat_input
    check(ratio<1, "heat-only radius renewal fails")
    z=coverage["lower_root"](1-ratio)
    V=2*heat_input/(1+z)
    rad=1+6*coverage["lower_root"](dt)  # exp(beta*sqrt(dt)) >= this rational
    check(2*512*(rad-1)<=4*rad,"old cutoff multiplier gate unexpectedly passes")
    # sup_y y/r^y = 1/(e log r) <= r/(2(r-1)), even for small r.
    exterior=(V*rad/(2*(rad-1)*sums["A"]))**2
    return {"radius_lower":show(rad,False),"weighted_upper":show(V),"ratio_upper":show(ratio),
            "exterior_512_upper":show(exterior),"cutoff_decrease_gate":"unresolved"}


def split_reset(c,f,name,B,S,r,s,eta,beta):
    # Reproduce the larger-radius incoming envelope at the midpoint from the
    # published full-stride reblocking. This is independent of the split below.
    prefix=coverage["exact_step"](S,3*h/4)[1]
    high=coverage["exact_step"](prefix,h/4)[1]
    field,slope,_,_,_=reference(c,f,name)
    centre=dict(field)
    c.add_scaled(centre,slope,b+h)
    shells={}
    for (_,k),v in centre.items():
        k2=sum(n*n for n in k)
        radius=isqrt(k2)
        if radius**2!=k2:
            radius+=1
        mass,count=shells.get(radius,(Q(0),0))
        shells[radius]=mass+s**radius*sums["sqrt_upper"](vector_norm_squared(v)),count+1
    low=Q(0);modes=0;candidates=[]
    for cutoff in range(1,129):
        added,count=shells.get(cutoff,(Q(0),0))
        low+=added;modes+=count
        low_error=s**cutoff*eta
        tail=(s/r)**cutoff*high
        candidates.append((low+low_error+tail,cutoff,low,low_error,tail,modes))
    best,K,low,err,tail,modes=min(candidates)
    best=Q(show(best))
    _,slab=coverage["segment"](best,h,s,beta)
    generic=mixed_input(B,high,3,4)
    check(s**4<=r**3 and best<generic,"split estimate did not sharpen interpolation")
    return {"cutoff":K,"resolved_modes":modes,"inherited_stronger_weight":str(r),
            "inherited_stronger_upper":show(high),"preserved_radius":str(s),
            "low_weighted_centre_upper":show(low),"weighted_low_error_upper":show(err),
            "unobserved_complement_upper":show(tail),"same_radius_reset_upper":show(best),
            "holder_comparison_ratio_squared":show(16*h*generic**2),"slab":slab}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",required=True,type=Path)
    parser.add_argument("--task",choices=("inherit","heat-radius","split-reset"),required=True)
    args=parser.parse_args()
    c,f=ref["load_pinned"](args.pr22_scripts)
    beta=sum(c.two_pi_bounds())
    prev=work["report"](args.pr22_scripts,"third-slab")
    profiles=sums["profiles"](c,f)
    coarse=sums["majorant"](Q(710),sums["ROOTS"][1],sharpen=True)
    carried=coverage["exact_step"](coarse,h)[1]
    results={};sources={}
    for name,p in profiles.items():
        path=residual_path(c,f,name)
        rows=path.pop("rows")
        S=Q(prev["profiles"][name]["outgoing_norm_upper"])
        fresh=coverage["radius_refresh"](S,p["radius"],beta)
        s=Q(fresh["radius"])
        check(Q(fresh["unweighted_all_modes_upper"])>=coarse,"old unweighted source")
        first=Q(rows[b]["unweighted"][1]); second=Q(rows[b+h]["unweighted"][1])
        check(first<coarse and second<carried,"independent oracle is too broad")
        start=packet(rows[b],p["source"])
        mid=packet(rows[b+h],p["source"])
        sources[name]=start
        bound0=read_bound(f,*start,start[0][0])
        bound1=read_bound(f,*mid,mid[0][0])
        check(first<=bound0<first+Q(1,4096) and second<=bound1<second+Q(1,4096),
              "quantized upper lost outward orientation")
        check(Q(rows[b+h]["unweighted"][0])>bound0,"stale bound still overlaps")
        ref["rejected"](lambda:read_bound(f,mid[0],start[1],mid[0][0]))
        check(read_bound(f,mid[0],None,mid[0][0]) is None,"missing norm evidence")
        residual_steps=comparison(S,p["radius"],s,bound0,bound1,beta)
        old_steps=comparison(S,p["radius"],s,coarse,carried,beta)
        check(16*h*S*S>1,"removal control must lose the first gate")
        check(Q(residual_steps[1]["inherited_weighted"])==Q(residual_steps[0]["norm_upper"]),
              "midpoint weighted uncertainty lost")
        check(Q(rows[b+h]["incoming_error"])==Q(rows[b]["outgoing_error"]),
              "midpoint unweighted uncertainty lost")
        rise=Q(rows[b+h]["unweighted"][0])-Q(rows[b]["unweighted"][1])
        check(rise>0,"actual unweighted growth at midpoint unresolved")
        for policy in (old_steps,residual_steps):
            check(sum(Q(v["duration"]) for v in policy)==2*h/n2,"elapsed comparison")
        output={"source":p["source"],"endpoint":str((b+2*h)/n2),
                "path":{**path,"slabs":list(rows.values())},
                "certified_midpoint_rise_lower":show(rise,False),
                "norm_packets":[{"time":event[0][0][-1],"primary":event[0][1],
                                 "sister":event[1][1],"upper":str(upper)}
                                for event,upper in ((start,bound0),(mid,bound1))],
                "stale_upper_shortfall_lower":show(Q(rows[b+h]["unweighted"][0])-bound0,False),
                "original_single_slab":fresh["slab"],"carried_scalar_steps":old_steps,
                "residual_steps":residual_steps,
                "signed_balance":{key:coverage["combine"](prev["profiles"][name],steps)
                                  for key,steps in (("carried",old_steps),("residual",residual_steps))},
                "unweighted_only_ratio_upper":show(4*coarse*sums["sqrt_upper"](2*h)),
                "missing_independent_input_ratio_squared":show(16*h*S**2)}
        if args.task=="heat-radius":
            renewed=heat_radius(bound1,h,1)
            check(1<Q(renewed["radius_lower"])<s,"unexpected heat radius scale")
            output["parabolic_renewal"]=renewed
        if args.task=="split-reset":
            output["split_reset"]=split_reset(c,f,name,bound1,S,p["radius"],s,Q(rows[b+h]["outgoing_error"]),beta)
        results[name]=output
    lhs,rhs=sources["compensated"],sources["low-only"]
    check(lhs[1][1]==rhs[1][1],"same-value source control lost")
    ref["rejected"](lambda:read_bound(f,lhs[0],rhs[1],lhs[0][0]))
    print(json.dumps({"task":args.task,"profiles":results},sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
