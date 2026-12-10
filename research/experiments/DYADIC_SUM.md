# Magnitude summed over dyadic receivers

On the unit torus set $s_j=(1,64j+1,1)$ and take one representative of each conjugate pair. In the normalization of the [fixed-trajectory certificate](DYADIC_TRANSFER.md), define

$$D_J(\tau)=\sum_{j=J,2J,4J,\ldots}|s_j|^2|\widehat U(s_j,\tau)|^2/400^2.$$

Throughout, $J$ is a positive power of two. The physical enstrophy factor is $32^4(2\pi)^2 400^2$, $\tau=1024t$, viscosity is one, and the compensated datum has $N=64$, $b=-1/4$. The unchanged physical restart is $[9\,2^{-44},2^{-40}]$. The sum counts disjoint pairs once. It measures their enstrophy, not total flux across the surfaces that contain them.

| Physical time | Compensated $D_2$ | Entire compensated exterior above 256, upper | Matched low-only $D_2$, upper |
|---|---:|---:|---:|
| $9\,2^{-44}$ | $[8.4351,8.7483]\,10^{-48}$ | $4.3319\,10^{-51}$ | $1.0984\,10^{-58}$ |
| $2^{-40}$ | $[8.0456,9.1266]\,10^{-47}$ | $1.5060\,10^{-50}$ | $3.9515\,10^{-58}$ |

The compensated sum gains at least $7.1707\,10^{-47}$. The two rows enclose the same trajectory including every interaction and its inherited error. On this short window the first selected pair is quantitatively dominant. No assumption about the sign of transfer at 256 enters the subtraction. [First-pair replay](../control/receipts/afb10315e19bf3b7bfdb687fcb54a59ec8d4e78d967d4e933adc08d5ca1a1e15.json)

## The cutoff-256 comparison

The individual pair $(1,257,1)$ and its neighbor $(1,261,1)$ have overlapping enclosures at both restart endpoints. In amplitude units the retained leading lower bounds are $9.2016\,10^{-50}$ and $9.1814\,10^{-49}$. The sixth-degree upper costs are $1.1337\,10^{-42}$ and $2.0132\,10^{-41}$. The degrees 7–36 budgets are approximately $8.735\,10^{-40}$ and $2.771\,10^{-38}$; the separate above-36 bounds are $1.3994\,10^{-40}$ and $4.5071\,10^{-36}$. Improving just one budget cannot recover sign through this triangle inequality. At earlier physical times $2^{-66},2^{-70},2^{-74}$ the receiving pair has positive enstrophy above its neighbor’s upper bound. The same test at $2^{-58}$ is inconclusive. These earlier controls have the same initial data and different observation times. [Cutoff-256 replay](../control/receipts/f620fb6f25aeb5c814b9cbc982daec15b44d1b134be03e7163ebdf04bbfc5729.json)

## Initial shell measurement and its scope

The matched datum replaces the four compensated shears by three low shears. The original exact displaced readout and the initial velocity, gradient and Laplacian moments match. The new reference measurement $h=\sum_{32<|k|\le64}|\widehat U_0(k)|^2$ uses both Fourier signs. Parseval gives $w_{64}/2$ for the compensated state and zero for the low-only state. The public source format specifies all base coefficients, the positive sine orientation and the weights of all low and far shears. The digest identifies that complete description. The epoch, viscosity, scale, operation, shell, time and baseline are bound to the primary and sister. This is a trusted reference producer on the published data.

The encoded integer is $X=30030\,(2N^4h)$ with calibrated domain $2N^4h\in\{0,1\}$. The immutable six primary residues collide at zero. The authentic $30031$ sister reads 30030 for the compensated case and zero for its neighbor. The pinned signed StarLift recovers the reading before division by the public scale. The checker rejects both a cross-source splice and a same-value stale event. Cost is one shell scalar, six primary residues and one sister per source. These are fixture-derived observations. There are no physical instrument samples. Each source has only the conjugate far pair in that shell, so its Wiener mass is $H=\sqrt{2h}$ and each coefficient has magnitude $H/2$. The separate support contract covers the region above 64 and the gap between the low shears and the measured shell.

## Summing the leading interaction across cutoffs

