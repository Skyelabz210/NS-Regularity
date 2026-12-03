# Which low modes can force the tail?

We lowered the damping cutoff one integer at a time on the same two smooth, unforced periodic solutions. The spectra, source-bound low-frequency readings, physical windows, target radius, incoming tail, and acceptance inequalities are matched. When the cutoff changes, the tail propagated is the actual portion above that cutoff, initialized only at the original compact datum. Each rule carries its own certified outgoing tail into the next slab. The split tracks weighted Fourier amplitudes. The physical kinetic energy of either trajectory is unchanged by this analysis. The budget is $\delta=2e$ on both routes, where $e$ bounds the whole low residual. The original four slabs end at physical times $9/2^{44}$, $2^{-40}$, $23/2^{44}$ and $15/2^{43}$. Unit time is $1024t$, unit viscosity is one and the physical velocity Wiener norm is $32W_s$ with weight $s^{1/32}$ per physical Fourier radius. The unchanged final restart is from $23/2^{44}$ to $15/2^{43}$. The original cutoff scan has a [verified receipt](../control/receipts/6dfd0c3292698762991bb691d98ea8a231fa0c929c6bc16ee0516848c2f8bad0.json).

| Quantity | Compensated trajectory | Low-only control |
|---|---:|---:|
| Fixed radius $s$, observed unit cutoff $K$ | 1.21, 100 | 1.55, 45 |
| First sufficient integer guard under the original rule | 263 | 418 |
| First failure going down from 512 | 262 | 417 |
| Upper forcing / allowed forcing at that failure, first slab | 1.0036961 | 1.0031637 |
| Same ratio with frequency-localized forcing, same guard | 0.314250 | 0.077424 |
| First sufficient integer guard under the localized rule | 211 | 295 |
| Next lower integer, first-slab ratio | 210, 1.0017554 | 294, 1.0144413 |
| Signed lattice points in old / new guard ball, including zero | 76,196,391 / 39,347,703 | 305,917,953 / 107,534,147 |
| Midpoint upper for the entire complement above $K$ at new threshold | $2.34356\,10^{-5}$ | $7.09209\,10^{-7}$ |

Ratios in the table are descriptive rounded values. The executable compares exact rational bounds. At the old failing guards, damping is strictly positive and the incoming tail is zero on the first slab. All four slabs pass there once the forcing estimate accounts for spectral support. This isolates slack in the original forcing estimate. At 210 and 294, even the new upper forcing estimate exceeds its budget. The experiment gives no lower bound on actual production that would show a dynamical threshold at those cutoffs.

## Holding the acceptance test fixed

For an integer guard $J$, let $v=P_{\le J}U$ and $T=W_s(P_{>J}U)$. Write $P$ for the affine Fourier predictor, with all its frequencies inside radius $H$, and $R=v-P$. Uniform slab inputs $P_*,G_*$ bound $W_s(P)$ and $W_s(DP)$, where $D$ multiplies by $|k|$. Write $\beta=2\pi$ and $\beta_\pm$ for its pinned rational enclosure. The [existing tail inequality](FIXED_RADIUS_TAIL.md) uses
$
\gamma_J=\beta_-\big[\beta_-J^2-J(P_*+e+2e)-G_*-Je\big].
$
Both routes require positive $\gamma_J$, $2\sup|k_P|\le J$, $T_{\rm in}\le2e$, and $f\le2e\gamma_J$. Here $f$ bounds the weighted, projected low-low forcing, including its derivative multiplier $\beta$. Both use the same heat evolution and inherit the error. The old budget $f_{\rm old}=\beta_+ e(JP_*+G_*+Je)$ charges every low residual coefficient as if it could interact with the whole predictor to cross $J$.

## A fixed-radius frequency moment

In addition to the ordinary capped weighted residual, enclose $U-P$ in the bounded weight
$
w(k)=s^{\min(|k|,512)}\big[1+\min(\|k\|_1,512)/16\big].
$
Both factors are submultiplicative by the triangle inequality and $1+a+b\le(1+a)(1+b)$ for $a,b\ge0$. The same heat-kernel contraction argument therefore applies. Initial error, Fourier defect and incoming error are all paid in this weight. Let $m$ be the resulting error upper throughout a slab. It uses the *same* analytic radius and the additional polynomial frequency moment comes from the Fourier residual calculation. Smoothness on the certified interval suffices to use the bounded weight.

If a predictor mode and a residual mode sum to a frequency above $J$, the residual mode must have $|k|>J-H$. We use $H=\lceil\sup|k_P|\rceil$ and only apply this bound where the support and damping gates already pass. For $|k|\le J\le512$, the polynomial factor is at least $1+|k|/16$. Define
$
 E_{\rm edge}=\min(e,m/[1+(J-H)/16]),\quad
 D_{\rm all}=\min(Je,16m),\quad D_{\rm edge}=\min(JE_{\rm edge},D_{\rm all}).
