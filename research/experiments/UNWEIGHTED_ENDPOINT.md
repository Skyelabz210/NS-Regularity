# Where the unweighted restart input comes from

Both fixed periodic trajectories reach physical time $15/2^{43}$ from $2^{-40}$, at viscosity one and physical scale 32. This extends the [fixed-radius comparison](RESTART_COVERAGE.md) by two elapsed strides on the same data. In unit variables write $b=2^{-30}$, $h=7/2^{34}$, $\tau=1024t$, and $W_r(U)=\sum_k r^{|k|}|\widehat U(k)|$. All Wiener numbers below refer to the unit velocity $U$; physical velocity has Wiener norm $32W_1(U)$.

## What paid for the two strides

The original refresh was **one slab of duration $2h$**. It obtained $W_1(U(b))<726.844$ independently of the weighted calculation: the two complete initial spectra each have $W_1(U(0))\le710$, and the origin-to-$b$ viscous tree bound at weight one is $710[1+x/(4(1-x))]$, $x=4\cdot710\sqrt b<1$. No positive-radius norm or later continuation enters this estimate. It is a bound on the solution at $b$, yet its value is the same for both inputs. On its own it gives an unweighted two-stride contraction ratio below 0.083. [Original refresh receipt](../control/receipts/b4ee9dd037d83efa5c389fecd739390eddee65bb91379acf1c8493a26ffe4b58.json)

Hölder gives $W_s\le B^{1-\theta}S^\theta$ when $W_1\le B$, $W_r\le S$, and $s\le r^\theta$. With $\theta=3/4$, the compensated radius changes from 1.3 to 1.21 and the control radius from 1.8 to 1.55. The two-stride ratios are below 0.736889 and 0.753038. Both old fixed-radius scalar time ceilings fall short of $2h$. Replacing $B$ by the inherited $S$ loses even the single-stride gate at the start. The gain in this comparison comes from an independent upper bound at weight one and spending radius to exploit it. There was no norm measurement at the intervening time.

## A midpoint with its own error and reading

The new test puts an actual restart at $b+h$ and ends at exactly the same $b+2h$. Both policies use the same intermediate radius $r_m$, obtained by rounding $r^{7/8}$ down, and the same final radius $s$ as the original comparison. Both check $r_m^8\le r^7$ and $s^7\le r_m^6$. In each policy the outgoing weighted norm of the first stride is the incoming weighted norm of the second. The two policies differ only in the unweighted information:

* The scalar policy issues the preceding origin-to-$b$ bound and propagates that unweighted bound by the exact Catalan update to the midpoint.
* The residual policy independently encloses the true unweighted norm at each time. It carries the previous residual error into the next slab and feeds source-bound, outward-quantized upper readings into the same Hölder and weighted restart calculations.

| Source | True $W_1$ at $b$, outward interval | True $W_1$ at $b+h$, outward interval | Second-stride ratio, scalar → residual (upper) |
|---|---|---|---|
| Compensated | $[707.20135819,707.20135824]$ | $[707.20164165,707.20164175]$ | $0.668125\to0.661179$ |
| Low-only | $[707.20117913,707.20117918]$ | $[707.20146259,707.20146269]$ | $0.690499\to0.683239$ |

On both flows the actual unweighted norm rises by more than $0.00028342$. The upper readings decoded at the first and second restarts are $2896697/4096$ and $1448349/2048$. The first one is **below the actual midpoint norm** on both flows. The compensated final normalized exterior enstrophy above unit radius 512 has upper bounds $3.0523\,10^{-77}$ with the carried scalar and $2.9665\,10^{-77}$ with the independent readings, for the two matched restart policies. One slab in the original test gave $2.0147\,10^{-77}$ at the same horizon. Additional subdivision costs uncertainty here. The signed-work calculation retains both switching shells from the preceding publication.

### Independent unweighted residual

Starting with the actual normalized baseline Fourier field and the three or four positive sine shears, round each possibly irrational sine amplitude down on a $2^{-128}$ grid. Both Fourier signs are included. Charge their total norm discrepancy as $\eta_0$. Let $P(\tau)=P_0+\tau P_1$ with $P_1=-q^2 D^2P_0-q\,N(P_0,P_0)$, where $D$ has multiplier $|k|$, $q$ is the pinned rational approximation to $\beta=2\pi$, and $N$ is projected convection with the factor $\beta$ removed. This predictor is determined before any later solution is used. Its slope includes 144 and 118 modes on the two sources.