Write $B=-1/8192$ for the far signed coefficient. In the matched low-only system $B=0$. For $p=(1,1,1)$ the initial vector $v_0=(-50,50,0)$ has length below 71. The [leading derivative and its unique minimal tree](DYADIC_TRANSFER.md) give $|(v_j)_y|\le |B|\,|(v_{j-1})_y|$: indeed $|1-128c/(c^2+2)|\le1$ for $c=64j+1\ge65$. The full projected vector satisfies

$$|v_j|\le |B|\big(|v_{j-1}|+64|(v_{j-1})_y|\big)\le |B|^j(71+3200j).$$

On the minimal route, every viscous heat factor is a positive scalar bounded by one and all nested times occupy a simplex of volume $\tau^j/j!$. Put $z=2\pi|B|\tau$ and $a_j=(64j+3)(71+3200j)z^j/(400j!)$. Each minimal-route normalized pair energy is at most $a_j^2$. For all $j\ge J$ the ratio $a_{j+1}/a_j\le z(j+1)/j^2\le r_J=z(J+1)/J^2$, with the zero-signal case immediate. Thus even summing over every successive integer index bounds the dyadic subseries by $a_J^2/(1-r_J^2)$ whenever $r_J<1$. At the terminal time this gives $8.174\,10^{-93}$ from $J=4$ and $3.088\,10^{-195}$ from $J=8$. These numbers bound only the minimal-tree contributions taken on their own. Cross terms and higher-degree sources enter the full-solution calculation below.

## Full-solution summation with a measured shell

For $r>1$ let $S_r=\sum_k r^{|k|}|\widehat U_0(k)|$. The norm uses Euclidean coefficient lengths. The base has frequencies at most 3 and Wiener mass at most 708. The three low shears have frequencies at most 16 and total mass at most $3/16$. Consequently

$$S_r\le 708 r^3+(3/16)r^{16}+H r^{64}.$$

Both runs use the largest of $13/10$ and $9/5$ for which the right hand side satisfies $4S_r\sqrt{\tau_{\rm end}}<1$. The sole differing input to this selection is the decoded shell mass. Submultiplicativity of $r^{|k|}$ gives the same convolution inequality as the ordinary Wiener norm. The Leray projector has norm at most one. The heat derivative has multiplier norm $\le1/\sqrt{2e(\tau-s)}$, whose time integral is at most $\sqrt\tau$. Absolute convergence of the binary tree series therefore bounds the supremum of the weighted norm through time $\tau$ by $V=S_r/(1-4S_r\sqrt\tau)$. This weighted construction agrees with the same local mild solution by the convergent expansion.

For $K\log r>1$, $y/r^y$ decreases on $y\ge K$. Summing over all modes and then squaring the nonnegative terms bounds the normalized exterior enstrophy (one representative per conjugate pair) by $(K V/(400r^K))^2$. The code checks the sufficient rational condition $K(r-1)>r$. For the compensated datum, every selected pair after the first lies above 256. Add the entire exterior bound there to the upper endpoint of the first pair’s independently replayed exact enclosure. The first pair alone supplies the lower endpoint. For the low-only comparison the entire exterior above 128 bounds all of $D_2$. The incoming upper endpoint is subtracted from the outgoing lower endpoint. The same bound on the exterior above 256 holds uniformly up to each stated time.

## Continuation and replay

A general datum can occupy many modes in the measured shell and every unmeasured shell. For $m$ occupied modes Parseval only gives a shell Wiener mass at most $\sqrt{mh}$. A single shell reading supplies no bound for the weighted mass of all other shells. Extending this argument beyond this fixture requires a certified remainder covering those shells and propagation of an appropriate norm, or a different critical-space bound, with sufficient control through restarts. Generic smooth data need not have a finite exponential-weighted norm at time zero. This calculation supplies a local interval for the two specified inputs.

Use the fixed PR22 revision `8e70480ad30004b945cd57077e871f890de58fcd` in `baseline/`.

```sh
python3 -IB research/experiments/dyadic_transfer.py --pr22-scripts baseline/scripts --task next-cutoff
python3 -IB research/experiments/dyadic_sum.py --pr22-scripts baseline/scripts --task sum
```

The next independent ticket uses `dyadic_sum.py --pr22-scripts baseline/scripts --task carry`. It inherits the entire exponential-weighted spectrum at the populated restart and compares two certified tree sums on the same elapsed time. The geometric and Catalan bounds use identical shell observations. No finite support is reimposed at the incoming endpoint.

[Full weighted restart and accumulated signed work](WEIGHTED_RESTART.md)