$
We use these bounds for the outer part of $R$, the derivative moment of $R$, and the derivative moment of its outer part. The predictor self-interaction cannot cross the guard under the existing support condition. The three remaining ordered convection terms $P\cdot\nabla R$, $R\cdot\nabla P$, and $R\cdot\nabla R$ give
$
 f_{\rm edge}=\beta_+(P_*D_{\rm edge}+G_*E_{\rm edge}+eD_{\rm all}).
$
The projector is a contraction for each vector. The low and high linear coupling terms in $\gamma_J$ retain the original coarse coefficient to isolate the effect of changing only $f$. The full band $K<|k|\le J$ is paid separately by the original residual since the predictor vanishes there at the midpoint. The independent checker forms a polarized residual, evaluates weights by rational log and exponential enclosures, and checks all integer cutoffs after dividing the scalar inequalities by $e$. Both independently computed midpoint Fourier intervals lie inside the reported full-state intervals.

## Cost and scope

There were two source epochs per flow, three reference packet encodings including the duplicate-acquisition negative control, and seven residues per encoding (six primary and one same-event sister). The refinements require zero additional packets and zero live sensor queries. There were 144 or 118 nonzero midpoint predictor vectors, counting both signs. Per flow the discovery calculation runs three Fourier residual assemblies (full, capped, capped with polynomial moment), with 3,376 or 2,016 nonzero defect degree/mode pairs per assembly. The second rule needs one extra assembly. It tests 413 or 468 integer cutoffs per rule plus replay of selected boundary cases. Lattice cardinality describes the size of a dense ball. It is separate from the actual number of coefficient vectors used. The receipts record wall-clock cost for discovery and replay.

For a general trajectory the required new input for this comparison is a uniform or integrably controlled bound on low-mode forcing across the moving frequency boundary. One precise fixed-guard version follows by varying constants in $T'\le-\gamma(t)T+f(t)$, while the proposed budget holds. For $A(t)=\int_0^t\gamma(r)\,dr$, the barrier closes if at all times
$
e^{-A(t)}T(0)+\int_0^t e^{-[A(t)-A(r)]} f(r)\,dr\le\delta(t)
$
with a valid comparison barrier (strict margin or a separate boundary-invariance argument). This condition allows time-dependent envelopes. An arbitrary-data continuation argument via this method must also bound the retained modes, preserve the analytic radius on the interval in question, and cover the physical horizon. Changing $J$ requires an explicit transfer of the switching shell at the change. This experiment derives none of those bounds for general data.

## Matched phase control for the next ticket

The runnable control uses two separate shear/passive-scalar solutions on the unit periodic domain at $J=256$. At time zero they agree in every modal magnitude. The two low waves at $(1,0,0)$ and $(0,J,0)$ generate a vertical component at $(1,J,0)$. Flipping only the phase of that receiving sine reverses its signed nonlinear work. The CLI evaluates the complete projected convolution and compares the integrated signed work with viscous loss on $0\le\tau\le2^{-29}$.

Here the only horizontal velocity is $v_y=e^{-\beta^2\tau}\cos(\beta x)$. If $z_n$ is the vertical Fourier coefficient at $(n,J,0)$, it obeys
$
 z_n'=-\beta^2(n^2+J^2)z_n-i\beta J e^{-\beta^2\tau}(z_{n-1}+z_{n+1})/2 .
$
The initial mass of this row is one. Heat contraction and the two shifts give $\|z\|_1\le(1-\beta_+Jd)^{-1}$ on a window of length $d$ with $\beta_+Jd<1$. Applying Duhamel separately at $n=0,1,2$ bounds the change of the triad product. The exact pair half-energy balance uses nonlinear work $-\beta J e^{-\beta^2\tau}\operatorname{Re}[\overline{z_1}i(z_0+z_2)]$ and loss $2\beta^2(1+J^2)|z_1|^2$. This control asks which sign information is lost when the estimator retains magnitudes only. It has separate initial data from the cutoff scan.

With PR #22 revision **8e70480ad30004b945cd57077e871f890de58fcd** mounted at **baseline/**, run

~~~sh
python3 -IB research/experiments/fixed_radius_tail.py --pr22-scripts baseline/scripts --task guard-scan
python3 -IB research/experiments/edge_guard.py --pr22-scripts baseline/scripts --task edge-split > edge-split.json
python3 -IB research/experiments/verify_edge_guard.py --pr22-scripts baseline/scripts --results edge-split.json
python3 -IB research/experiments/edge_guard.py --pr22-scripts baseline/scripts --task signed-pair
~~~

The completed phase-pair comparison and independent endpoint calculation are in [Phase controls for one populated Fourier pair](PHASE_PAIR.md).
