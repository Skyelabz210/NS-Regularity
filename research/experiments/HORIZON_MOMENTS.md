# High-frequency sign at the ninth restart

This experiment continues the [PR22 high-pass fixture](PR22_WINDOWS.md) on the same smooth datum ($b=-1/4$, $n=32$, $\nu=1$) and its separate $b=+1/4$ control. The physical cutoff is $|k|>64$, the displaced site is $(1/256,1/128,0)$, and each physical time window has width $2^{-48}$. The finer layouts observe the same physical site. The unit-scale candidate and all residual and radius bounds use $U$, where $u(x,t)=nU(nx,n^2t)$.

## Frozen control

The original 16-window request employed a stop rule. Windows 1–8 give opposite certified signs. In window 9 the full residual slab, high-band occupancy and quantizer all pass. At the same inherited $\eta=1$ and tube radius $\rho=2$, its outward intervals are $[-5.578,17.494]$ for the target and $[-21.494,1.578]$ for the matched control. Both contain zero. The classifier still returns growth and decay. Windows 10–16 are skipped by this rule. [Immutable receipt](../control/receipts/43dc588a113eec732501c7987e1fc904e16b791a0e7bce6c4f17df06ab7a5515.json)

## A sharper enclosure with the same observations

Let $H$ be the fixed physical high pass, which becomes $|k|>2$ in unit variables, and let $L=-\Delta/(2\pi)^2$. In this paragraph gradients and the convection operator omit their $2\pi$ factors. Use $f=400(v+bw)$ as in PR22. The reference bounds are

$$
\|LH f\|_2=\sqrt{2}\,400\le566,\qquad
\|f\|_\infty\le500,\qquad \|\nabla f\|_2=400 .
$$

The first and third follow by Parseval on the two shells. For the second, each base vector $v,w$ has pointwise length at most 1. For instance $\sin^2X\cos^2Y+\cos^2X\sin^2Y$ is a convex combination of $\cos^2Y$ and $\sin^2Y$.

The exact velocity and candidate have mean zero. For their difference $e$ with $\|e\|_{A_3}\le r$, the least nonzero weight is 8. Thus $\|e\|_\infty\le d=r/8$, $\|\nabla e\|_2\le d$ and $\|LH e\|_2\le h=4r/27$. The last two inequalities use the bounds for $s/(1+s)^3$ and $s^2/(1+s)^3$ at $s=|k|_1$. Hölder and the norm-one Leray projector bound the absolute trilinear pairing by the product of the high-pass Laplacian $L^2$ norm, advecting velocity $L^\infty$ norm and advected gradient $L^2$ norm. Expanding all error terms, the transfer error is at most

$$
((566+h)(500+d)(400+d)-566\cdot500\cdot400)/(2\pi).
$$

The viscous loss error is at most $(1132+h)h$. These are in unit variables with the common $(2\pi)^4$ removed. Dividing by $400^2$ gives the same dimensionless enstrophy rate as the frozen run. The centers are computed independently by full Fourier convolution and exact squared Laplacian norm. All reported endpoints are rounded outwards.

At window 9, changing just this estimate yields **[5.769, 6.146]** and **[−10.146, −9.769]**. Thus the earlier loss of sign was enclosure width. No change to the physical datum, radius, observable, operator or sensor is required at that window.

## Carrying the enclosure onwards

The first nine window radii match the frozen policy. For subsequent windows write $V=\|p\|_{A_3}$ (or its computable upper bound) and $R$ for the full residual bound on the local candidate $p$. The existing slab verifier checks the candidate afresh. To select a sufficient trial radius put $B=512$, $a=2^{-19}$, $\delta=2^{-38}$ in unit time. Round $(\eta+\delta R)/(1-a(2V+B))$ upwards to the $2^{-20}$ lattice if the denominator is positive and the result fits $(0,B]$. Then $a\rho^2\le aB\rho$. This is a radius selection rule; acceptance requires every pinned slab inequality. Every accepted radius is charged in full to the next window. The test checks candidate continuity at every restart.

The optional linear predictor switches at the start of window 9 with the same inherited error. From that point it follows the affine approximation $f+(\tau-\tau_8)g$, where $g$ is the full initial Navier–Stokes derivative computed at $f$ with the pinned rational approximation to $2\pi$. All convolution modes are retained. The rational predictor is tested against the *physical* residual including the separate $\pi$ enclosure. To compare its physical observables to the same exact center $f$, add its maximum $A_3$ drift from $f$ to the slab error before applying the signed-rate, occupancy and quantization bounds. This drift is zero for the constant candidate. Errors outside the candidate support are at most the certified slab radius.

Each attempted window with a decidable sensor uses one site, six primary projections and one sister projection per branch. Quantization is certified on the true solution by its interval around the candidate. The full Fourier calculation and the sensor both use the declared source, sign calibration and time window. These are offline certificates and logical query counts.

With the constant predictor, all 16 windows have certified signs. The final window $[15\,2^{-48},2^{-44}]$ has normalized rates **[3.842, 8.073]** and **[−12.073, −3.921]**. This finite-horizon estimate leaves control at arbitrary restarts and general data open.

