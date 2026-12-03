# Signed high-frequency enstrophy on a populated-band restart

The frozen datum is the negative-$b$ member of the public [PR #22 pair](https://github.com/Skyelabz210/NS-Regularity/blob/8e70480ad30004b945cd57077e871f890de58fcd/consolidated/STRETCHING_OBSERVATION.md). The matched control uses positive $b$ and identical initial modal energies. Both have $n=32$, viscosity $\nu=1$, amplitude $A=400n$ and live on the unforced unit three-torus with normalized volume. Holding these quantities fixed, the experiment compares the same physical sensor and the same physical high pass $H=1_{\{|k|>64\}}$ across origin-aligned grids of 32, 256 and 512 points per axis. The coarse grid has identically zero velocity and vorticity at its nodes by the reflection argument in PR #22.

Let $E_H=\|\nabla Hu\|_2^2/2$ and $D_*=\nu A^2(2\pi n)^4$. The physical rate is the signed high-frequency enstrophy transfer $-\langle-\Delta Hu,P((u\cdot\nabla)u)\rangle$ minus $\nu\|\Delta Hu\|_2^2$. A projection adds transport across the cutoff to stretching within the band. The JSON gives both terms separately and the net rate, each divided by $D_*$.

| Physical time | Frozen datum $E_H'/D_*$ | Matched control $E_H'/D_*$ |
|---|---|---|
| $[0,2^{-48}]$ | $[5.912,6.003]$ | $[-10.003,-9.912]$ |
| $[2^{-48},2^{-47}]$ | $[5.867,6.048]$ | $[-10.048,-9.867]$ |

## Reference calculation

Work with $u(x,t)=nU(nx,n^2t)$ and unit-scale Fourier candidate $f=400(v+bw)$ from PR #22, $b=\pm1/4$. In these coordinates $H$ keeps $|k|>2$. Of 12 candidate modes, four populate this band. At unit scale, leaving out derivative factors of $2\pi$, the nonlinear pairing is $-400^3 b/2$ and the squared Laplacian norm is $400^2(32b^2)$. Indeed $Hf=400bw$, its dimensionless Laplace weight is 8, and $\langle w,B(v,v)\rangle=1/16$ as in PR #22. Full Fourier convolution independently checks these values with 144 ordered input pairs per evaluation.

The constant candidate is reused across the two consecutive windows. Each pinned slab check uses duration $2^{-38}$ in unit time and smoothing parameter $2^{-19}$. Its output radius in $A_3$ is $1/128$ then $1/64$. The second call takes the first output radius as its initial error and rechecks the contraction and full residual. Since $\|Hf\|_2^2=5000$ and $\|H(U-f)\|_2\le\rho$, the receiving band stays populated at the restart. Unrepresented modes have unit-scale $A_3$ norm at most $\rho$. For each grid the code also reports the $A_3$ upper bound outside its strict sub-Nyquist cube, adding all excluded candidate modes to $\rho$. These are enclosures in the unit-scale variables of the certificate. The reported residual majorants have the same units as the unit-scale equation for $U$.

Here is the error bound used by the oracle. Write $V,G,L$ for the candidate's absolute Fourier sums with weights $1$, $|k|_1$, and $1_H(k)|k|_2^2$. Each coefficient is bounded by the sum of the absolute real and imaginary parts of its components. By the $A_3$ error estimate, the corresponding Euclidean coefficient sums for the error are at most $\rho$, $d=\rho/8$ and $h=4\rho/27$. Bound the projected Leray pairing by Cauchy–Schwarz on the torus, $\|P\|_{2\to2}\le1$, and $\|a\cdot\nabla b\|_2\le\|a\|_\infty\|\nabla b\|_2$. After division by $(2\pi)^4$, the absolute error on nonlinear transfer is at most $[(L+h)(V+\rho)(G+d)-LVG]/(2\pi)$, and the error on viscous loss is at most $(2L+h)h$. Divide by $400^2$ to obtain the stated normalized intervals. The program encloses $2\pi$ by the repository's Machin formula and rounds reported interval bounds outward.

## Displaced reading

At the physical site $(1/256,1/128,0)$, the candidate satisfies $4u_x/A=4b$. On the true trajectory the discrepancy is at most $4\rho/400<1/2$ throughout each window. This certifies the nearest integer $j=\pm1$ at any sampling instant in the window. The reference ingress encodes $30030j$ at the fixed primary and a same-source adjacent sister modulo 30031. The primary signatures and even the mod-4 readings agree for both signs. The sister readings 1 and 30030 distinguish the flows. The calibrated rule classifies growth or decay on this pair. A counterfactual splice of an opposite source and a same-valued stale epoch both fail the separate metadata comparison.

Each refined layout needs one physical scalar and seven residue outputs per queried epoch. The same physical query is shared by both layouts; their node indices differ. Grid 32 has no node at this site. An explicit full velocity/vorticity scan of that coarse grid would read $6\cdot32^3=196608$ components; symmetry settles its collision without enumerating them. The refined grids are observation layouts, not independent refinements of a numerical time integrator. The Fourier-enclosed reference certifies quantization from the same state and epoch. It does not constitute live or cryptographic ingress. The experiment establishes a finite-time readout for these data. It leaves the all-data multi-scale continuation estimate open.

## Reproduction

In a separate checkout of NS-Regularity at `8e70480ad30004b945cd57077e871f890de58fcd`, use its `scripts` directory as `PINNED`. The two source files used by this replay are individually SHA-256 checked before their bytes are executed. From the candidate repository root:

```sh
python3 -B "$PINNED/verify_stretching_observation.py"
python3 -IB research/experiments/pr22_windows.py --pr22-scripts "$PINNED" --task binding
python3 -IB research/experiments/pr22_windows.py --pr22-scripts "$PINNED" --task restart
```

The next experiment can use evolving Fourier candidates at a later restart and test when a one-sensor calibration ceases to separate the outcomes on independently perturbed data. All bounds and time windows above are exclusive to the frozen datum and its stated control.
