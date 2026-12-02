# Cutoff 512 and the physical time covered by restarts

The compensated trajectory and its matched low-only control use the incoming *published* norm at unit time $b=2^{-30}$. Viscosity, radius, initial source, Fourier normalization and all earlier errors follow the [populated weighted restart](WEIGHTED_RESTART.md). Physical time is $t=\tau/1024$. One full new stride is $h=7/2^{34}$ in unit time or $7/2^{44}$ in physical time. Unit cutoff 512 is physical cutoff 16384. Multiply the normalized energies, integrated losses and integrated signed works below by $32^4(2\pi)^2\,400^2$ for the physical quantities under the repository’s conventions.

| Outcome from $b$ | Compensated, $r=1.3$ | Low-only, $r=1.8$ |
|---|---:|---:|
| Incoming weighted norm, upper | 13362.962 | 13754.844 |
| One-step contraction ratio on a full stride | $>1.0789$ | $>1.1105$ |
| Quarter-stride ratio, upper | 0.539476 | 0.555297 |
| Quarter-stride terminal exterior enstrophy, upper | $1.0265\,10^{-108}$ | $2.1295\,10^{-253}$ |
| Full-stride ratios with exactly summed Catalan trees, steps $3h/4,h/4$ | $0.934400,\ 0.858952$ (upper) | $0.961802,\ 0.929021$ (upper) |
| Full-stride terminal exterior enstrophy, upper | $3.2910\,10^{-108}$ | $8.6336\,10^{-253}$ |

The quarter stride reaches physical time $71/2^{46}$. The two-substep route reaches $23/2^{44}$ on both solutions. It preserves the same outgoing full spectrum, including its positive-time high modes. For the compensated source, absolute integrated nonlinear work above 512 over the full new stride is at most $1.3185\,10^{-109}$ and the integrated viscous loss at most $1.6786\,10^{-110}$. These are upper bounds; the local sign is unresolved. [Quarter-stride replay](../control/receipts/d299c145cf19e7f99d319cd9ed770f6ed2d7e2a57c01d5f4be1a20be787a1efa.json)

## A sharp elapsed-time criterion for two norm updates

Let $S>0$ be the incoming upper bound on the weighted Wiener norm at a fixed radius. A slab of unit-time length $d>0$ has gate $x=4S\sqrt d<1$. Consider estimates which carry $S'=Sg(x)$ at every restart, with no new observation, damping credit, finer norm estimate or change of radius. The triangle and heat-kernel constants are those in the published weighted certificate. The question here is how much time these specific estimates can cover.

Use the potential $S^{-2}$. A step spends $S^{-2}(1-g(x)^{-2})$ of this potential while advancing time $x^2/(16S^2)$. Their ratio is
$$ R_g(x)=\frac{x^2}{16(1-g(x)^{-2})}. $$
For any sequence of steps, even one chosen adaptively, the sum of step lengths is at most $\sup R_g\, (S_0^{-2}-S_{\rm end}^{-2})$. Outward inflation of the carried norm preserves the upper ceiling. For the ideal update, repeating a fixed gate $x$ gives a geometric series of durations with total $R_g(x)/S_0^2$. Hence the supremum is sharp. Any strictly smaller time horizon can be reached in finitely many ideal steps by repeating a sufficiently good gate and shortening the last step. Reaching a supremum only as step count tends to infinity supplies no bounded endpoint norm there.

* **Previously implemented estimate.** $g_c(x)=1+x/[4(1-x)]$. Then $R_c=x(4-3x)^2/[16(8-7x)]\le1/16$, because $8-7x-x(4-3x)^2=(1-x)((3x-5/2)^2+7/4)$. The ratio tends to $1/16$ as $x\uparrow1$. Thus its total time ceiling is $1/(16S_0^2)$, exactly the supremum for a single step. Subdivision cannot extend it.
* **Exactly summed Catalan estimate.** The absolute tree series is bounded by $S\sum_{j\ge0}\mathrm{Cat}_j(x/4)^j=2S/(1+\sqrt{1-x})$. This follows from the binary-tree recurrence for the generating function $C=1+(x/4)C^2$ with $C(0)=1$. Writing $z=\sqrt{1-x}$ gives $R_e=(1-z)(1+z)^2/[4(3+z)]$. The sign of its derivative is the sign of $-2(1+z)(z^2+4z-1)$. Its maximum occurs at $z=\sqrt5-2$. For $\varphi=(1+\sqrt5)/2$ it equals $\varphi^{-5}=(5\sqrt5-11)/2$. The optimal total unit-time supremum is therefore $\varphi^{-5}/S_0^2$. In the executable, square roots and norm updates are rounded outwards using integers. The successful finite steps meet the strict inequalities after rounding.

