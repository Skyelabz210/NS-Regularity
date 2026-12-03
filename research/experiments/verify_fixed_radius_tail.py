#!/usr/bin/env python3
"""Independent polarization and rational log/exp check of the full Wiener oracle."""
import argparse
from fractions import Fraction as Q
from functools import lru_cache
from math import isqrt
from pathlib import Path
from runpy import run_path
import json

end=run_path(str(Path(__file__).with_name("unweighted_endpoint.py")))
grid=2**112


def down(x):
    return Q((x*grid).__floor__(),grid)


def up(x):
    return -down(-x)


@lru_cache(None)
def logarithm(s):
    u=(s-1)/(s+1)
    n=24
    lo=2*sum(u**(2*j+1)/(2*j+1) for j in range(n))
    return down(lo),up(lo+2*u**(2*n+1)/((2*n+1)*(1-u*u)))


@lru_cache(None)
def power(s,k2):
    x=logarithm(s)
    root=Q(isqrt(k2*grid*grid),grid)
    lo=down(root*x[0]/512);hi=up((root+1/Q(grid))*x[1]/512)
    if not 0<=lo<=hi<1: raise ValueError("exponential range")
    def partial(t):
        term=Q(1);total=term
        for i in range(1,21):
            term=term*t/i
            total+=term
        return total,term*t/21
    low=down(partial(lo)[0]);v,term=partial(hi);high=up(v+term/(1-hi))
    for _ in range(9):
        low=down(low**2);high=up(high**2)
    return low,high


def norm(poly,s,with_moment=False):
    lo=hi=Q(0)
    for (_,k),v in poly.items():
        k2=sum(n*n for n in k)
        w=power(s,min(k2,512**2) if with_moment else k2)
        if with_moment:
            factor=1+Q(min(sum(map(abs,k)),512),16)
            w=(w[0]*factor,w[1]*factor)
        sq=end["vector_norm_squared"](v)
        vlow=Q(isqrt((sq*grid**2).__floor__()),grid)
        lo+=w[0]*vlow;hi+=w[1]*(vlow+1/Q(grid))
    return lo,hi


def verify(c,f,name,s,K,*,with_moment=False):
    P,V,*_=end["reference"](c,f,name)
    # Recover the nonlinear time coefficients by polarization instead of
    # forming and differentiating a time-polynomial field.
    S=dict(P);c.add_scaled(S,V,1)
    N0=c.nonlinear(P);N1=c.nonlinear(V);cross=c.nonlinear(S)
    c.add_scaled(cross,N0,-1);c.add_scaled(cross,N1,-1)
    L0=c.positive_laplacian(P);L1=c.positive_laplacian(V)
    q,eps=c.two_pi_bounds()
    coef1={};c.add_scaled(coef1,L1,q*q);c.add_scaled(coef1,cross,q)
    def upper(poly):
        return norm(poly,s,with_moment)[1]
    R0=eps*((2*q+eps)*upper(L0)+upper(N0))
    R1=upper(coef1)+eps*((2*q+eps)*upper(L1)+upper(cross))
    R2=(q+eps)*upper(N1)
    # Independently use the upper rounding error even for exact small shears.
    eta=sum(s**k*(1+Q(k,16) if with_moment else 1)/Q(2**128)
            for k in end["fixture"]["FIXED"])
    def at(t):
        data=dict(P);c.add_scaled(data,V,t)
        return data
    start=Q(0);bounds={};ball=[]
    for t in (end["a"],end["b"],end["b"]+end["h"],end["b"]+2*end["h"]):
        dt=t-start
        eta=up(Q(4,3)*(eta+dt*(R0+t*R1+t*t*R2)))
        lo,hi=norm(at(t),s,with_moment);maxp=max(norm(at(start),s,with_moment)[1],hi)
        root=end["sums"]["sqrt_upper"](dt)
        if root*(2*maxp+eta)>Q(1,4) or 2*root*(maxp+eta)>=1:
            raise ValueError("polarized residual ball failed")
        bounds[t]=(lo-eta,hi+eta)
        ball.append(eta)
        start=t
    if with_moment:
        return ball
    b=end["b"];m=b+end["h"]
    report={"midpoint":list(map(str,bounds[m])),"minimum_rise":str(bounds[m][0]-bounds[b][1])}
    if bounds[m][0]<=bounds[b][1]:raise ValueError("rise unresolved")
    return report


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pr22-scripts",type=Path,required=True)
    args=parser.parse_args()
    c,f=end["ref"]["load_pinned"](args.pr22_scripts)
    print(json.dumps({name:verify(c,f,name,s,K) for name,s,K in
                      (("compensated",Q(121,100),100),("low-only",Q(31,20),45))},sort_keys=True))
