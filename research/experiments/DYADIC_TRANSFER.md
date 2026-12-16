# Populated restart and strict dyadic cutoffs

All results use the [same compensated smooth datum](FIXED_SIDEBAND.md) with $N=64$, $b=-1/4$, physical scale 32 and viscosity one. Times below are physical unless labeled $\tau=1024t$. For a conjugate pair the normalized enstrophy is $E_k=|k|^2|\widehat U(k)|^2/400^2$. Energies and integrated work/loss use the common physical factor $32^4(2\pi)^2 400^2$.

## The already populated receiver

For $p=(1,1,1)$, $f=(0,64,0)$, $q=p+f$ and $r=p+q$, the restart is $[9\,2^{-44},2^{-40}]$. Both ends are propagated from the origin. The incoming interval for $r$ agrees exactly with the preceding receipt's terminal interval. [Preceding window](../control/receipts/021b4e05a10197a4db153c59f469300c2fe83edb2fc9d4a2447302fa72456858.json) · [Restart receipt](../control/receipts/a5aabdd06c9cd4746bc4d69c00896e483496a2c5b7738c8217a8d6d2ccc905a2.json)

| Normalized quantity | Outward bound |
|---|---:|
| Initial $E_r$ | $[1.2224,1.2769]\,10^{-30}$ |
| Terminal $E_r$ | $[1.0328,1.4836]\,10^{-29}$ |
| Net gain | $\ge9.0511\,10^{-30}$ |
| Signed nonlinear work from $p+q$ and its reverse | $[9.7687,12.7066]\,10^{-30}$ |
| All other channels, absolute work | $\le2.5164\,10^{-31}$ |
| Viscous loss | $[6.2191,9.0374]\,10^{-34}$ |
| Neighbor $(2,70,2)$, whole-window energy and integrated loss | $\le1.0446\,10^{-31}$ and $\le3.4950\,10^{-36}$ |

The loss is integrated on sixteen panels. On each panel $[a,b]$ in unit time the lower amplitude uses the cubic time factor $a^2/2$, the lower heat factor at $b$, and the full error at $b$. The upper uses the corresponding upper amplitude at $b$. Integrate $2(2\pi)^2 |r|^2 E_r$ between those bounds. The identical rule with the neighbor's own Laplace weight gives its upper loss. Named work minus the largest allowed competing work and loss stays positive and is consistent with the endpoint gain. The degree-12 enclosures overlap, while degree 24 resolves this comparison on the same endpoints.

## Two different ladders from the same modes

The preceding receiver $r=(2,66,2)$ lies inside the next strict unit cutoff 128. Continuing the identical translation $k_i=f+i p$ gives $|k_i|^2=4096+128i+3i^2$. The first crossing occurs at $i=47$: the adjacent squared radii are 16332 and 16739, bracketing $128^2=16384$. Each **individual projected interaction** survives. In the plane of $p,f$, set $h=(1,0,-1)$ and $\omega_k(v)=h\cdot(k\times v)$. For solenoidal $u,v$ the ordered-plus-reversed Leray interaction $B$ obeys
$$
\omega_{k+l}(B(k,u;l,v))
=\frac{\omega_k(u)\omega_l(v)\,[h\cdot(k\times l)]\,(|l|^2-|k|^2)}
 {|h|^2 |k|^2 |l|^2}.
$$
Only in-plane velocity components enter this identity. Along the $p$ ladder the determinant is fixed and nonzero, the two input radii differ, and both initial planar vorticities are nonzero. This proves a permitted chain; other trees can also contribute to its high-degree outputs.

A different continuation reuses the **original far shear** instead of $p$. Let $s_j=p+jf=(1,64j+1,1)$ and $v_0=(-50,50,0)$. The initial Fourier coefficient at $f$ is $iB e_z$, $B=-1/8192$. Let $v_j$ be the projected interaction of $(f,Be_z)$ with $(s_{j-1},v_{j-1})$. Its transverse coordinate obeys
$$
(v_j)_y=B(v_{j-1})_y\,\frac{c_j^2+2-128c_j}{c_j^2+2},
\qquad c_j=64j+1 .
$$
The numerator is negative at $j=1$ and positive from $j=2$ onwards. Thus all these vectors are nonzero. The checker compares this scalar recurrence to the full vector projection through $j=16$, including strict cutoffs 64, 128, 256, 512 and 1024. For any $j\ge1$, both $f$ and $s_{j-1}$ are inside or on radius $64j$, while $s_j$ is strictly outside it.

For this ladder there is also a **full-solution** statement. At most $j+1$ initial leaves, with at most $j-1$ positive far leaves, can reach a $y$ coordinate of at most $(j-1)64+32$. The non-far positive modes have $y\le16$; negative far leaves can only reduce that sum. Reaching $s_j$ with $j+1$ leaves therefore requires $j$ copies of $f$ and the single specific mode $p$. Pure far-shear self-advection vanishes. This leaves only the successive chain just described, including both orders at each root. At time zero, derivatives of orders below $j$ vanish and
$$
\partial_\tau^j\widehat U(s_j,0)=i(2\pi)^j v_j\ne0.
$$
Indeed, $j$ differentiations use at most $j+1$ leaves; using any viscous term would leave fewer. Integrating the unique successive source supplies the Taylor factor $1/j!$. The neighbor $(1,64j+5,1)$ has no such source through this order. This is a noncancelling leading derivative in the true equation. It proves occupation for a sufficiently small positive time at each prescribed cutoff. It supplies no uniform lower amplitude at arbitrary times.