Run from the review branch with a separate PR22 checkout mounted at `baseline`:

```sh
python3 -IB research/experiments/horizon_moments.py --pr22-scripts baseline/scripts --predictor constant --max-windows 16
python3 -IB research/experiments/horizon_moments.py --pr22-scripts baseline/scripts --predictor linear --max-windows 24
```

## Effect of the incoming radius

With the default radii through window 9 and the affine predictor starting there, the target first loses its certified sign at window 19 (interval [−0.049, 11.964]). The control first loses its sign at window 21 ([−22.130, 2.215]). The residual, occupancy, and quantization checks pass. The target's window 19 residual is at most 109.504 in unit-scale coordinates, while the preceding paid radius is already 11678177/262144. [Verified affine-predictor receipt](../control/receipts/ccb753706aa2eb63475c5e293eae788a816aadfdbde6bcc67632749633f3d6aa.json)

To test how much of this uncertainty came from the early radius policy, append `--early-tight` to the command. This repeats the entire chain from the exact initial field and uses the same sufficient dyadic radius selection on every window. The predictor, physical windows, sensor, and full-state observable remain fixed. Every restart pays the preceding accepted radius in full. A smaller radius at window 19 may only be used after the entire alternative chain through window 18 has passed.


The alternative chain certifies **24 consecutive windows** for both predictors and both phases. The last physical time is $24\,2^{-48}=3\,2^{-45}$. For the affine predictor, the target has rate [5.699, 6.216] on window 19 and the control has rate [−10.487, −9.428] on window 21. Thus the two apparent sign losses under the default incoming radii were resolved by changing only the radius-selection policy over a chain recomputed from time zero.

| Predictor, tighter tubes throughout | Target at window 24 | Matched control at window 24 |
|---|---:|---:|
| Constant | [4.414, 7.502] | [−11.547, −8.369] |
| Affine from window 9 | [4.510, 7.406] | [−11.448, −8.468] |

Each 24-window paired run used 48 logical displaced scalar observations, 288 primary and 48 sister projections. The two finer layouts share the same physical site. The coarse layout remains ambiguous. These cost counts exclude Fourier-oracle and verifier work; the receipts report runtime separately. [Constant receipt](../control/receipts/ad2730a62dcd8595302eec08f2abe1dba5e5991752805e79e95cef8cb4788f8f.json) · [Affine receipt](../control/receipts/0f2a1919e31c15779d63dc9db9cdb36588f01df86950e62cbdd9f180d7ea98a2.json)

### Which part of the restart estimate grows?

The full-tube self-map test requires $(1-2aV)\rho\ge\eta+\delta R+a\rho^2$. For the constant candidate $V=76200$ on both branches and $a=2^{-19}$. Thus charging the entire tube to the next interval implies $\eta_{\rm next}=\rho\ge(32768/23243)\eta$ whenever $\eta>0$. The sufficient tube must eventually cross any fixed error threshold if this rule continues to accept windows indefinitely. This is a property of this proof procedure; it says nothing about growth of the actual velocity error.

The next paired experiment changes only what is carried at the endpoint. Both chains start at the same exact datum and retain the same slab tests and time grid. One charges the whole tube. The other charges the upper bound computed using the mean-zero heat multiplier, the full residual and the nonlinear error integral; its exact value is written in every accepted row and becomes the next input. The implementation was cross-checked on both nine-window smoke chains against the pinned repository's endpoint verifier. [Endpoint bound](../../consolidated/NS_CONTINUATION_CERTIFICATE.md#error-at-the-interval-endpoint)

```sh
python3 -IB research/experiments/horizon_moments.py --pr22-scripts baseline/scripts --predictor linear --max-windows 32 --early-tight --compare-endpoint
```

## Matched 32-window restart comparison

The whole-tube and heat-endpoint routes start from the same exact target and matched control. Both use the affine predictor from window 9. The endpoint rule makes the intervals narrower. Both routes first include zero on target window 29 and control window 30. Occupancy and displacement quantization still pass in those windows. [Paired receipt](../control/receipts/65e6241f5543b9c6964a7bb420e8f55812656f9ebe9b7a7118331e7a693311a5.json)

| First unresolved normalized rate | Whole tube | Heat endpoint |
|---|---|---|
| Target, window 29 | [−2.307, 14.223] | [−2.095, 14.011] |
| Control, window 30 | [−22.090, 2.175] | [−21.767, 1.852] |

The two routes attempted 118 branch-windows in total, including the four inconclusive ones. The 118 offline reads correspond to 59 distinct trajectory-window pairs at a single site. Each attempted slab incurred two full residual evaluations, one to choose a tube and one to check it. See the receipt and independent replay for timing. The strict stop rule skipped target windows 30–32 and control windows 31–32 on both routes.

## Separating predictor error from the frequency tail

The `--origin-tail` experiment changes the time at which the full affine predictor begins, to the very first window. Its trajectory, physical sensor, normalization, whole-tube carry, radius selection and acceptance criteria match the earlier whole-tube run. The full convolution residual is evaluated on every slab. Candidate drift from the original field is added to the error when certifying the same physical observable.

