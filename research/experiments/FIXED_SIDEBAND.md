# Sideband work and a second transfer on one trajectory

## Work versus viscous loss

The [signed-budget receipt](../control/receipts/687dc7d851b3aa9e995683c1583d47d45d8211c07fa9c39aee751d052143d66c.json) uses the identical windows and terminal bounds as the [finite-time experiment](SIDEBAND_WINDOW.md). All five frequencies and both PR22 phases pass. For the conjugate Fourier pair at $k$, write $E_k=|k|^2|\widehat U(k)|^2/A^2$ with $A=400$, $\beta=2\pi$ and viscosity one. If $F_k$ denotes the full signed nonlinear term in $\partial_\tau\widehat U(k)=-\beta^2|k|^2\widehat U(k)+F_k$, its normalized budget is
$$
\Delta E_k = W_k-D_k,\quad W_k=\int\frac{2|k|^2}{A^2}\operatorname{Re}\langle\widehat U(k),F_k\rangle\,d\tau,\quad
D_k=\int 2\beta^2|k|^2 E_k\,d\tau.
$$
Physical time is $t=\tau/32^2$. The **physical integrated** work, loss and enstrophy change are the normalized quantities multiplied by the same $32^4(2\pi)^2\,400^2$. Rates use an additional $32^2$ factor. All bounds below are integrated quantities or endpoint energies in this normalization.

On each original interval the signed work exceeds the loss. The receipt bounds the loss by integrating the energy envelope on 16 panels, and obtains work from loss plus terminal enstrophy. Its outward endpoints reconcile exactly. For the neighboring mode $(1,N+5,1)$ the quadratic forcing vanishes, and all higher terms are paid. Since the neighbor starts empty, its integrated signed work is between zero and its energy upper bound times $1+2\beta^2|k|^2 T$. The target's lower work exceeds that upper bound on every certified window.

A second calculation directly integrates the full projected nonlinear forcing on the fixed $N=64,b=-1/4$ trajectory. Set $T=2^{-32}$ in unit time. On $[0,T]$ the target is $q=(1,65,1)$ and the neighbor is $(1,69,1)$. The figures are rounded outwards.

| Quantity on the first window | Target | Neighbor |
|---|---:|---:|
| Signed nonlinear work, direct calculation (with nonnegative neighbor lower bound from balance) | $[7.9039,9.3422]\,10^{-21}$ | $[0,1.157\,10^{-39}]$ |
| Viscous loss | $[1.4814,3.1319]\,10^{-25}$ | $[0,7.894\,10^{-44}]$ |
| Target endpoint energy after intersecting both budget calculations | $[7.9036,9.3421]\,10^{-21}$ | |

## A second interaction after the first window

Keep this exact initial field. Write $p=(1,1,1)$ for the original base mode and $f=(0,64,0)$ for the original far shear. The first receiver is $q=p+f$. The second is $r=p+q=(2,66,2)$, and its neighboring control is $r_c=(2,70,2)$. The code enumerates the complete compensated initial support. No initial pair sums to $r$ or $r_c$. The only triple summing to $r$ is the multiset $\{p,p,f\}$. None reaches $r_c$. The self-interaction at $2p$ vanishes by solenoidality. Thus the entire first nonzero forcing at $r$ goes through $q$. At positive time the other interactions are included in the error budget.

The window is $[T,9T/4]$ on the **same evolving solution**. In physical time this is $[2^{-42},9\,2^{-44}]$. Both receivers are already populated at its start. The paired second-mode enstrophy is in $[4.8625,4.8887]\,10^{-32}$ at the restart and $[1.2224,1.2769]\,10^{-30}$ at the new endpoint. Consequently the integrated net gain is at least $1.1735\,10^{-30}$. The neighboring control stays below $1.045\,10^{-34}$ throughout. The enclosures at both endpoints are propagated from the same initial data, including the entire elapsed-time remainder.

The ordered pair $(p,q)$ and its reverse contribute signed work in $[1.1038,1.3003]\,10^{-30}$ to the conjugate pair $\pm r$. All other root interactions together contribute at most $5.472\,10^{-33}$ in absolute work on this interval. This identifies a two-step interaction at these specific wavevectors. The increments need not have the same instantaneous sign at all intermediate times. No residue sensor or missing Fourier measurement supplies the fine-tail estimate.

## Checked bounds