### Simultaneous local occupation and a tail upper bound

There is a common-time qualitative consequence. For complex time $z$ in $|\arg z|<\pi/3$, integrate the mild equation on the straight ray from zero to $z$. The heat derivative at lag $(1-s)z$ has norm at most $1/(2\sqrt{(1-s)\Re z})$. The bilinear norm is therefore at most $|z|/\sqrt{\Re z}\le\sqrt{2|z|}$. Each finite-leaf tree is holomorphic, since its Fourier support is finite and its time integrals have entire heat kernels. With $S=710$ the series converges normally wherever $4S\sqrt{2|z|}<1$, in particular for $0<|z|<2^{-27}$ in this sector. On the real axis it is the certified smooth mild solution. Each $y$-component just exhibited is holomorphic and not identically zero. Its real positive zeros are discrete. Apart from a countable union of such zero sets, every one of these dyadic receivers is populated at the same time in this local interval. This gives no magnitude estimate at a specified time in the exceptional-set argument. For broader background on positive-time analyticity, see [Dong and Zhang](https://doi.org/10.1016/j.jfa.2020.108563).

Occupation is compatible with a rapidly decreasing tail. On the verified real interval from the origin through the restart endpoint, $x=4S\sqrt{4\,2^{-32}}=355/4096$. A degree-$m$ tree is supported inside radius $64m$. For an integer $J\ge1$,
$$
\|H_{>64J}U\|_{\mathcal A}\le S x^J/(1-x),\qquad
\|\nabla H_{>64J}U\|_2/(2\pi)\le 64S x^J [(J+1)-Jx]/(1-x)^2.
$$
Both follow by summing the convergent absolute tree majorant starting at degree $J+1$. They apply to this one local solution.

## A quantitative first doubling on the restart interval

Take $j=2$. Both inputs $f$ and $q$ lie strictly below 128. The receiver $(1,129,1)$ lies above 128 (physical cutoff 4096) and has no quadratic source. Its cubic $y$ derivative divided by $i(2\pi)^2$ is exactly $-13404575/2360552982577152$. The matched neighbor is $(1,133,1)$. All three small compensated shear amplitudes and the full remainder are accounted for.

| Time | Energy of $(1,129,1)$ | Upper energy of $(1,133,1)$ |
|---|---:|---:|
| $9\,2^{-44}$ | $[8.4351,8.7440]\,10^{-48}$ | $2.142\,10^{-54}$ |
| $2^{-40}$ | $[8.0456,9.1251]\,10^{-47}$ | $2.148\,10^{-51}$ |

The strictly outside pair gains at least $7.1712\,10^{-47}$ over the populated restart. This certifies a net modal gain beyond the cutoff. An integrated flux for the entire exterior shell or a finite-time attribution of all of that gain to one triad would require separate estimates.

For this cubic, the leading heat integral has a single vector direction. More generally the $j$ nested time integrals lie between $\tau^j(1-\beta_+^2 h_j\tau)_+/j!$ and $\tau^j/j!$, with $\beta_+\ge2\pi$ and $h_j=\max_{0\le i\le j}(|s_i|^2+(j-i)64^2)$. The vector factor is $(2\pi)^j v_j$. The first quantitative control sums unsigned mode-specific terms through degree six and bounds the rest. It contains zero at both endpoints. The refined estimate uses two additional facts.

1. The complete support at $(1,129,1)$ has a single unordered multiset at degree four: two far leaves and two rational base leaves. The neighboring control has none. Sum the full signed inviscid quartic coefficient before taking its norm. The heat product along a tree differs from one by at most $\min(1,\beta_+^2(4N)^2\tau)$: any active frontier partitions the four leaves and its sum of squared radii is at most $(4N)^2$. Multiplying by the unsigned quartic bound pays the change, including effects that could spoil cancellation.
2. For degrees 7 through 36, count the base, small shear and far leaves separately. Their Wiener norm bounds are 708, $3/16$ and $1/N^2$. A leaf of each type contributes at most 1, 16 or 64 to the absolute $y$ coordinate. Sum the admissible multinomial bounds. For leaves supported below $K$, use the smaller of the heat tree bound and $(7mK\tau)^{m-1}$ per ordered color assignment. The latter sums the time-simplex weights of all trees: after removing the common multipliers, the coefficients solve $d_m=(m-1)^{-1}\sum_{a=1}^{m-1}d_a d_{m-a}=1$. Above degree 36 the entire remaining series costs at most $Sx^{36}/(1-x)$ at the endpoint in question.

At the terminal endpoint the initial unsigned remainder exceeded the leading lower amplitude. Refinement brings the error below $8.948\,10^{-25}$ against a leading lower amplitude above $2.8706\,10^{-23}$. The two policies use identical physical solutions, sources and endpoints. All bounds use exact rational arithmetic with outward rounding. The next independent test uses `--task next-cutoff` for $(1,257,1)$ at strict unit radius 256 on this same solution. It reports the sixth-degree and infinite-tail costs separately and compares the restart with stated earlier windows.

```sh
python3 -IB research/experiments/fixed_sideband.py --pr22-scripts baseline/scripts --task populated
python3 -IB research/experiments/dyadic_transfer.py --pr22-scripts baseline/scripts --task doubling
```

Mount PR22 revision `8e70480ad30004b945cd57077e871f890de58fcd` as `baseline/`. The checks use full Fourier data and the stated initial shear bounds. They introduce no new sensor readings.

[Dyadic enstrophy sum, shell observation and cutoff-256 comparison](DYADIC_SUM.md)
