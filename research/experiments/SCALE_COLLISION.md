# A signed band reading and the unresolved tail

## The matched radius control

On the two fixed PR22 trajectories, both affine-origin runs use the same physical windows, residual, initial state, whole-tube carry, sensor and Fourier oracle. Only the upward rounding lattice changes. Through 32 windows per solution, the residual upper bounds, predictor drift, signed readings and decisions match in all 64 pairs. Every radius decreases with finer rounding. Both runs reach physical time $2^{-43}$. [Coarse receipt](../control/receipts/dec9c80b848c1dd2086ae1b3e8ef9c73a2583102ca6b82912d1b7f1823c87422.json) · [Fine receipt](../control/receipts/7b33a4aa1b58daf07d67a1308b7be4eef7a89e00d8ecad2525b93fdd7057900f.json)

| Window 32 | Coarse $A_3$ radius | Fine $A_3$ radius | Fine normalized $E'_{>64}/D_*$ |
|---|---:|---:|---:|
| Target, $b=-1/4$ | $25413/262144$ | $14538421/549755813888$ | [5.954, 5.962] |
| Control, $b=+1/4$ | $25413/262144$ | $2121053/68719476736$ | [−9.962, −9.953] |

Let $V_j$ be the candidate majorant, $R_j$ its residual, $\delta=2^{-38}$ the unit slab time, $a=2^{-19}$, and $B=512$. On an accepted whole-tube chain the implemented radius selection is

$$
g_j=(1-a(2V_j+B))^{-1},\qquad
\rho_j=g_j\rho_{j-1}+g_j\delta R_j+\epsilon_j,\qquad 0\le\epsilon_j<2^{-b_{\rm bits}}.
$$

Later steps multiply each rounding increment by the product of their $g_j>1$. Both runs have identical $g_j$ and $R_j$. Starting at zero and deleting the nonnegative $\epsilon_j$ gives a common arithmetic value at most the fine radius. Hence at window 32 at least **99.972%** of the coarse target radius and **99.968%** of the coarse control radius comes from accumulated rounding in this selector. The lower bounds use $1-\rho_{\rm fine}/\rho_{\rm coarse}$. Every actual certificate pays its full prior error. The true solution error is unknown.