Put $(V,G,D_0)=(W_1(P_0),W_1(DP_0),W_1(D^2P_0))$, and $(v,g,d)$ similarly for $P_1$. Since the advecting fields are solenoidal, $W_1(N(P,Q))\le W_1(P)W_1(DQ)$. With $|\beta-q|\le\epsilon$, $\beta_+=q+\epsilon$, the all-mode residual on $[l,t]$ is at most
$$R_0+tR_1+t^2R_2,\quad
R_0=\epsilon[(2q+\epsilon)D_0+VG],\quad
R_1=\beta_+^2d+\beta_+(Vg+vG),\quad R_2=\beta_+vg.$$
Here $R_0$ includes the error in both the viscous and nonlinear multipliers. Fields and projectors are evaluated over the rationals, with integer upper/lower square roots for coefficient lengths. If $R$ bounds the residual and $P_*\ge\sup W_1(P)$, the mild error on a slab of length $d_t$ maps a ball of radius $e$ into the bound $\eta_{\rm in}+d_tR+\sqrt{d_t}(2P_*+e)e$. The code takes $e\ge(5/4)(\eta_{\rm in}+d_tR)$ and verifies $\sqrt{d_t}(2P_*+e)\le1/5$ and $2\sqrt{d_t}(P_*+e)<1$. The same $e$ enters the next slab. It follows that $W_1(U(t))$ lies between $W_1(P(t))-e$ and $W_1(P(t))+e$. No positive-radius inequality or target endpoint regularity is needed by this certificate.

The separate convolution checker expands all three time powers of $P'+\beta^2D^2P+\beta N(P,P)$ directly, pairs all modes before taking norms, and uses its own smaller error ball with factor $11/10$. It includes 3376 nonzero time-power/mode pairs on the compensated field and 2016 on the control. It independently places the respective midpoint rises above $0.0002834763$ and $0.0002834758$.

For the reference readout the integer is $X=\lceil4096(W_1(U)-710)\rceil$. The entire certified interval must select one integer inside the pinned decoder’s admitted range $[-30030,30030]$. Each primary lane and the modulus-30031 sister observe this same integer. The returned scalar upper bound is $710+X/4096$. A missing sister in this interface yields no decoded upper, and stale readings and cross-source splices reject (including equal numeric readings from different flows). This is a reference producer for a nonlocal spectral observable. Obtaining the interval and its unresolved-mode error is the essential cost; the residue tuple alone does not supply it.

## An arbitrary restart schedule

At each incoming time $t_i$, independently certify $W_1(U_i)\le B_i$ with all prior uncertainty paid. If $W_{r_i}(U_i)\le S_i$, $r_{i+1}\le r_i^{\theta_i}$ and $0<\theta_i<1$, then a sufficient single-step test for unit duration $d_i$ is
$$ 16d_i\,B_i^{2(1-\theta_i)}S_i^{2\theta_i}<1. $$
It is the exact threshold for this interpolated scalar gate, subject to outward rounding. The next weighted input must include the full outgoing bound. The physical times advance by $\sum d_i/1024$. For example a uniform gate margin gives a uniform factor between $B_i$ and the unweighted all-slab bound by direct unweighted propagation whenever $B_i\le S_i$. On slabs covering a finite horizon, $\sum_i d_i B_i^2<\infty$ then controls $\int\|U\|_\infty^2\,d\tau$. These are conditional requirements, not consequences of the finite run.

