# Phase controls for one populated Fourier pair

On the unit periodic torus take unforced Navier–Stokes with viscosity one and $\beta=2\pi$. The shear velocity is $u_y=e^{-\beta^2t}\cos(\beta x)$, $u_x=0$, and the vertical velocity is a passive scalar independent of the third spatial coordinate. Its positive-$y$ row has wavevectors $(n,J,0)$ with $J=256$. Initially $z_0=1/2$, $z_1=i\sigma r$, and all other entries of that row vanish. The opposite row supplies the conjugates. The receiving pair is $\pm(1,J,0)$, just outside radial cutoff $J$. Between the two phases $\sigma=\pm1$, every individual initial modal energy agrees. All results below use the full interval $[0,2^{-29}]$ in unit time and pair half-energy $E=|z_1|^2$.

| Initial receiver magnitude and phase | Integrated nonlinear work | Integrated viscous loss | Net change from endpoint |
|---|---:|---:|---:|
| $r=1/2$, $\sigma=-1$ | $[7.45406,7.45426]\,10^{-7}$ | $[2.398018,2.398048]\,10^{-3}$ | $[-2.39729122,-2.39729111]\,10^{-3}$ |
| $r=1/2$, $\sigma=+1$ | $[-7.45426,-7.45406]\,10^{-7}$ | same enclosure | $[-2.39877488,-2.39877477]\,10^{-3}$ |
| $r=1/16384$, $\sigma=-1$ | $[8.9875,9.2111]\,10^{-11}$ | $[3.4861,3.6617]\,10^{-11}$ | $[5.53773,5.53777]\,10^{-11}$ |
| $r=1/16384$, $\sigma=+1$ | $[-9.2111,-8.9875]\,10^{-11}$ | same enclosure | $[-1.25734,-1.25733]\,10^{-10}$ |

The ranges are rounded outward. The queued original comparison starts at $r=1/2$, pair energy $1/4$ and signed work rate divided by $\beta$ of $-\sigma64$. Its [immutable replay](../control/receipts/7899c126c8d34f4c2b2c7dd9213e2d7e45a708b66a541def0e36f60a98f0493a.json) computes the complete projected convolution and a Duhamel enclosure on that same pair. The independent audit below gives the tighter ranges in the table. The contrast changes $r$ between experiments and holds it fixed across the two phases of each experiment.

At the initial epoch the favorable nonlinear power is $\beta Jr/2$, while the viscous power is $2\beta^2(1+J^2)r^2$. Their crossover is $r_*=J/[4\beta(1+J^2)]\simeq0.0001554224$. Choosing $1/16384<r_*$ predicts the sign at time zero. The positive-time bounds verify that the predicted gain survives the finite measurement window on the favorable phase. The total unforced kinetic energy dissipates even when this receiving pair gains.

## Independent calculation

Removing the common diffusion in $y$ by writing $z_n=e^{-\beta^2J^2t}w_n$ gives
$$
w_n'=-\beta^2 n^2w_n-i\beta J e^{-\beta^2t}(w_{n-1}+w_{n+1})/2.
$$
For $d=2^{-29}$ the heat propagator contracts on the row $\ell^1$. Bounding both shifts gives $\|w\|_1\le M=(1/2+r)/(1-\beta_+Jd)$. For a single coefficient the shift integral is at most $h=\beta_+JdM/2$; thus $|w_0-1/2|, |w_2|\le h$ and $|w_1-i\sigma r|\le h+\beta_+^2dr=d_1$. Here $\beta_\pm$ are rational bounds checked via Machin's identity. The bound for absent modes is propagated by this infinite-row estimate.

The pair nonlinear power and loss are respectively
$$
-\beta J e^{-\beta^2(2J^2+1)t}\operatorname{Re}(\overline{w_1}i(w_0+w_2)),\qquad
2\beta^2(1+J^2)e^{-2\beta^2J^2t}|w_1|^2.
$$
The signed product differs from its initial value by at most $d_1 M+2rh$. Integrating the heat factors with alternating cubic/quartic Taylor bounds gives the work and loss columns. Exchange with the newly populated $z_2$, which lies above the cutoff, has absolute integrated contribution at most $d\beta_+ J(r+d_1)h$. This is below $2.245\,10^{-12}$ in the original and $1.387\,10^{-16}$ in the contrast. Subtracting that uncertainty leaves the low-to-receiver sign resolved. The table measures a receiving pair; there can be other receiving modes in the whole upper shell.

For a separate endpoint computation the $n=1$ integrating factor exactly cancels the carrier shear decay. At $d$,
$$
z_1(d)=e^{-\beta^2(1+J^2)d}\{i(\sigma r-\beta Jd/4)+\epsilon\},\qquad
|\epsilon|\le(\beta_+Jd)^2 M/4 .
$$
This follows by integrating the bound $\lvert w_0(t)+w_2(t)-1/2\rvert\le\beta_+Jt M$. Squaring the resulting modulus bounds gives the last column independently of subtracting the two work integrals. The code checks consistency and the sign by both paths.

## Acquisition and replay

The original and independent audit each use three prescribed nonzero Fourier vectors per source plus their conjugates. The original builds twelve signed-mode entries total and calls the full projector twice. Its sensor input, physical queries and CRAM packets are all zero. Its 3,800 bytes of stdout are certificate output. Controller discovery and independent replay times are measured separately in the receipt and audit. The new polynomial bounds use three row positions and an enclosure on every other mode. No time samples from a running solver are used.

In the contrast reference producer the normalized scalar $-4\operatorname{Re}(\overline{z_1}i v_1 z_0)/r$ is obtained from the three initial coefficients, with $v_1=1/2$. It belongs to $\{-1,+1\}$. Each of two same-epoch source events emits six residues of that integer on the fixed Safe Basis and no sisters. Decoding uses the residues on this signed domain. A single phase bit is mathematically sufficient here. This is the actual contracted reference payload of twelve residue values plus event metadata. Its source digest binds the declared datum, and the epoch, operation and scale are checked on ingestion. Swapping the source events is rejected. The reference measurements are computed from known coefficients, with zero live sensor queries; their replay is not a deployment or an acquisition benchmark.

The next control populates $(2,J,0)$ with equal magnitude and opposite sign across two sources, holding the original low triad fixed. The question is whether one source-bound triad reading can determine the sum of the two signed contributions to the receiver. The registered adjacent-donor entry point tests this at the initial epoch. Extending that contrast to a populated positive-time restart or controlling summed high-mode transfer for arbitrary three-dimensional data needs additional evidence.

## Reproduce

From the branch root with PR #22 commit **8e70480ad30004b945cd57077e871f890de58fcd** mounted at **baseline/**, run

~~~sh
python3 -IB research/experiments/edge_guard.py --pr22-scripts baseline/scripts --task signed-pair
python3 -IB research/experiments/phase_pair.py research/experiments/phase_pair.json --task audit
python3 -IB research/experiments/phase_pair.py research/experiments/phase_pair.json --task contrast
python3 -IB research/experiments/phase_pair.py research/experiments/phase_pair.json --task adjacent-donor
~~~

The final three commands use only the published JSON fixture and the Python standard library.
