#!/usr/bin/env python3
"""Dyadic crossing tests on the fixed N=64 compensated PR22 solution."""
import argparse
from fractions import Fraction as Q
from math import comb, factorial, isqrt
from functools import cache
import json
from pathlib import Path
from runpy import run_path

fixed=run_path(str(Path(__file__).with_name("fixed_sideband.py")))
side=fixed["side"]
fixture=fixed["fixture"]
check=fixed["check"]
dot=fixed["dot"]
pair=fixed["projected_pair"]
add=fixed["add"]
N=fixed["N"]
P=fixed["P"]
F=fixed["FAR"]
B=Q(-1,2*N*N)
FVEL=(0,0,B)
FIRST=fixed["FIRST"]
CROSS=add(F,FIRST)
CONTROL=(1,2*N+5,1)
DEGREE=36


def restart_loss(m,c,cubic,spec):
    beta,eps=c.two_pi_bounds()
    lo,hi=beta-eps,beta+eps
    k=m["SECOND"];d=m["dot"](k,k);dcontrol=m["dot"](m["CONTROL"],m["CONTROL"])
    cap=max(d,m["dot"](m["FIRST"],m["FIRST"])+3,m["N"]**2+6)
    norm=m["norm_upper"](cubic)
    norm_lo=norm-Q(1,2**64)
    start,end=Q(3,2)*m["ORIGIN_ROOT"],2*m["ORIGIN_ROOT"]
    loss_lo,loss_hi,control_hi=Q(0),Q(0),Q(0)
    for j in range(16):
        a=(start+(end-start)*Q(j,16))**2
        root=start+(end-start)*Q(j+1,16)
        b=root**2
        r=m["higher"](spec,k,b,root,4,24)
        rc=m["higher"](spec,m["CONTROL"],b,root,4,24)
        low=max(0,lo**2*norm_lo*a**2*max(0,1-hi**2*cap*b)/2-r)
        high=hi**2*norm*b**2/2+r
        loss_lo+=(b-a)*2*lo**2*d**2*low**2/m["A"]**2
        loss_hi+=(b-a)*2*hi**2*d**2*high**2/m["A"]**2
        control_hi+=(b-a)*2*hi**2*dcontrol**2*rc**2/m["A"]**2
    return {"receiver_loss":[m["outward"](loss_lo,False),m["outward"](loss_hi)],
            "neighbor_loss_upper":m["outward"](control_hi)}


def cross_product(a,b):
    return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])


def routes(c,f):
    shape=f.velocity(1,fixed["PHASE"])
    a=tuple(fixed["A"]*z.im for z in shape[0,P])
    first,cubic,initial=fixed["setup"](c,f)
    check(pair(P,a,F,FVEL)==first,"first source")
    # Repeat the very same p-addition used by the populated second receiver.
    normal=(1,0,-1)
    spin=lambda k,v: dot(normal,cross_product(k,v))
    k,v=F,FVEL
    for j in range(1,2*N+1):
        following=add(P,k)
        determinant=dot(normal,cross_product(P,k))
        vnew=pair(P,a,k,v)
        predicted=Q(spin(P,a)*spin(k,v)*determinant*(dot(k,k)-dot(P,P)),
                    dot(normal,normal)*dot(k,k)*dot(P,P))
        check(spin(following,vnew)==predicted!=0,"p-ladder projected vorticity")
        if j==2:
            check(vnew==cubic,"published receiver mismatch")
        if dot(following,following)>(2*N)**2:
            slow={"additions":j,"before":k,"after":following,
                  "squared_radius":[dot(k,k),dot(following,following)]}
            break
        k,v=following,vnew

    # The alternate route repeats the original far shear. All coefficients below
    # are Taylor derivatives with i*(2*pi)^j removed, before division by j!.
    k,v=P,a
    dyadic=[]
    for j in range(1,17):
        following=add(F,k)
        vnew=pair(F,FVEL,k,v)
        y=following[1]
        scalar=B*v[1]*Q(y*y+2-2*N*y,y*y+2)
        check(vnew[1]==scalar!=0 and dot(vnew,following)==0,"far-ladder projection")
        # Without j positive far leaves, even the largest y attainable with j+1
        # leaves is (j-1)*N+32; if all leaves are far the x-coordinate is zero.
        check((j-1)*N+32 < following[1],"minimal-degree support")
        if j & (j-1)==0:
            check(dot(k,k)<=(j*N)**2<dot(following,following),"strict dyadic crossing")
            dyadic.append({"j":j,"unit_cutoff":j*N,"physical_cutoff":32*j*N,
                           "inside":k,"outside":following,"derivative_y":str(scalar)})
        k,v=following,vnew
    # Independent enumeration at the first doubling, including every low shear.
    for dest in (CROSS,CONTROL):
        support=set(initial)
        check(not any(fixed["difference"](dest,p) in support for p in support),"degree-two source")
        triples={tuple(sorted((p,r,fixed["difference"](fixed["difference"](dest,p),r))))
                 for p in support for r in support
                 if fixed["difference"](fixed["difference"](dest,p),r) in support}
        check(triples==({tuple(sorted((P,F,F)))} if dest==CROSS else set()), "cubic route")
    return slow,dyadic,pair(F,FVEL,FIRST,first),initial


