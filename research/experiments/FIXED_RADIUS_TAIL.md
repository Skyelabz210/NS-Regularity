# Paying for unresolved modes at a fixed analytic radius

On each of two fixed periodic Navier–Stokes trajectories the analytic radius stays constant throughout the test. For the compensated input it is $s=1.21$ and for the low-only control $s=1.55$. The previous reading is at physical time $2^{-40}$, the current reading at $23/2^{44}$, and the next stride ends at $15/2^{43}$. We write $W_s(U)=\sum_k s^{|k|}|\widehat U(k)|$ in unit coordinates, $\tau=1024t$, viscosity one. The corresponding physical velocity Wiener norm is $32W_s$ with physical weight $s^{1/32}$ per unit Fourier radius. All Fourier sums below include both signs.

## Fixed-horizon results

The [queued split replay](../control/receipts/6db24c02df73e1b9d494cda447b1d494d4f92e8e639861a8da7f8110b7dfa9e8.json) retained unit cutoff $K=100$ for the compensated source and 45 for the control. The bounds $(s/R)^KH_R$ on the omitted modes were 23.695 and 43.459, using earlier certificates at *larger* radii $R=1.3,1.8$. The same-radius resets below use an alternative tail proof with viscosity and certified low-mode evolution. They do not use those stronger-radius inputs.

| Quantity at the current midpoint (outward where rounded) | Compensated | Low-only |
|---|---:|---:|
| Full $W_s$ Fourier oracle | $[1079.08261318,1079.08266005]$ | $[1738.71105228,1738.71105371]$ |
| Previous decoded low-mode upper | 1079.08203125 | 1738.709228515625 |
| Current decoded low-mode upper | 1079.082763671875 | 1738.711181640625 |
| Unresolved $K<|k|\le512$, upper | $2.3428\,10^{-5}$ | $7.0906\,10^{-7}$ |
| Unresolved $|k|>512$, upper | $5.1222\,10^{-8}$ | $2.4872\,10^{-9}$ |
| Current decoded upper plus both tail portions | $\le1079.082788$ | $\le1738.711183$ |
| Restart contraction ratio on the next identical stride | $<0.087128$ | $<0.140387$ |

Holding the older low reading while paying the *same current* tail understates the full oracle by more than $0.00055845$ and $0.00182305$, respectively. Dropping the tail from the current decoded number happens to give an upper number on both fixtures: its rounding slack over the upper full-state oracle exceeds $0.00010362$ and $0.00012793$. This is certified by the separate oracle. The low packet alone has no general authority to bound the omitted mass. In fact on the compensated trajectory the conjugate pair $(1,129,1)$ already contributes **more than $5.2495\,10^{-12}$** in the weighted tail at this very midpoint.

For that last lower bound, the [fixed cubic and its all-order remainder](DYADIC_TRANSFER.md) are evaluated at $\tau=b+h=23/2^{34}$. The leading lower amplitude uses the exact $\tau^2$ factor. A rational upper square for $\tau$ pays the heat loss and the monotone remainder. The resulting single-mode amplitude exceeds $5.4845\,10^{-23}$. No such single-mode lower claim is made for the low-only input here.

There is also an exact omission countercheck on separate shear solutions at the same times, viscosity, weights and low cutoffs. Add $s^{-(K+1)}\sin(2\pi(K+1)y)e_z$ to a parallel low shear. Every retained Fourier coefficient of the two solutions agrees at every time because their advection vanishes. Their full weighted norms differ by $\exp[-(2\pi)^2(K+1)^2\tau]>0$ at the midpoint. The executable verifies a rational lower bound using $e^{-x}\ge1-x$. This refutes an exact full-norm decoder from the retained coefficients alone.

## What supplies the readings

The source is the [previously certified affine Fourier predictor](UNWEIGHTED_ENDPOINT.md), evaluated at the stated epoch with inherited errors. The low observable is $L_K=W_s(P_{\le K}U)$, where $P_{\le K}$ is the Fourier projection of the actual solution. Its reference encoder accepts only when the entire interval selects one $X=\lceil4096(L_K-C)\rceil$ in the admitted signed window; $C$ is the initial low norm rounded down to an eighth. The source, baseline, scale, viscosity, time, acquisition number, weight, cutoff, grid and offset bind both trays. The six primary residues and modulus-30031 sister yield $C+X/4096$ at the scalar readout boundary. The same grid is used at both times on both inputs. Cross-source splices, an older event and a same-value event with a different acquisition number are rejected. With the sister omitted the interface returns undetermined.

There are two distinct low observation epochs per source and three emitted reference events including the duplicate-event control, seven lanes per event, and zero physical instrument queries. The compensated and control predictors have respectively 144 and 118 nonzero midpoint vectors; these counts include both signs. The complete retained balls contain 4,187,857 and 381,915 signed lattice positions including the origin. A residual error covers the positions lacking a predictor coefficient. The proof does not individually measure those millions of coefficients. The capped and uncapped residual assemblies each process 3,376 and 2,016 nonzero time-power/mode defect pairs, respectively. The recovery is a reference producer, not a constant-cost claim about acquiring the Fourier field.