Write $p$ for the candidate, $r$ for its certified $A_3$ tube radius, $d=(r+\sup\|p-f_0\|_{A_3})/8$, and $K$ for a cutoff in unit Fourier coordinates. For every real $K$ at least the reported integer support radius, $H_Kp=0$ on the whole slab. For $|k|_2>K$, the multiplier $|k|_2^2/(1+|k|_1)^3$ is bounded by $1/(1+K)$. The triangle inequality and Parseval give $\|LH_KU\|_2\le r/(1+K)$ for the true solution, with $L=-\Delta/(2\pi)^2$. Consequently the absolute nonlinear contribution to the normalized high-pass enstrophy rate and the normalized viscous loss obey

$$
 |T_K|/D_* \le \frac{r(500+d)(400+d)}{2\pi\,400^2(1+K)},\qquad
 D_K/D_* \le \frac{r^2}{400^2(1+K)^2}.
$$

The nonlinear estimate uses the same velocity and gradient bounds as the signed $|k|>64$ comparison. Both constants are rounded upwards separately. Unit cutoff $K$ corresponds to physical cutoff $32K$. Each row includes the upper bounds at physical cutoffs 256 and 512 when they clear the polynomial support. The statement holds simultaneously for every larger cutoff on that slab. This controls the possible magnitude of the unresolved tail. Its actual sign and the behavior of general data at later restarts remain open.

```sh
python3 -IB research/experiments/horizon_moments.py --pr22-scripts baseline/scripts --predictor linear --max-windows 32 --early-tight --origin-tail
```

The optional `--fine-radius` repeats this exact experiment using a $2^{-40}$ upward rounding lattice for the paid radii in place of $2^{-20}$. It keeps every incoming error and repeats each full residual check.

## Where the signed rate appears

Starting the affine predictor at time zero certifies both signs through $t=2^{-43}$, with each error carried into the next window. At the two earlier undecided windows the new outward rate intervals are [5.951, 5.965] for the target (window 29) and [−9.966, −9.949] for the control (window 30). The target tube radius on window 29 falls from $90178399/1048576$ to $36127/1048576$. The control radius on window 30 falls from $131004651/1048576$ to $51003/1048576$. Starting the predictor at the initial datum drops the first certified residual upper bounds from 334078711.919 to 9.955 and from 343806194.016 to 11.625, respectively. Each of the four numbers bounds a residual of the corresponding candidate in the scaled equation. [Full receipt and output](../control/receipts/dec9c80b848c1dd2086ae1b3e8ef9c73a2583102ca6b82912d1b7f1823c87422.json)

| Normalized bound over both solutions and all 32 windows | Physical $|k|>256$ | Physical $|k|>512$ |
|---|---:|---:|
| Absolute nonlinear transfer | ≤ 0.002143073712 | ≤ 0.001134568436 |
| Viscous loss | ≤ 0.000000000726 | ≤ 0.000000000204 |

The candidate support has maximum squared unit wavenumber 19 throughout. The tail envelope therefore applies, conservatively, at every physical cutoff at least 160. To locate the signed rate more precisely, split the physical $|k|>64$ enstrophy into two orthogonal Fourier bands at 256. If the full rate is in $[l,h]$ and the far-tail transfer magnitude and viscous loss are bounded by $T,D$, the far-tail net rate lies in $[-T-D,T]$. The normalized rate in $64<|k|\le256$ thus lies in $[l-T,h+T+D]$. Across all 32 windows the resulting interval is **[5.941, 5.974]** on the target and **[−9.974, −9.941]** on the control. These bounds localize net enstrophy production or loss and retain any transport across the band boundaries. They do not imply individual triad signs, sustained damping on arbitrary future windows, or a regularity theorem for arbitrary data.

Replay the annular calculation from the verified receipt, using exact fractions and outward rounding to thousandths.

```python
import hashlib
import json
from fractions import Fraction as Q
from pathlib import Path

receipt = Path("research/control/receipts/dec9c80b848c1dd2086ae1b3e8ef9c73a2583102ca6b82912d1b7f1823c87422.json")
raw = receipt.read_bytes()
if hashlib.sha256(raw).hexdigest() != receipt.stem:
    raise ValueError("receipt digest mismatch")
data = json.loads(json.loads(raw)["output"])
for branch in ("trajectory", "matched_control"):
    rates = []
    for row in data[branch]["rows"]:
        lo, hi = map(Q, row["rate_interval"])
        tail = row["far_tail"]["sample_cutoffs"]["256"]
        t = Q(tail["abs_transfer_upper"])
        d = Q(tail["viscous_loss_upper"])
        rates.append((lo - t, hi + t + d))
    if len(rates) != 32:
        raise ValueError("incomplete horizon")
    low = (1000 * min(a for a, _ in rates)).__floor__()
    high = (1000 * max(b for _, b in rates)).__ceil__()
    print(branch, Q(low, 1000), Q(high, 1000))
```

The [matched rounding and scale-collision results](SCALE_COLLISION.md) separate carried-radius rounding from the instantaneous information in the signed observable.
