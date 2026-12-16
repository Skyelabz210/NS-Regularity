# A generated sideband over a viscous time window

Use the [compensated periodic datum](SCALE_COLLISION.md), viscosity one, $A=400$, and either $b=\pm1/4$. Unit time is $\tau=32^2t$; unit wavevector $k$ has physical wavevector $32k$. Each $N$ labels a different smooth datum. The target and control are always evaluated on the same solution and at matched times.

## Instantaneous curvature

For $q=(1,N+1,1)$ and $d=|q|^2=(N+1)^2+2$, set
$$
{\cal E}_q=\frac{\|\nabla H_{\pm q}U\|_2^2}{2(2\pi)^2A^2}
=\frac{d}{A^2}|\widehat U(q)|^2.
$$
The initial coefficient and enstrophy rate vanish. Among the full compensated support only the ordered pair $p=(1,1,1),r=(0,N,0)$ and its reverse force $q$ initially. The convective coefficient before Leray projection, with $2\pi$ omitted, is $iA(-1,1,N)/(16N^2)$. Projection subtracts $2Nq/d$ from $(-1,1,N)$. Hence
$$
\frac{{\cal E}_q''(0)}{(2\pi)^2}
=\frac{d(N^2+2)-4N^2}{128N^4}\ \longrightarrow\ 1/128 .
$$
The empty control $q_c=(1,N+5,1)$ has no quadratic source and has zero initial curvature. Full Fourier convolution and the independent identity $d|P_qv|^2=|q\times v|^2$ give the same rational values. [Curvature receipt](../control/receipts/c316d8d70d7720dfbf5dbb1cbb822b9dc377dc448697608070f1a0fe5d321a2f.json)

## Paying every later interaction

Use the Wiener norm $\|u\|_{\mathcal A}=\sum_k|\hat u(k)|_2$ and its time supremum on $[0,T]$. The mild bilinear operator applies convective divergence, Leray projection and the heat semigroup, integrated in time. Its norm is at most $\sqrt T$: the Fourier multiplier of the heat derivative at lag $h$ has norm at most $(2eh)^{-1/2}\le1/(2\sqrt h)$. Convolution in $\ell^1$ and integration prove the bound. At support $|k|\le mK$ the alternative bound $7mKT$ follows from $2\pi<7$.

Expand the mild solution in homogeneous binary trees with heat-evolved initial data at the leaves. At degree $m$ there are $c_{m-1}=\binom{2m-2}{m-1}/m$ trees. The initial Wiener norm is below $S=710$ uniformly. The base contributes $500\sqrt2$, the three small shears contribute less than $3/16$ together, and the far shear contributes $H=N^{-2}$. The code checks the weight bounds. For $x=4S\sqrt T<1$ the absolutely convergent tree sum solves the mild equation. Each degree has support $|k|\le mN$, so every fixed polynomial derivative weight still gives convergence. This produces the smooth solution on the certified window. Failure of this sufficient majorant at a longer time is recorded separately.

Both ordered sources of the exact degree-two response at $q$ have the same heat factors and a fixed combined vector direction. Its scalar heat integral is
$$
J(T)=\int_0^T \exp\big(-(2\pi)^2[d(T-s)+(N^2+3)s]\big)\,ds.
$$
For the pinned rational bounds $a_-\le2\pi\le a_+$,
$$
\frac{a_- A}{16N}(1-2/d)T\max(0,1-a_+^2dT)
\le|\widehat U_2(q,T)|\le\frac{a_+ A}{16N}(1+N^{-2})T .
$$
The lower bound uses the projected $z$ component. The upper uses the Euclidean length before projection. The matched control has zero degree-two response throughout the window.