There is an additional constraint if radii can **only be spent**, even with a new unweighted number on every slab. Suppose $S_0\ge m>0$, all supplied $B_i\ge m$, and a radius floor $r_*>1$ must be kept. Restrict the update to interpolation followed by the same exact positive Catalan majorant, $M_i=B_i^{1-\theta_i}S_i^{\theta_i}$, $x_i=4M_i\sqrt{d_i}$, $S_{i+1}\ge M_i g(x_i)$, $g(x)=2/(1+\sqrt{1-x})$. Write $p=\log(r_*)/\log(r_0)>0$. Every prefix and suffix product of the used $\theta_i$ is at least $p$, because $r_*\le r_{i+1}\le r_0^{\prod_{k\le i}\theta_k}$ and the factors are at most one. Iterating the logarithms gives $M_i\ge P_i=m\prod_{k<i}g(x_k)^p$. For each step,
$$d_i\le (P_i^{-2}-P_{i+1}^{-2})\,
\frac{x_i^2}{16(1-g(x_i)^{-2p})}
\le (P_i^{-2}-P_{i+1}^{-2})\,\frac{\varphi^{-5}}{p}.$$
The final inequality uses $1-y^p\ge p(1-y)$ for $0\le y\le1$ and the previous [exact scalar efficiency bound](RESTART_COVERAGE.md). Consequently $\sum d_i\le\varphi^{-5}/(p m^2)$ for this restricted policy. This is a ceiling for guaranteed coverage by that policy. It says nothing about the actual lifetime of the two solutions. In particular even a repeatedly supplied constant positive $B_i$ cannot by itself make this positive-radius policy cover arbitrary time. A positive-radius norm reset, heat smoothing which earns radius back, or a different continuation estimate changes the premises.

## Replay and next test

With the fixed PR22 revision **8e70480ad30004b945cd57077e871f890de58fcd** in the baseline directory, run

~~~sh
python3 -IB research/experiments/restart_coverage.py --pr22-scripts baseline/scripts --task refresh
python3 -IB research/experiments/unweighted_endpoint.py --pr22-scripts baseline/scripts --task inherit
python3 -IB research/experiments/verify_unweighted_endpoint.py --pr22-scripts baseline/scripts
~~~

The separately replayed **--task heat-radius** experiment takes only the midpoint's certified unweighted upper into a time-growing exponential norm. In a slab of length $h$, use weight $\exp(\beta \sigma |k|/\sqrt h)$ at elapsed $\sigma$. Completing the square gives weighted heat input at most $e^{1/4}B$. Reserving half of the Laplacian to pay the derivative bounds the bilinear kernel integral by $2 e^{1/2}\sqrt h$. The code uses rational upper bounds $4B/3$ and $4\sqrt h$ respectively. It checks the contraction and the achieved positive radius at the same terminal time. Any price in the uniform exterior estimate is reported separately. Whether that radius is large enough to replace the previous positive-radius certificate at cutoff 512 is a separate check.

For the two admitted sources the decoded midpoint upper is identical, and this particular heat-only certificate gives a rational radius above $1.0001211$ with contraction ratio below 0.304538. At this radius the cutoff-512 decreasing-multiplier check fails. The all-mode replacement $\sup_{y\ge0}y/r^y=1/(e\log r)\le r/[2(r-1)]$ gives an upper exterior enstrophy of about $1.127\,10^8$ in normalized units; the previous smaller-radius inherited certificate was below $3\,10^{-77}$ on the compensated input. The loose heat estimate does not identify the actual tail magnitude. [Midpoint receipt](../control/receipts/61e216518f29ea01b015685149a51d9c3547b1210bb8565ebd4b879e0743a959.json) · [Heat-radius control](../control/receipts/ec555706b05cac4b65597d5d80bb8b329ec37b24dc35cbd2bbbe1bbb0bbe781b.json)

The next runnable experiment is **--task split-reset**. At the same populated midpoint it keeps the target radius $s=1.21$ or $1.55$. It takes the independently enclosed polynomial centre $P$ and unweighted error $\eta$, and inherits the *larger* weight $R>s$ with bound $H_R$ from the earlier certified reblocking at the same physical time. For each integer $1\le K\le128$ the tested inequality is
$$ W_s(U)\le \sum_{|k|\le K} s^{\lceil |k|\rceil}|\widehat P(k)|+s^K\eta+(s/R)^K H_R .$$
The last term must be supplied even when the finite centre has empty bands. The ticket compares the smallest of those certified upper bounds with Hölder using the same $H_R$ and the signed midpoint packet, then advances the identical elapsed stride. Counts of retained coefficients and the split of uncertainty are recorded. Such a reset still depends on upstream evidence at a stronger radius.

[Fixed-radius norm renewal, stale controls and viscous tail absorption](FIXED_RADIUS_TAIL.md)
