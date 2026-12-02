#!/usr/bin/env python3
"""Two successive Fourier interactions on one fixed compensated periodic trajectory."""
import argparse
from collections import Counter
from fractions import Fraction as Q
from functools import cache
from itertools import product
import json
from math import comb, isqrt
from pathlib import Path
from runpy import run_path

side = run_path(str(Path(__file__).with_name("sideband_window.py")))
fixture, A = side["fixture"], side["A"]
N, PHASE = 64, Q(-1, 4)
P, FAR = (1,1,1), (0,N,0)
FIRST_CONTROL = (1,N+5,1)
LAST_DEGREE = 24
FIRST, SECOND, CONTROL = (1,N+1,1), (2,N+2,2), (2,N+6,2)
WEIGHT = 2*N**2
ORIGIN_ROOT = Q(1,1024*N)
check = side["check"]


def difference(k,l):
    return tuple(x-y for x,y in zip(k,l))


def add(k,l):
    return tuple(x+y for x,y in zip(k,l))


def dot(a,b):
    return sum(x*y for x,y in zip(a,b))


def projected_pair(k,a,l,b):
    target = add(k,l)
    source = [dot(a,l)*y + dot(b,k)*x for x,y in zip(a,b)]
    normal = Q(dot(source,target),dot(target,target))
    return tuple(x-normal*y for x,y in zip(source,target))