Above the polynomial support on slab $j$, the [tail estimate](HORIZON_MOMENTS.md#separating-predictor-error-from-the-frequency-tail) has coefficients $C_j=\rho_j(500+d_j)(400+d_j)/(2\pi\,400^2)$ for absolute nonlinear transfer and $B_j=\rho_j^2/400^2$ for viscous loss, with $d_j=(\rho_j+\text{predictor drift})/8$. The propagated tube radius enters both coefficients. A finer lattice reduces the certified coefficients while the physical trajectory stays fixed.

## A continuation premise on one solution

Fix one smooth unforced periodic datum, viscosity $\nu>0$, a physical unit of wavenumber, and a finite putative terminal time $T$. On this solution write $H_L=1_{\{|k|>L\}}$, $E_L=\|\nabla H_Lu\|_2^2/2$, and

$$
E_L'={\cal T}_L-{\cal D}_L,\quad
{\cal T}_L=-\langle-\Delta H_Lu,\mathbb P((u\cdot\nabla)u)\rangle,\quad
{\cal D}_L=\nu\|\Delta H_Lu\|_2^2 .
$$

A sufficient premise is that for one fixed physical $L_0$, the integral of $(E'_{L_0})_+$ up to $T$ is finite. High-pass enstrophy is bounded by its initial value plus that integral. Low-frequency enstrophy is bounded by $(2\pi L_0)^2\|u(0)\|_2^2/2$ by the energy inequality. The full $H^1$ norm thus stays bounded through $T$, giving strong continuation by periodic local $H^1$ theory. An all-data proof would have to derive control up to each possible terminal time from admissible inputs. [Tao, periodic regularity and a priori bounds](https://arxiv.org/abs/0710.1604)

One stronger sufficient premise uses $L=nK$, $n=32$, and fixed normalization $D_*=\nu(400n)^2(2\pi n)^4$. Suppose consecutive physical intervals $I_j$ cover $[0,T)$ on the same trajectory with paid endpoints. For one common finite $K_0$ and every $K\ge K_0$, require $({\cal T}_{nK}-{\cal D}_{nK})_+/D_*\le C_j/(1+K)$ on $I_j$ and $\sum_j |I_j| C_j<\infty$. Integrating at $K_0$ gives the preceding criterion. The integral also controls the positive rate contribution uniformly as the cutoff increases. The implemented absolute-transfer bound implies this inequality on its admitted bands. If the candidate support grows past $K_0$ on restart, its resolved contribution above $K_0$ must also be bounded. Coverage and summability for general solutions remain open.

## Exact collision at a single restart

Start with the unit-scale PR22 field $f=400(v+bw)$, separately on either phase $b=\pm1/4$. Add the shear
$$
s(y)=e_z\sum_k\sqrt{w_k}\sin(2\pi k y).
$$
It is a smooth real divergence-free trigonometric polynomial. Use reference frequencies $k_i=8,12,16$ with $w_i=1/1024$. For any integer $N\ge64$, add $w_N=N^{-4}$. Write $L_i$ for the degree-two Lagrange cardinal polynomial at the nodes $k_i^2$ and replace $w_i$ by $1/1024-N^{-4}L_i(N^2)$. Since $|L_i(N^2)|/N^4\le1/\prod_{j\ne i}|k_i^2-k_j^2|<1/1024$, all the new weights are positive. Interpolation of $1,x,x^2$ preserves $\sum w_k,\sum k^2w_k,\sum k^4w_k$ exactly. The program uses the squared amplitudes directly.

The PR22 base has no pure $y$ wavevector, and its modes have $|k_y|\le1$. Two base modes cannot sum to a shear mode, and the difference of two shear modes cannot be a base mode. Thus all mixed triads vanish in the high-pass pairing. Pure shear has zero self-advection. Kinetic energy, total enstrophy, and both terms of the signed rate above physical 64 are identical across this family for each fixed $b$. The normalized net rate is $(-400b/2)/(2\pi)-2560353/1280000$. It is strictly positive on the target phase and strictly negative on the control phase. The reference for each comparison includes the three fixed shears.

The added shear has zero $x$ component. Each field gives the same numeric displaced reading as its reference, with its own source and instant binding. The six primary values are zero. The adjacent sister reads 1 for the growth phase and 30030 for the decay phase. The test rejects a same-value wrong-source splice. The collision concerns the numeric measurements; provenance authenticates the event that supplied them.

At unit cutoff $K=N/2$ the reference has zero tail. The compensated field has one far sine wave of amplitude $N^{-2}$, exactly zero nonlinear tail pairing, and normalized viscous loss $N^4 w_N/(2\cdot400^2)=1/320000$. Its contribution to the weighted $A_3$ norm is $(1+N)^3/N^2$, which diverges. No finite function of this fixed instantaneous observation tuple bounds the full $A_3$ norm over smooth data. Neither can the tuple give a viscous tail envelope $F(O)/(1+K)^2$ for all cutoffs, even when both terms of the observed high-pass rate are supplied separately. A predictor of fixed support must charge the far wave to its error budget; including that mode changes the cutoff where the tail-only estimate applies.

The additional far mode dissipates at this instant. The collision leaves open a bound on positive production or a time-integrated estimate along a single solution. The analytic calculation applies to every integer $N\ge64$. The executable checks $64,128,256,1024$ on both phases, enumerates mixed triads, checks moments and source binding, and detects an uncompensated added mode. These calculations are instantaneous for the mixed data.

## Reproduction

Mount a separate baseline checkout at PR22 commit `8e70480ad30004b945cd57077e871f890de58fcd` as `baseline/`. Run

```sh
python3 -IB research/experiments/scale_collision.py --pr22-scripts baseline/scripts --task collision
```

The isolated-shear control uses `--task heat`. Its amplitude at unit time $\tau$ is $N^{-2}\exp(-(2\pi)^2N^2\tau)$. Its normalized viscous loss starts at $1/320000$, and its integral to infinity in unit time is
$$
\frac{1}{320000\cdot2(2\pi)^2 N^2}.
$$
Integration in physical time introduces the factor $1/32^2$. The replay encloses the integral on the same one-window duration and checks six frequencies through $2^{20}$. This proves that fixed instantaneous loss in the isolated shear can cost an arbitrarily small total amount. The mixed PR22 field includes advection and requires a separate calculation. [Instantaneous collision receipt](../control/receipts/06f076b0ea862c53b8f63af81305e2c86124f9c7128e450abd057a288a985721.json) · [Heat integral receipt](../control/receipts/b38bbf986dfc1d5f63cf664b95207f0611f50d928938b62f1c016fd2e947f802.json)

The next ticket tests the first interaction with the PR22 background. At the initially empty unit mode $q=(1,N+1,1)$, only the ordered pair of the base mode $(1,1,1)$ and the far shear $(0,N,0)$, and its reverse, can contribute to the first velocity derivative. The program checks this against the entire compensated support before evaluating the full rational Fourier convolution. It compares the initial second derivative of the conjugate pair's unit enstrophy, divided by $(2\pi)^4 400^2$, with the exact Leray-projected formula. The empty mode $(1,N+5,1)$ is a matched zero control. Elapsed-time transfer on a viscous window remains a further question.

```sh
python3 -IB research/experiments/scale_collision.py --pr22-scripts baseline/scripts --task sideband
```

The [finite-time sideband experiment](SIDEBAND_WINDOW.md) pays the nonlinear remainder on the same compensated data with a matched empty-mode control.