def quartic_center(c,f,k,initial):
    """Exact no-heat quartic coefficient on its full contributing support."""
    full=set(initial)
    pairs={}
    for a in full:
        for b in full:
            pairs.setdefault(add(a,b),[]).append((a,b))
    quartets={tuple(sorted((*left,*right))) for total,lefts in pairs.items()
              for left in lefts for right in pairs.get(fixed["difference"](k,total),())}
    shape=f.velocity(1,fixed["PHASE"])
    base={p:tuple(fixed["A"]*z.im for z in v) for (_,p),v in shape.items()}
    check(all(t.count(F)==2 and all(p==F or p in base for p in t) for t in quartets),
          "quartic term requires an unresolved low shear")
    if not quartets:
        return (Q(0),)*3,0
    leaves={**base,F:FVEL}
    support={1:set(leaves)}
    for m in (2,3):
        support[m]={add(p,l) for p in support[m-1] for l in leaves}
    @cache
    def coefficient(m,target):
        if m==1:
            return leaves[target]
        out=[Q(0)]*3
        if not any(target):
            return tuple(out)
        for j in range(1,m//2+1):
            for p in support[j]:
                l=fixed["difference"](target,p)
                if l in support[m-j]:
                    vec=pair(p,coefficient(j,p),l,coefficient(m-j,l))
                    factor=Q(1,(2 if j==m-j else 1)*(m-1))
                    out=[x+factor*y for x,y in zip(out,vec)]
        return tuple(out)
    return coefficient(4,k),len(quartets)


def mode_error(coeff,k,t,root,first,quartic,hi,sharp):
    """Sum through degree six at the exact mode, then count the three input classes."""
    x=4*side["SIZE"]*root
    check(root**2==t and x<1,"uncontracted Duhamel series")
    bound=sum(coeff[k][m]*t**(m-1) for m in range(first,7))
    if first==4 and sharp:
        original=coeff[k][4]*t**3
        # Each active heat frontier partitions the four leaves.
        error=min(1,hi**2*(4*N)**2*t)*original
        centered=hi**3*t**3*fixed["norm_upper"](quartic)+error
        bound+=min(original,centered)-original
    generic=Q(0)
    for m in range(7,DEGREE+1):
        trees=comb(2*m-2,m-1)//m
        by_scale=[Q(0),Q(0),Q(0)]
        for high in range(m+1):
            for small in range(m-high+1):
                base=m-high-small
                if high*N+16*small+base<abs(k[1]):
                    continue
                weight=comb(m,high)*comb(m-high,small)*Q(1,N*N)**high*Q(3,16)**small*708**base
                by_scale[2 if high else 1 if small else 0]+=weight
        for size,weights in zip((3,16,N),by_scale):
            time_bound=trees*min(root,7*m*size*t)**(m-1)
            if sharp:
                # Normalized binary tree time-simplex volumes sum to one.
                time_bound=min(time_bound,(7*m*size*t)**(m-1))
            generic+=weights*time_bound
    tail=side["SIZE"]*x**DEGREE/(1-x)
    return bound+generic+tail


def explicit_crossing(c,vec,coeff,root,j,centers,sharp):
    beta,eps=c.two_pi_bounds()
    lo,hi=beta-eps,beta+eps
    k=(1,j*N+1,1); control=(1,j*N+5,1)
    t=root**2; d=dot(k,k); dc=dot(control,control)
    cap=max(2+(i*N+1)**2+(j-i)*N*N for i in range(j+1))
    norm_sq=dot(vec,vec); bits=2**200
    scaled=norm_sq*bits**2
    h=isqrt(scaled.numerator//scaled.denominator)
    norm_lo,norm_hi=Q(h,bits),Q(h+1,bits)
    lead_lo=lo**j*norm_lo*t**j*max(0,1-hi**2*cap*t)/factorial(j)
    lead_hi=hi**j*norm_hi*t**j/factorial(j)
    err=mode_error(coeff,k,t,root,j+2,centers.get(k),hi,sharp)
    ctrl=mode_error(coeff,control,t,root,j+2,centers.get(control),hi,sharp)
    scale=Q(fixed["A"]**2)
    bits_out=600 if j==2 else 1200
    def rounded(value, upper):
        check(isinstance(value,(Q,int)), "inexact bound before display")
        sign=1 if upper else -1
        return str(sign*side["upward"](sign*value,bits_out))
    def down(value):
        return rounded(value,False)
    def up(value):
        return rounded(value,True)
    emin=down(d*max(0,lead_lo-err)**2/scale)
    return {"unit_time":str(t),"physical_time":str(t/1024),"energy":[emin,up(d*(lead_hi+err)**2/scale)],
            "neighbor_upper":up(dc*ctrl**2/scale),"leading_amplitude_lower":down(lead_lo),
            "amplitude_error_upper":up(err),"restricted_degree_six_upper":up(coeff[k][6]*t**5),
            "absolute_infinite_tail_upper":up(side["SIZE"]*(4*side["SIZE"]*root)**DEGREE/(1-4*side["SIZE"]*root)),
            "separates":Q(emin)>Q(up(dc*ctrl**2/scale))}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts",type=Path,required=True)
    p.add_argument("--task",choices=("doubling","next-cutoff"),required=True)
    args=p.parse_args()
    c,f=fixture["ref"]["load_pinned"](args.pr22_scripts)
    slow,dyadic,z,initial=routes(c,f)
    _,cubic,_=fixed["setup"](c,f)
    j=2 if args.task=="doubling" else 4
    k=(1,j*N+1,1); control=(1,j*N+5,1)
    spec=fixed["coefficients"](initial,targets=(fixed["SECOND"],fixed["CONTROL"],k,control))
    for i in range(3,j+1):
        z=pair(F,FVEL,(1,(i-1)*N+1,1),z)
    centers={}
    counts={}
    if j==2:
        for target in (k,control):
            centers[target],counts[str(target)]=quartic_center(c,f,target,initial)
    result={"phase":str(fixed["PHASE"]),"N":N,"slow":slow,"far_ladder":dyadic,
            "far_additions":j,"projected_derivative":[str(v) for v in z],"quartic_multiset_counts":counts,"restart_viscosity":restart_loss(fixed,c,cubic,spec)}
    for name,sharp in (("coarse",False),("refined",True)):
        result[name]=[explicit_crossing(c,z,spec,factor*fixed["ORIGIN_ROOT"],j,centers,sharp)
                      for factor in (Q(3,2),Q(2))]
    if j==4:
        result["early_window_controls"]=[explicit_crossing(c,z,spec,fixed["ORIGIN_ROOT"]/divisor,j,centers,True)
                                         for divisor in (256,4096,16384,65536)]
    x=4*side["SIZE"]*2*fixed["ORIGIN_ROOT"]
    result["uniform_cutoff_tail"]={str(j*N):{
        "velocity_A_upper":str(side["SIZE"]*x**j/(1-x)),
        "gradient_L2_without_2pi_upper":str(side["SIZE"]*N*x**j*(j+1-j*x)/(1-x)**2)}
        for j in (1,2,4,8,16)}
    # In |arg(tau)|<pi/3 the bilinear norm is at most sqrt(2*|tau|).
    check(32*side["SIZE"]**2*Q(1,2**27)<1,"holomorphic local interval")
    print(json.dumps(result,sort_keys=True,separators=(",",":")))


if __name__=="__main__":
    main()