def setup(c,f):
    base = {key:c.scale_vector(v,A) for key,v in f.velocity(1,PHASE).items()}
    modes = {k for _,k in base} | {(0,s*k,0) for k in (*fixture["FIXED"],N) for s in (-1,1)}
    check(not {SECOND,CONTROL,FIRST} & modes, "receivers occupied initially")
    for k in (SECOND,CONTROL):
        pairs = {p for p in modes if difference(k,p) in modes}
        triples = {tuple(sorted((p,r,difference(difference(k,p),r)))) for p,r in product(modes,repeat=2)
                   if difference(difference(k,p),r) in modes}
        expected = {tuple(sorted((P,P,FAR)))} if k==SECOND else set()
        check(not pairs and triples==expected, "unexpected route through degree three")
    check({p for p in modes if difference(FIRST,p) in modes}=={P,FAR}, "first sideband source")
    a=tuple(z.im for z in base[0,P])
    check(all(z.re==0 for z in base[0,P]) and dot(a,P)==0, "base mode")
    b=(0,0,Q(-1,2*N*N))
    first=projected_pair(P,a,FAR,b)
    cubic=projected_pair(P,a,FIRST,first)
    check(dot(cubic,SECOND)==0 and any(cubic), "projected cubic vector")
    # Only this target's allowed leaves contribute. Quadratic self-advection at 2P vanishes.
    check(not any(projected_pair(P,a,P,a)), "base self-interaction")
    side["source_contract"](N)
    weights=fixture["weights"](N)
    initial={}
    for (_,k),v in base.items():
        size=sum(z.upper_abs() for z in v)*WEIGHT
        initial[k]=size.__ceil__()
    for k,w in weights.items():
        # One sine has two conjugate Fourier coefficients of length sqrt(w)/2.
        size=Q(WEIGHT**2,4)*w
        h=isqrt(size.numerator//size.denominator)
        for sign in (-1,1):
            initial[0,sign*k,0]=h if h*h==size else h+1
    check(set(initial)==modes, "majorant omitted input support")
    return first, cubic, initial


def coefficients(initial, targets=(FIRST,FIRST_CONTROL,SECOND,CONTROL)):
    """Bound t^(m-1) coefficients, scaled by WEIGHT^m. Keep exact wavevectors."""
    small={1:initial}
    for m in (2,3):
        conv=Counter()
        for j in range(1,m):
            for k,x in small[j].items():
                for l,y in small[m-j].items():
                    conv[add(k,l)]+=x*y
        small[m]={k:multiplier(k,total,m) for k,total in conv.items() if any(k)}

    @cache
    def coeff(m,k):
        if m<=3:
            return small[m].get(k,0)
        total=0
        for j in range(1,m//2+1):
            factor=1 if 2*j==m else 2
            total+=factor*sum(x*coeff(m-j,difference(k,p)) for p,x in small[j].items())
        return multiplier(k,total,m)
    return {k:{m:Q(coeff(m,k),WEIGHT**m) for m in range(3,7)}
            for k in targets}


def multiplier(k,total,m):
    v=dot(k,k)
    root=isqrt(v)
    cutoff=root if root*root==v else root+1
    return (7*cutoff*total + m-2)//(m-1)


def higher(restricted,k,time,root,first,last,forcing=False):
    """Absolute remainder in the amplitude or in the unintegrated nonlinear force."""
    size,far=side["SIZE"],Q(1,N*N)
    x=4*size*root
    check(x<1 and root**2==time and last>=7, "invalid majorant")
    shift=1 if forcing else 0
    bound=sum(restricted[k][m]*time**(m-1-shift)*(m-1 if forcing else 1)
              for m in range(first,7))
    # For the forcing the root vertex is fixed at k and has no time integral.
    d=dot(k,k)
    v=isqrt(d)
    multiplier=7*(v if v*v==d else v+1) if forcing else 1
    for m in range(7,last+1):
        cat=comb(2*m-2,m-1)//m
        low=(size*min(root,7*m*16*time))**(m-1-shift)
        high=(size*min(root,7*m*N*time))**(m-1-shift)
        bound+=multiplier*size**shift*cat*(size*low+m*far*high)
    tail=size/(1-x)+far*(last+1-last*x)/(1-x)**2
    return bound + multiplier*(4*size)**shift*x**(last-shift)*tail


def norm_upper(vec):
    # Rational upper endpoint for the Euclidean norm.
    scale=2**64
    v=dot(vec,vec)*scale**2
    return Q(isqrt(v.numerator//v.denominator)+1,scale)


def energy_bounds(c,cubic,restricted,root,last):
    t=root**2
    beta,eps=c.two_pi_bounds()
    lo,hi=beta-eps,beta+eps
    d=dot(SECOND,SECOND)
    heat_cap=max(d,dot(FIRST,FIRST)+dot(P,P),N*N+2*dot(P,P))
    norm_sq=dot(cubic,cubic)
    bits=2**64
    v=norm_sq*bits**2
    h=isqrt(v.numerator//v.denominator)
    norm_lo,norm_hi=Q(h,bits),Q(h+1,bits)
    amp_lo=lo**2*norm_lo*t**2*max(0,1-hi**2*heat_cap*t)/2
    amp_hi=hi**2*norm_hi*t**2/2
    err=higher(restricted,SECOND,t,root,4,last)
    negative=higher(restricted,CONTROL,t,root,4,last)
    return (d*max(0,amp_lo-err)**2/A**2,d*(amp_hi+err)**2/A**2,
            dot(CONTROL,CONTROL)*negative**2/A**2,amp_lo,err)


def outward(x, upper=True):
    return str(side["upward"](x,240) if upper else -side["upward"](-x,240))


def trial(c,cubic,restricted,start,end,last):
    begin=energy_bounds(c,cubic,restricted,start,last)
    final=energy_bounds(c,cubic,restricted,end,last)
    t0,t1=start**2,end**2
    old=side["interval"](c,N,1/(start*N))
    check(old["status"]=="separated","first intermediate not certified at restart")
    gain_lo=Q(outward(final[0]-begin[1],False))
    return {"summed_degree":last,"unit_window":[str(t0),str(t1)],"physical_window":[str(t0/1024),str(t1/1024)],
            "first_pair_start_lower":old["endpoint_pair_enstrophy_lower"],
            "second_pair_start":[outward(begin[0],False),outward(begin[1])],
            "second_pair_end":[outward(final[0],False),outward(final[1])],
            "integrated_net_gain_lower":str(gain_lo),"control_entire_window_upper":outward(final[2]),
            "leading_end_amplitude_lower":outward(final[3],False),"end_amplitude_remainder_upper":outward(final[4]),
            "status":"separated" if Q(outward(begin[0],False))>0 and gain_lo>Q(outward(final[2])) else "overlap"}


def first_budget(c,first,restricted):
    """Integrate the actual projected nonlinear forcing directly for both first modes."""
    beta,eps=c.two_pi_bounds()
    lo,hi=beta-eps,beta+eps
    d,dc=dot(FIRST,FIRST),dot(FIRST_CONTROL,FIRST_CONTROL)
    first_norm=norm_upper(first)
    first_sq=dot(first,first)
    work_lo,work_hi,control_work,control_loss = (Q(0),)*4
    for j in range(1,17):
        left=ORIGIN_ROOT*Q(j-1,16)
        right=ORIGIN_ROOT*Q(j,16)
        a,b=left**2,right**2
        err= higher(restricted,FIRST,b,right,3,LAST_DEGREE)
        force_err=higher(restricted,FIRST,b,right,3,LAST_DEGREE,forcing=True)
        leading_force=hi*first_norm
        dot_err=err*leading_force+(b*leading_force+err)*force_err
        lead_lo=lo**2*first_sq*a*max(0,1-hi**2*d*b)*max(0,1-hi**2*(N*N+3)*b)
        lead_hi=hi**2*first_sq*b
        work_lo+=(b-a)*2*d*(lead_lo-dot_err)/A**2
        work_hi+=(b-a)*2*d*(lead_hi+dot_err)/A**2
        ectrl=higher(restricted,FIRST_CONTROL,b,right,3,LAST_DEGREE)
        fctrl=higher(restricted,FIRST_CONTROL,b,right,3,LAST_DEGREE,forcing=True)
        control_work+=(b-a)*2*dc*ectrl*fctrl/A**2
        control_loss+=(b-a)*2*hi**2*dc**2*ectrl**2/A**2
    budget=side["integrated_budget"](c,N,1024)
    endpoint=side["interval"](c,N,1024)
    low,high=Q(budget["integrated_loss_lower"]),Q(budget["integrated_loss_upper"])
    emin,emax=Q(endpoint["endpoint_pair_enstrophy_lower"]),Q(endpoint["whole_window_pair_enstrophy_upper"])
    wlo,whi=Q(budget["integrated_work_lower"]),Q(budget["integrated_work_upper"])
    check((wlo,whi)==(emin+low,emax+high),"pinned budget endpoint rounding")
    ectrl=Q(endpoint["whole_window_control_enstrophy_upper"])
    # Empty start gives a nonnegative integrated work for the neighbor by balance.
    ctrl_hi=min(ectrl+control_loss,control_work)
    reconciled=[max(emin,work_lo-high),min(emax,work_hi-low)]
    check(reconciled[0]<=reconciled[1] and max(wlo,work_lo)<=min(whi,work_hi),
          "direct forcing and modal budget disagree")
    return {"panels":16,"unit_start":"0","unit_end":str(ORIGIN_ROOT**2),
            "physical_end":str(ORIGIN_ROOT**2/1024),
            "direct_signed_work":[outward(work_lo,False),outward(work_hi)],
            "viscous_loss":[str(low),str(high)],"balance_work":[str(wlo),str(whi)],
            "endpoint_from_both":[outward(reconciled[0],False),outward(reconciled[1])],
            "neighbor_abs_direct_work_upper":outward(control_work),
            "neighbor_signed_work":[str(0),outward(ctrl_hi)],"neighbor_loss":[str(0),outward(control_loss)]}


def channel_budget(c,cubic,restricted,start,end):
    """Signed p+q work and absolute contribution of every other root interaction."""
    beta,eps=c.two_pi_bounds()
    lo,hi=beta-eps,beta+eps
    d=dot(SECOND,SECOND)
    cap_u=max(d,dot(FIRST,FIRST)+3,N*N+6)
    cap_f=max(dot(FIRST,FIRST),N*N+3)+3
    zsq=dot(cubic,cubic)
    zmax=norm_upper(cubic)
    named_lo,named_hi,other_abs=Q(0),Q(0),Q(0)
    for j in range(1,17):
        left=start+(end-start)*Q(j-1,16)
        right=start+(end-start)*Q(j,16)
        a,b=left**2,right**2
        du=higher(restricted,SECOND,b,right,4,LAST_DEGREE)
        df=higher(restricted,SECOND,b,right,4,LAST_DEGREE,forcing=True)
        ul=hi**2*zmax*b*b/2
        fl=hi**2*zmax*b
        lead_lo=lo**4*zsq*a**3*max(0,1-hi**2*cap_u*b)*max(0,1-hi**2*cap_f*b)/2
        lead_hi=hi**4*zsq*b**3/2
        err=du*fl+(ul+du)*df
        factor=(b-a)*2*d/A**2
        named_lo+=factor*(lead_lo-err)
        named_hi+=factor*(lead_hi+err)
        # Removing the named root pair leaves a subset of the absolute tree sum.
        other_abs+=factor*(ul+du)*df
    return {"named_signed_work":[outward(named_lo,False),outward(named_hi)],
            "other_channels_absolute_work_upper":outward(other_abs),
            "test":"named_dominates" if Q(outward(named_lo,False))>Q(outward(other_abs)) else "overlap"}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts",type=Path,required=True)
    p.add_argument("--task",choices=("relay","populated"),required=True)
    args=p.parse_args()
    c,f=fixture["ref"]["load_pinned"](args.pr22_scripts)
    first_vec,cubic,initial=setup(c,f)
    restricted=coefficients(initial)
    boundary = Q(3,2)*ORIGIN_ROOT
    first,last = (ORIGIN_ROOT,boundary) if args.task=="relay" else (boundary,2*ORIGIN_ROOT)
    rows=[trial(c,cubic,restricted,first,last,degree) for degree in (12,LAST_DEGREE)]
    budget=first_budget(c,first_vec,restricted) if args.task=="relay" else None
    channel=channel_budget(c,cubic,restricted,first,last)
    print(json.dumps({"task":args.task,"N":N,"phase":str(PHASE),"base_mode":P,"intermediate":FIRST,
                      "receiver":SECOND,"control":CONTROL,"cubic_vector":[str(x) for x in cubic],
                      "bound_coefficients":{str(k):{str(m):str(x) for m,x in vals.items()} for k,vals in restricted.items()},
                      "budget":budget,"channel":channel,"rows":rows},sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
