# Restarting the populated spectrum and accounting for moving cutoffs

For the compensated trajectory, the entire Fourier spectrum above unit radius 256 has normalized enstrophy at most $3.3510\,10^{-51}$ throughout the restart. Integrated nonlinear work in that entire exterior has absolute value at most $5.8695\,10^{-53}$. The sign there remains unresolved. On the same restart the selected dyadic family starting at $(1,129,1)$ receives positive signed nonlinear work in $[7.1707,8.2880]\,10^{-47}$.

Both estimates use the [same fixed solution, normalization, and earlier endpoints](DYADIC_SUM.md). Set $\beta=2\pi$, $n=32$, $A=400$, viscosity one, $\tau=n^2t$, $a=9\,2^{-34}$ and $b=2^{-30}$ in unit time. The physical restart is $[9\,2^{-44},2^{-40}]$. Physical Fourier index is $nk$. Each normalized conjugate-pair enstrophy is $|k|^2|\widehat U(k)|^2/A^2$, using half the squared vorticity norm and normalized torus volume. Multiply normalized enstrophy, integrated nonlinear work and integrated viscous loss by $n^4\beta^2 A^2$. Thus the compensated exterior above physical index radius 8192 has physical enstrophy below $2.2195\,10^{-38}$ throughout the restart.

## Carried spectrum

For $r>1$ write $\|U\|_r=\sum_k r^{|k|}|\widehat U(k)|$. With incoming upper bound $S$, root time $d=\sqrt{\Delta\tau}$ and $x=4Sd<1$, the full binary-tree majorant is at most
$$C(S,d)=S\bigl(1+x/[4(1-x)]\bigr).$$
Indeed $\mathrm{Cat}_j\le4^{j-1}$ for $j\ge1$. The heat derivative bilinear bound and radius choice are derived in the preceding experiment. Use $V_a=C(S_0,\sqrt a)$ at the actual switch and $V_b=C(V_a,\sqrt{b-a})$ on the next slab. The calculation passes outward-rounded inherited bounds through both stages. This accounts for the nonlinear difference from the initial heat evolution and for all populated higher modes.

| Source | $r$ | $V_a$ upper | Nonlinear difference at $a$, upper | Restart ratio, upper | $V_b$ upper | Normalized exterior supremum on restart |
|---|---:|---:|---:|---:|---:|---:|
| Compensated | 1.3 | 8564.154 | 2209.740 | 0.691487 | 13362.962 | $3.3510\,10^{-51}$ above 256 |
| Matched low-only | 1.8 | 8677.517 | 2271.469 | 0.700640 | 13754.844 | $8.6587\,10^{-59}$ above 128 |

As a negative control substitute $G=S_0/(1-4S_0\sqrt a)$ at the same switch. The exact rational test $16(b-a)G^2<1$ fails for both sources. The corresponding ratios exceed 1.2267 and 1.2508. This identifies a loss in the geometric estimate; the sharpened enclosure succeeds on both identical physical paths. [Independent carry receipt](../control/receipts/a6dff98b5061b9dd3ad029807272d0722de98663e500b5ac6a42886d22c5400b.json)

There is also a separately propagated upper bound for the actual incoming tail. If initial frequencies are at most $L$, at least $J+1$ leaves with $J=\lfloor256/L\rfloor$ are necessary to reach strictly past 256. At the incoming time this gives
$$\|P_{>256} U(a)\|_r\le S_0 x_a^J/[4(1-x_a)],\qquad x_a=4S_0\sqrt a.$$
At weight $s=6/5$ multiply by $(s/r)^{256}$. For the compensated input this bounds the actual weighted tail at $a$ by $5.4889\,10^{-7}$. A counterfactual restart which drops that tail can differ from the actual flow, in the same weaker norm, by at most $5.7668\,10^{-6}$ over the slab. To see this, telescope the multilinear initial leaves of each tree. At degree $m$ there are $m$ choices for the changed leaf, and all other leaves are bounded by $V_a$. Sum the resulting series to obtain the inherited tail bound divided by $(1-4V_a\sqrt{b-a})^2$. The work certificates use the full incoming solution.

## Signed work and the switch correction

Let $E_K$ sum enstrophy over one representative per conjugate pair strictly above $K$; let $W_i$ and $L_i\ge0$ be its integrated signed nonlinear work and viscous loss on $[\tau_i,\tau_{i+1}]$ at fixed cutoff $K_i$. With a nondecreasing sequence of cutoffs the exact finite-sum identity is
$$
\sum_{i=0}^{m-1} W_i = E_{K_{m-1}}(\tau_m)-E_{K_0}(\tau_0)
 +\sum_{i=1}^{m-1} E_{(K_{i-1},K_i]}(\tau_i)+\sum_{i=0}^{m-1}L_i .
$$
The annulus terms arise by telescoping the fixed-cutoff energy identities. A separate exact viscous shear at radius 192 has zero nonlinear work. Normalize its initial enstrophy to one and switch from 128 to 256 at its half-life. The annular enstrophy and integrated loss are each $1/2$; omitting the annulus gives the spurious answer $-1/2$. This algebraic control uses its own half-life.

