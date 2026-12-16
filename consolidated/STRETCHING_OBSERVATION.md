# Can the grid see when vortex stretching beats viscosity?

On the unforced unit periodic three-torus, consider the observable

$$
E'(u)=\int_{\mathbb T^3}\omega\cdot(\omega\cdot\nabla)u\,dx
       -\nu\|\nabla\omega\|_2^2,\qquad E=\tfrac12\|\omega\|_2^2,\quad\omega=\nabla\times u.
$$

For any finite collection of origin-aligned uniform grids there are two smooth, divergence-free initial fields at the same viscosity whose **entire sampled velocity and vorticity histories agree** on their common smooth lifespan. Their continuum enstrophy rates have opposite signs on an explicit initial interval. A single displaced sample identifies the branch at the initial epoch. This provides a test for a CRAM implementation that uses grid samples to make a decision about stretching. [Exact-observation criterion](https://github.com/Skyelabz210/Theory-of-the-One/blob/0e31e6e9a0acaeff006f8d625533dc5931967dbc/formal/universal/ExactObservation.lean)

## Data and sampling

Let $n$ be a positive common multiple of the grid sizes. Use the angles $(X,Y,Z)=2\pi n(x,y,z)$. Define

$$
\begin{aligned}
v&=(\sin X\cos Y\cos Z,-\cos X\sin Y\cos Z,0),\\
w&=(\sin(2X)\cos(2Z),0,-\cos(2X)\sin(2Z)),\\
u_b(0)&=A(v+bw),\qquad b=\pm1/4,\quad A=400\nu n .
\end{aligned}
$$

Both fields are divergence free and have zero mean. Translation by $1/n$ in each coordinate preserves each field. Under every single-coordinate reflection $R$, velocity obeys $u(Rx)=Ru(x)$. Both symmetries persist by equivariance of the equations and uniqueness on the smooth lifespan. Every node of each chosen grid translates to the origin. At the origin each velocity component changes sign under its own reflection. Vorticity transforms as $\omega(Rx)=\det(R)R\omega(x)$, so each vorticity component changes sign under a reflection in another coordinate. All six components thus vanish at every node for both solutions, including at later times. Repeated samples, exact modular arithmetic and finite differences of these same samples give identical inputs for the two branches.

## Continuum balance

The two packets have dimensionless squared frequencies 3 and 8 and normalized squared norms $1/4$ and $1/2$. Write $B(a,b)=P((a\cdot\nabla)b)$ and use angle derivatives temporarily. Then $\langle w,B(v,v)\rangle=1/16$, obtained from $((v\cdot\nabla)v)_x=\sin(2X)(1+\cos(2Z))/4$. The terms containing one $v$ average to zero against $w$ in $Y$, and $\langle w,B(w,w)\rangle=0$. Conservation of energy by transport, followed by the two distinct Laplace weights, gives

$$
-\langle-\Delta u_b,B(u_b,u_b)\rangle=-A^3(2\pi n)^3\,5b/16,\qquad
\|\Delta u_b\|_2^2=A^2(2\pi n)^4(9/4+32b^2).
$$

These are the stretching work and the squared dissipation norm at time zero. The two fields have identical initial modal energies, enstrophy and dissipation. The signed interaction changes when $b$ changes sign.

## Certified time interval

Put $D_*=\nu A^2(2\pi n)^4$. The following bounds hold throughout $0\le\nu n^2 t\le 2^{-36}$:

| Datum | Continuum enstrophy rate |
|---|---|
| $b=-1/4$ | $E'/D_*>1/2$ |
| $b=+1/4$ | $E'/D_*<-9$ |

It suffices to verify $n=\nu=1$. If $U$ is that solution then $u(x,t)=\nu n U(nx,\nu n^2t)$ has the prescribed initial data and viscosity. Normalized torus integration gives the same ratio $E'/D_*$.

Use the constant Fourier candidate $f=400(v+bw)$. For both signs the existing continuum slab test accepts time step $2^{-36}$, initial error zero, smoothing parameter $2^{-18}$, and radius $\rho=1/32$ in $A_3$. It includes the full quadratic convolution and bounds the distance from the actual solution over the entire interval. [Slab theorem and norm definition](NS_CONTINUATION_CERTIFICATE.md)

For clarity, let $G(f)=\sum |k|_1\sum_j(|\Re\hat f_j|+|\Im\hat f_j|)$ and $L(f)$ be the same sum with weight $|k|_2^2$. For the error $e=U-f$, the corresponding sums with Euclidean coefficient norm satisfy $g(e)\le d=\rho/8$ and $\ell(e)\le h=4\rho/27$. These follow from the suprema of $r/(1+r)^3$ and $r^2/(1+r)^3$ at integer $r=|k|_1$. Each curl or gradient in stretching contributes one factor $2\pi$ and its first derivative moment. Expanding its three factors, and expanding the squared Laplacian norm for dissipation, gives

$$
\frac{|E'(U)-F(f)|}{(2\pi)^4}
\le \frac{(G(f)+d)^3-G(f)^3}{2\pi}+(2L(f)+h)h ,
$$

where $F(f)$ evaluates the enstrophy balance's right-hand side on the candidate. The replay uses rational enclosures of $2\pi$, evaluates the two Fourier pairings independently of the trigonometric calculation, and checks the strict inequalities above. The symmetry argument supplies the time-history statement. Run `python3 -B scripts/verify_stretching_observation.py` from the repository root. [Executable replay](../scripts/verify_stretching_observation.py)

## CRAM readout and scope

At $x_*=(1/(8n),1/(4n),0)$, the initial sample satisfies $4u_x(x_*)/A=4b=\pm1$. A mod-3 reading of that signed unit distinguishes the branches. For a first-wrap control encode the same sample as $S=30030\cdot 4u_x(x_*)/A$. Both primary signatures are zero. The authentic adjacent sister $S\bmod30031$, with the declared window $[-30030,30030]$, recovers the correct signed $S$. The replay evaluates the sample from the Fourier coefficients in exact eighth-root arithmetic before forming the residues. This sample is bound to the specified datum, position, scale and initial epoch. [Signed StarLift and transduction](https://github.com/Skyelabz210/Theory-of-the-One/blob/0e31e6e9a0acaeff006f8d625533dc5931967dbc/formal/universal/WindingEngine.lean)

Fixing the finite set of grids precedes choosing $n$. Refining indefinitely for one fixed datum eventually resolves these frequencies. The example separates physical sampling from arithmetic precision and supplies a positive control for acquiring independent spatial information. The displaced reading classifies this specified pair. Global regularity for arbitrary smooth data still requires controlling transfer across scales and time along a single trajectory.

The earlier N=32 replay reads changes in one reported vorticity component. The solver also has a checked inverse on its centered grid domain. Here the inputs to the grid are *exact continuum values* and the target is the signed balance over the entire physical torus. This tests a separate source of uncertainty even when the inverse and the residue arithmetic are exact. [Earlier pointwise CRAM replay](https://github.com/Skyelabz210/Theory-of-the-One/pull/4) · [N=32 inverse and rounding](https://github.com/Skyelabz210/NS-3D-solver_n32-ntt6/pull/1)