For degrees $3\le m\le12$, terms containing at least one far input cost at most
$$
m c_{m-1}H[S\min(\sqrt T,7mNT)]^{m-1}.
$$
Marking one far leaf overcounts terms with several. Low-only terms can reach either output only for $m\ge M=\lceil(N+1)/16\rceil$, since each low leaf has $|k_y|\le16$. Their bound is $c_{m-1}S[S\min(\sqrt T,7m16T)]^{m-1}$. Above degree 12, the marked sum is at most $H x^{12}(13-12x)/(1-x)^2$, and the low-only sum is at most $S x^{\max(12,\min(32,M-1))}/(1-x)$. Their sum with the finite degree bounds, $R(T)$, pays every remaining interaction, including the compensated low shears. Subtract it from the quadratic lower amplitude at the endpoint and add it to the uniform upper amplitude. The control's amplitude is at most $R(T)$ throughout. Squaring with each pair's own Laplace weight gives its enstrophy interval.

## Window results and scaling

Set $T=1/(D^2N^2)$ in unit time. Every tested frequency passed at common $D=1024$. The longest passing windows in the registered finite search are below. The decimal bounds are rounded outward; exact rationals and every attempted earlier cutoff are in the run output.

| $N$ | $D$ | Normalized target enstrophy at the endpoint | Normalized control enstrophy throughout |
|---:|---:|---:|---:|
| 64 | 1024 | $[6.55\,10^{-21},1.10\,10^{-20}]$ | $\le1.60\,10^{-22}$ |
| 128 | 512 | $[4.72\,10^{-21},1.34\,10^{-20}]$ | $\le5.83\,10^{-22}$ |
| 256 | 512 | $[4.01\,10^{-22},6.69\,10^{-22}]$ | $\le8.73\,10^{-24}$ |
| 1024 | 256 | $[2.49\,10^{-23},4.16\,10^{-23}]$ | $\le5.30\,10^{-25}$ |
| $2^{20}$ | 8 | $[4.14\,10^{-30},3.23\,10^{-29}]$ | $\le1.06\,10^{-32}$ |

The initially empty pair's endpoint enstrophy equals its integrated net gain. The sign of its derivative at every intermediate time remains unspecified.

There is an analytic scaling consequence. Fix $\theta>0$ and set $T=\theta/N^2$. At sufficiently large $N$, $x=O_\theta(N^{-1})$. The marked remainder is $O_\theta(N^{-4})$: a far leaf costs $N^{-2}$ and at least two bilinear factors occur. Low-only terms are $O_\theta(N^{-12})$ or smaller as $M$ grows. Uniformly across the integration interval the exponent in $J(T)$ tends to $-(2\pi)^2\theta$ because $d/N^2$ and $(N^2+3)/N^2$ both tend to one. The projected forcing magnitude is asymptotic to $(2\pi)A/(16N)$. Consequently, at exact precision,
$$
\lim_{N\to\infty}N^4 {\cal E}_q(\theta/N^2)
=\frac{(2\pi)^2\theta^2e^{-2(2\pi)^2\theta}}{256},\qquad
{\cal E}_{q_c}(\theta/N^2)=O_\theta(N^{-6}).
$$
This is an elapsed-time scaling law across the specified family. Arbitrary successive transfers on a single trajectory remain open.

## Reproduction and next control

Mount the scripts of PR22 commit `8e70480ad30004b945cd57077e871f890de58fcd` at `baseline/scripts` and run

```sh
python3 -IB research/experiments/sideband_window.py --pr22-scripts baseline/scripts --task window
```

The separate `--task budget` experiment encloses integrated nonlinear work and viscous loss for the same pair. Under this normalization the loss is $2(2\pi)^2d{\cal E}_q$ per unit time. On a panel $[a,b]$ use $a\max(0,1-a_+^2db)$ for the lower heat-time factor and $R(b)$ for the uniform error. The positive-part lower amplitude and uniform upper amplitude bound the energy at every time in that panel. Integrate the resulting intervals to bound viscous loss. The time integral of nonlinear work equals endpoint enstrophy plus the accumulated viscous loss.

The [work budget and second interaction on a fixed trajectory](FIXED_SIDEBAND.md) compare the signed forcing directly with the endpoint balance.