Use imaginary Fourier vectors $i a$ and $i b$ for the two initial inputs $p,f$. For wavevectors $k,l$ define
$$
B(k,a;l,b)=P_{k+l}[(a\cdot l)b+(b\cdot k)a].
$$
Take $y=B(p,a;f,b)$ and $z=B(p,a;q,y)$. Their directions include the sign of the nonlinear term in the velocity equation. The degree-two target is $i\beta y J_2$ with $J_2$ the heat integral in the first-window derivation. The cubic receiver is $i\beta^2 z J_3$, with
$$
J_3(\tau)=\int_{0<s<v<\tau}\!
e^{-\beta^2[|r|^2(\tau-v)+(|q|^2+3)(v-s)+(N^2+6)s]}\,ds\,dv .
$$
All terms have one vector direction. The heat integral is bounded above by $\tau^2/2$ and below by $\tau^2(1-\beta_+^2 h\tau)_+/2$, where $h$ is the largest of the three displayed squared-frequency factors. Both projections are rational. As an additional local check, differentiating the full convolution for two rational low-shear replacements reproduced $z$ and zero at $r_c$. The full-support routing argument makes the derivatives independent of those low amplitudes.

For degrees through six the checker carries bounds at individual wavevectors. Let $G=8192$. The integer $C_1(k)$ bounds $G|\widehat U_0(k)|$, with upward-rounded exact square roots for the shear amplitudes. Recursively compute
$$
C_m(k)=\left\lceil\frac{7\lceil |k|\rceil}{m-1}
\sum_{j=1}^{m-1}\sum_l C_j(l)C_{m-j}(k-l)\right\rceil .
$$
Heat contraction, $\beta<7$, and the norm-one Leray projector show that $C_m(k)\tau^{m-1}/G^m$ bounds the degree-$m$ amplitude. Without the root time integral the force bound is $(m-1)C_m(k)\tau^{m-2}/G^m$. These bounds are absolute sums and also apply to any subset of root interactions. The code evaluates the complete low-degree convolution or an equivalent memoized sum, without cutting off reachable support.

For $7\le m\le L$, use the [Wiener tree bounds](SIDEBAND_WINDOW.md#paying-every-later-interaction) with $S=710$, $H=N^{-2}$ and $x=4S\sqrt\tau<1$. For the forcing, replace the root heat integration by the multiplier $7\lceil |k|\rceil$ at the requested wavevector. Explicitly its degree-$m$ bound is
$$
7\lceil|k|\rceil\,c_{m-1}S
\left[S(Sb_{16})^{m-2}+mH(Sb_N)^{m-2}\right],
\qquad b_K=\min(\sqrt\tau,7mK\tau).
$$
Above $L$ sum the full geometric majorant. The amplitude tail is at most $x^L [S/(1-x)+H(L+1-Lx)/(1-x)^2]$; the corresponding forcing tail uses $7\lceil|k|\rceil\,4S x^{L-1}$ times the same bracket. Thus the many unobserved modes and all later interactions are charged explicitly. At $L=12$ the second endpoint amplitude remainder bound was $4.322\,10^{-12}$ while the cubic lower amplitude bound was $6.7680\,10^{-15}$. At $L=24$ the remainder is below $7.336\,10^{-17}$ at that same endpoint. The failed comparison is preserved in the output.

For direct work integration on a panel $[u,v]$, let $R_U,R_F$ be the relevant higher-degree bounds at $v$. If $U_*,F_*$ denote the leading terms, the absolute error on the real pairing is at most $R_U|F_*|+(|U_*|+R_U)R_F$, using upper envelopes. The aligned leading terms use the positive lower heat factor at $v$ and time powers at $u$. The first target has quadratic leading velocity and quadratic forcing; the second has cubic leading velocity and cubic forcing. For the signed $(p,q)$ channel all cubic forcing at $r$ is in that channel. Restricting the remaining absolute root sum to its complement therefore costs at most $R_F$. Multiplying by the full velocity envelope and integrating bounds the other channels. All panels are rational in square-root time, and displayed rational bounds round outwards. This calculation uses neither a reset at $T$ nor an assumption of a vanishing tail.

## Replay and next independent window

With the pinned PR22 scripts at `baseline/scripts`:

```sh
python3 -IB research/experiments/sideband_window.py --pr22-scripts baseline/scripts --task budget
python3 -IB research/experiments/fixed_sideband.py --pr22-scripts baseline/scripts --task relay
```

The next ticket runs `--task populated` on $[9T/4,4T]$. It asks whether the named channel still dominates the complement and whether the same receiver again gains enstrophy after an already populated restart, retaining both remainder policies. A finite sequence of such intervals leaves arbitrary restarts and general smooth data open.

The [populated restart and strict dyadic transfer](DYADIC_TRANSFER.md) give the follow-up loss budget and the first finite-time crossing of the next cutoff.