On the compensated source, starting with the issued bound at $b$, the former physical-time ceiling is $3.4181\,10^{-13}$ or less. One requested stride lasts $3.9790\,10^{-13}$ rounded down, and lies below the exact-Catalan physical supremum $4.9312\,10^{-13}$ rounded down. The low-only ceilings are approximately $3.2260\,10^{-13}$ and $4.6543\,10^{-13}$. For both sources one full stride is feasible under the second rule, while two full strides exceed its best possible remaining coverage from the same issued bound.

A separate countercheck fixes $x=3/4$ for every step of the first rule. The norm multiplier is $7/4$, hence every strict step gate passes for ever, while the total added unit time is only $(9/256)/(1-(4/7)^2)/S_0^2$. In contrast, a known exact decaying periodic shear can recertify its true norm below its initial value at each restart, allowing a fixed successful stride to repeat indefinitely. This last statement uses that shear’s heat dynamics. The ceilings above diagnose an estimator which carries only its scalar upper bound. They impose no finite lifetime on the Navier–Stokes solution.

## Signed accounting for any changes of cutoff

For cutoff $K$, $E_K(t)$ denotes enstrophy strictly above $K$, summed once per conjugate pair. On slab $i$, $W_i$ is signed nonlinear work and $L_i\ge0$ integrated viscous dissipation, with $E_{K_i}(t_{i+1})-E_{K_i}(t_i)=W_i-L_i$. For any finite schedule, including downward switches and repeated cutoffs,
$$
\sum_{i=0}^{m-1} W_i
= E_{K_{m-1}}(t_m)-E_{K_0}(t_0)
+\sum_{i=1}^{m-1}\operatorname{sgn}(K_i-K_{i-1})
 E_{(\min(K_{i-1},K_i),\,\max(K_{i-1},K_i)]}(t_i)
+\sum_{i=0}^{m-1} L_i.
$$
Each interface term equals $E_{K_{i-1}}(t_i)-E_{K_i}(t_i)$. An upward switch contributes a positive shell term; a downward switch subtracts it. Fixed-cutoff subdivision contributes zero. Viscosity subtracts in the evolution identity and adds when recovering work.

On the actual $128\to256\to512$ schedule the initial exterior is empty. At physical time $9/2^{44}$ the first annulus has certified mass at least $8.4351\,10^{-48}$ for the compensated flow. At $2^{-40}$ the next annulus $(256,512]$ has mass in $[0,3.3510\,10^{-51}]$. The original modulus-30031 sister is preserved exactly. A distinct, source- and epoch-bound threshold event for the second annulus at $10^{-50}$ reads zero for both sources. This certifies an upper threshold while allowing positive mass below it. The earlier event cannot be substituted for the new event. Removing the sister leaves the bit undetermined, and even the two equal-valued new sisters reject on a cross-source splice. All input measurements here are Fourier reference events, with the complement and uncertainty paid analytically.

At the full-stride endpoint, accumulated signed work over the three exteriors has interval $[8.4351\,10^{-48},3.6686\,10^{-25}]$ on the compensated flow (outward bounds). The broad upper endpoint is inherited mostly from the first slab. Positivity of this accumulated quantity does not settle the sign on the exterior above 512 during the third slab or the sign at a single dyadic receiver.

The independent sign control uses two superposed parallel shears at radii 192 and 384 with unit initial enstrophy each. Advection vanishes identically. In units of the first mode's enstrophy half-life the two coefficients for enstrophy decay per elapsed unit are $1/2$ and $1/16$. For cutoffs $128,256,512,128$ on four equal slabs the shell corrections are $1/2,1/256,-513/4096$. The accumulated nonlinear work at every prefix is exactly zero. Omitting all switches would give $-1551/4096$ at the end.

## Continuation scope and replay

The elapsed-time gate and the signed-work gate apply independently. A continuation argument must cover its entire claimed physical interval and uniformly control a continuation norm there. Changing weights requires an incoming bound at the new radius and accounting for the corresponding exterior decay. The present fixed-radius test covers the stated time on the two pinned inputs. It supplies no time-covering estimate for arbitrary 3D data.

With the pinned PR22 revision **8e70480ad30004b945cd57077e871f890de58fcd** mounted as the baseline, run

~~~sh
python3 -IB research/experiments/restart_work.py --pr22-scripts baseline/scripts --task third-slab
python3 -IB research/experiments/restart_coverage.py --pr22-scripts baseline/scripts --task reblock
~~~

The next ticket uses the same script with **--task refresh**. It combines an independently propagated full unweighted norm at $b$ with the inherited weighted norm, using Hölder interpolation. It asks whether the price of a smaller radius still allows useful exterior bounds when covering two complete strides from $b$. No fresh compact support at $b$ is assumed.

[Independent unweighted endpoint bounds and repeated radius spending](UNWEIGHTED_ENDPOINT.md)