The full oracle propagates the residual at weight $s^{|k|}$, starting from rational sine amplitudes with outward initial weighted error. It encloses both low and full norms and propagates error across all four slabs without clearing it. The guard uses a separate calculation with capped weight $s^{\min(|k|,512)}$. This weight is submultiplicative and agrees with the analytic weight below the cap; it does not assume any exponential decay of the unobserved high field. For this finite predictor all defect frequencies lie under 512, so the two residual calculations give the same low error. An independent oracle expands the residual by polarization, uses a separate error ball, and computes $s^{|k|}$ by rational bounds on log and exp instead of binary roots. It puts the compensated midpoint in $[1079.08262660,1079.08264663]$ and the control midpoint in $[1738.71105269,1738.71105330]$.

## Positive-time tail inequality

Let $J$ be a guard cutoff, $T=W_s(P_{>J}U)$, and split the actual flow into low $v=P_{\le J}U$ and high $w$. Suppose all times in a slab have certified bounds
$$W_s(v)\le L,\quad W_s(Dv)\le G,\quad W_s(P_{>J}N(v,v))\le F,$$
where $D$ has multiplier $|k|$ and $N$ is Leray-projected convection with the $2\pi$ multiplier removed. Write $\beta=2\pi$ and $D_j=\sum_{|k|>J}|k|^j s^{|k|}|\widehat U(k)|$. Taking upper derivatives of the coefficient norms and summing gives
$$ T'+\beta^2D_2\le\beta\bigl(F+(L+T)D_1+GT\bigr). $$
Indeed the ordered low/high and high/high interactions are bounded by $LD_1$ and $TD_1$; the reverse ordered term costs $GT$. Projection has norm at most one. If $T\le\delta$ then $D_1\le D_2/J$ and $D_2\ge J^2 T$. Positive
$$ \gamma=\beta_- \big[\beta_-J^2-J(L+\delta)-G\big] $$
therefore gives $T'\le-\gamma T+f$, $f=\beta_+ F$. The invariant conditions are $T_{\rm in}\le\delta$ and $f\le\gamma\delta$. For slab duration $d$ the outgoing upper is the smaller of
$$\max(T_{\rm in},f/\gamma),\qquad T_{\rm in}/(1+\gamma d)+f\min(d,1/\gamma).$$
The second formula follows from variation of constants, $e^{-x}\le1/(1+x)$. The incoming upper at every later slab is the preceding outgoing bound, rounded outwards. The initial tail above 512 is zero by the *initial* source contract only.

To justify the estimate without assuming the conclusion about analytic regularity, first use weights $s^{\min(|k|,M)}$ with $M\ge J$ on the smooth time interval. They are bounded and submultiplicative, the low data stay unchanged, and the supplied bound on projected low-low forcing dominates the capped version. Ordinary smoothness justifies summation (or finite truncation and passage to the limit). A scalar comparison at $\delta$ preserves the bound, and monotone convergence as $M\to\infty$ recovers the claimed tail. Uniform low data and invariant inequalities on a covering sequence of slabs would give a conditional continuation criterion at this fixed radius, since the full Wiener norm is at most $L+\delta$ and a positive radius controls Sobolev norms. A covering sequence with uniform bounds is not proved here.

For the fixture, let $P$ denote the finite reference polynomial, $P_*,G_*$ uniform upper bounds for its weighted mass and first derivative moment, and $e$ the capped residual error on the slab. The endpoint maximum of each convex affine-polynomial norm bounds it throughout. For $J=512$, $P$ lies below $J/2$, so its self-interaction cannot directly force above $J$. The true low modes differ from $P$ by at most $e$, giving
$$L=P_*+e,\qquad G=G_*+Je,\qquad F=e(JP_*+G_*+Je).$$
The replay uses $\delta=2e$. At the original low cutoffs the conservative decay margin already fails on the first slab. At 512 all four slabs satisfy both invariant inequalities. The intermediate band $K<|k|\le512$ is charged separately to $e$ because the predictor vanishes there. Thus viscosity can absorb the high interactions at fixed radius **when the low modes and their production of new high modes are bounded over the whole elapsed slab**. The packet is an endpoint reading; the validated evolution supplies this additional time-dependent input.

Mount baseline revision **8e70480ad30004b945cd57077e871f890de58fcd** at **baseline/** and run

~~~sh
python3 -IB research/experiments/unweighted_endpoint.py --pr22-scripts baseline/scripts --task split-reset
python3 -IB research/experiments/fixed_radius_tail.py --pr22-scripts baseline/scripts --task controls
python3 -IB research/experiments/verify_fixed_radius_tail.py --pr22-scripts baseline/scripts
~~~

The next runnable ticket uses **--task guard-scan** to find the first passing integer guard between the original cutoff and 512 on each trajectory with the same conservative low data and barrier. It records the first failing condition by guard and the full signed lattice count at the first successful guard. This tests sufficiency and observation burden, not an optimal cutoff for the equation.

The completed cutoff scan and the frequency-localized forcing comparison are in [Which low modes can force the tail?](EDGE_GUARD.md).
