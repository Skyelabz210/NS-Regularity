#!/usr/bin/env python3
"""Direct Fourier-coefficient check of the independent endpoint residual."""
import argparse
from fractions import Fraction as Q
import json
from pathlib import Path
from runpy import run_path

end=run_path(str(Path(__file__).with_name("unweighted_endpoint.py")))
check=end["check"]


def direct(c,f,name):
    field,slope,eta0,_,_=end["reference"](c,f,name)
    q,eps=c.two_pi_bounds()
    poly=dict(field)
    c.add_scaled(poly,slope,1,degree_offset=1)
    lap=c.positive_laplacian(poly)
    convection=c.nonlinear(poly)
    residual=dict(slope)
    c.add_scaled(residual,lap,q*q)
    c.add_scaled(residual,convection,q)
    def norms(poly):
        sums=[Q(0)]*3
        for (j,_),v in poly.items():
            size=end["vector_norm_squared"](v)
            sums[j]+=end["sums"]["sqrt_upper"](size)
        return sums
    nr,nl,nc=map(norms,(residual,lap,convection))
    coeff=[v+eps*((2*q+eps)*l+n) for v,l,n in zip(nr,nl,nc)]
    rows=end["residual_path"](c,f,name)["rows"]
    eta=eta0;start=Q(0); intervals={}
    for time,row in rows.items():
        dt=time-start
        R=sum(v*time**i for i,v in enumerate(coeff))
        check(R<=Q(row["residual_upper"]),"direct convolution exceeds moment majorant")
        eta=Q(11,10)*(eta+dt*R)
        # Norm of an affine vector function is convex, so the endpoint maximum
        # bounds the whole polynomial on this slab.
        centre=end["centre_norm"]
        P=max(centre(c,field,slope,t)[1] for t in (start,time))
        sm=end["sums"]["sqrt_upper"](dt)
        check(11*sm*(2*P+eta)<=1 and 2*sm*(P+eta)<1,"direct error ball failed")
        check(eta<=Q(row["outgoing_error"]),"direct error not enclosed")
        lo,hi=centre(c,field,slope,time)
        intervals[time]=(lo-eta,hi+eta)
        start=time
    b=end["b"]
    growth=intervals[b+end["h"]][0]-intervals[b][1]
    check(growth>Q(28,100000),"direct growth gate")
    return {"midpoint_rise_lower":end["show"](growth,False),
            "end_error_upper":end["show"](eta),"residual_mode_powers":len(residual)}


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--pr22-scripts",type=Path,required=True)
    args=p.parse_args()
    c,f=end["ref"]["load_pinned"](args.pr22_scripts)
    print(json.dumps({name:direct(c,f,name) for name in ("compensated","low-only")},sort_keys=True))