For a slab of unit duration $h_i$ with uniform weighted bound $V_i$ and radius $r_i$, put $F_i=(K_i V_i/(A r_i^{K_i}))^2$. If $2 K_i\log r_i>4$, the following upper bounds pay for the full exterior:
$$ E_{K_i}\le F_i,\quad L_i\le 2\beta^2 h_i K_i^2 F_i,\quad
 \int_i|\dot W_i|\,d\tau\le 2\beta h_i K_i V_i F_i. $$
Here $\dot W_i$ denotes the instantaneous signed nonlinear contribution. For each $k$, the projected force is bounded by $\beta |k|\sum_\ell |\widehat U(\ell)||\widehat U(k-\ell)|$. Weighting this convolution by $r_i^{|k|}$ costs at most $V_i^2$. Pairing with the weighted velocity and summing costs at most $V_i^3$. The multipliers $y^p/r_i^{2y}$ decrease for $y\ge K_i$ and $p\le4$ under the stated condition. This proves the work and loss bounds independently of the sign or the number of populated modes.

Apply the identity at cutoff 128 on $[0,a]$ and cutoff 256 on $[a,b]$. Above 128 the initial spectrum is empty. The first resolved dyadic pair lies strictly inside the switch annulus. It alone supplies the lower bound $8.4351\,10^{-48}$ for accumulated signed work on the compensated trajectory. For the matched low-only trajectory the full accumulated signed work is in $[0,2.5199\,10^{-61}]$. The compensated work upper bound is $3.6686\,10^{-25}$ and leaves substantial uncertainty. Positivity of the accumulated budget does not establish positivity of the second slab’s exterior work. For the selected family on $[a,b]$, add its viscous loss to its previously enclosed enstrophy change. The loss is at most $4.8866\,10^{-50}$: use the first pair’s increasing upper envelope through $b$ and the full exterior loss above 256 for the remaining pairs.

## What the sister measures at the populated switch

At $a$ use the normalized full annulus observable $H=E_{(128,256]}(a)$. The reference encoder issues $X=30030\,\mathbf1_{H>10^{-48}}$ only if the analytic interval lies entirely on one side of the cut. Its tag includes the original state digest, fixed PR22 baseline, viscosity, physical scale, time, annulus and normalization/threshold. The compensated first-pair lower bound certifies the positive event. The control's complete exterior upper bound certifies the zero event. The primary residues coincide; the same-source modulus-30031 sisters are 30030 and zero. Both controls are also enclosed independently at $b$, which supplies a stale event with the same value. Wrong-source and stale-event splices reject. Removing the sister yields an undetermined bit.

Together with the certified empty initial exterior and the balance identity, the positive bit alone certifies accumulated work above $10^{-48}$. The sharper quoted lower bound uses the full pair enclosure. Subtracting the threshold from the incoming upper bound above 128 gives a valid complement budget; the directly propagated exterior bound above 256 is tighter for both inputs. The source is a Fourier reference with certified errors. There is no independent physical instrument or general-purpose observation of an arbitrary flow.

## Conditions for extending the calculation

For consecutive slabs of the **same solution**, carry valid incoming bounds at the chosen weights, including any radius-change and reconstruction errors. A sufficient direct work condition is
$$ \sum_i h_i K_i^3 V_i^3 r_i^{-2K_i}<\infty.$$
This bounds accumulated absolute work along those cutoffs. The alternative signed identity above requires accounting explicitly for the switch annuli and the integrated viscous loss. Uniform boundedness of the partial signed sums is equivalent to boundedness of the final exterior term together with the cumulative nonnegative shell and loss terms, for fixed initial exterior. Neither condition forces the time steps to cover an arbitrary finite horizon. That coverage must be proved.

For regularity one also needs control of the low side of a moving cutoff. For example on a finite horizon, let $E_0$ bound the normalized kinetic energy in pair units without derivatives. Then full normalized enstrophy on each slab is at most $K_i^2 E_0+F_i$. Finiteness of $\sum_i h_i(K_i^2 E_0+F_i)^2$ on a covering family would suffice for continuation: the usual enstrophy inequality $\dot Z\le C_\nu Z^3$ bounds $\log(1+Z)$ by an initial constant plus $C_\nu\int Z^2$, so the $H^1$ norm stays bounded. For the inequality, bound the convection pairing by $\|u\|_6\|\nabla u\|_3\|\Delta u\|_2$, interpolate, and absorb part of the viscous term. These are conditional scale/time criteria. The finite reference run supplies no such covering sequence for arbitrary smooth data.

Use PR22 commit `8e70480ad30004b945cd57077e871f890de58fcd` as `baseline/`. The two replay entry points are

~~~sh
python3 -IB research/experiments/dyadic_sum.py --pr22-scripts baseline/scripts --task carry
python3 -IB research/experiments/restart_work.py --pr22-scripts baseline/scripts --task balance
~~~

The next ticket uses `restart_work.py --pr22-scripts baseline/scripts --task third-slab`. It advances from $b$ at cutoff 512, compares a full elapsed step with a quarter step, and includes the second switch annulus $(256,512]$ with its certified uncertainty.

[Cutoff 512, full-stride coverage and signed switches](RESTART_COVERAGE.md)
