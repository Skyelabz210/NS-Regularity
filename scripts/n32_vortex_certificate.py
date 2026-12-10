"""Exact Fourier certificate for two four-point observations on the angular torus.

For u(0) = (sin z, b sin x, sin y), a jet stores the real rational vector
v[k,m] in the Fourier coefficient i * v[k,m] * b**m. Time jets store Taylor
coefficients, including the factorial denominator. Viscosity is one.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import lcm


TIME = Q(1, 256)
PARAMETER_RADIUS = Q(5, 4)
SOLUTION_RADIUS = Q(1, 2**33)
ALPHABET_RADIUS = 30030
ZERO = (0, 0, 0)


def _check(condition, message):
    if not condition:
        raise ValueError(message)


def _parameter(b):
    if type(b) not in (int, Q) or abs(b) > 1:
        raise ValueError("b must be an integer or Fraction in [-1, 1]")
    return Q(b)


@dataclass(frozen=True)
class VortexCertificate:
    time: Q
    gain: Q
    fifth_linear: Q
    fifth_cubic: Q
    jet_norms: tuple
    first_residual_norm: Q
    candidate_norm: Q
    residual_norm: Q
    solution_radius: Q
    linear_error: Q
    companion_error: Q
    initial_mode_error: Q
    daughter_mode_error: Q

    def observed_polynomial(self, b):
        """Exact degree-five candidate read at positive time."""
        b = _parameter(b)
        return self.gain*b + self.time**5*(self.fifth_linear*b + self.fifth_cubic*b**3)

    def enclose(self, b):
        """A closed interval containing the exact PDE read for rational b."""
        center = self.observed_polynomial(b)
        return center - self.solution_radius, center + self.solution_radius

    def refined_enclose(self, b):
        """Use the optional sixth jet to resolve a 23-bit rounding boundary."""
        return refinement().enclose(b)


@dataclass(frozen=True)
class RefinedVortexCertificate:
    time: Q
    degree: int
    linear: Q
    cubic: Q
    jet_norms: tuple
    first_residual_norm: Q
    candidate_norm: Q
    residual_norm: Q
    solution_radius: Q
    minimum_threshold_distance: Q
    closest_abs_input: int

    def observed_polynomial(self, b):
        """Sixth-order projected observation evaluated at the slab endpoint."""
        b = _parameter(b)
        return b*(self.linear+self.cubic*b*b)

    def enclose(self, b):
        center = self.observed_polynomial(b)
        return center - self.solution_radius, center + self.solution_radius


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _accumulate(modes, key, v):
    modes[key] = tuple(x + y for x, y in zip(modes.get(key, ZERO), v))


def _initial_modes():
    modes = {}
    for axis, component, power in ((2, 0, 0), (0, 1, 1), (1, 2, 0)):
        for sign in (-1, 1):
            k, v = [0, 0, 0], [0, 0, 0]
            k[axis], v[component] = sign, Q(-sign, 2)
            modes[(tuple(k), power)] = tuple(v)
    return modes


def _rhs(jets, degree):
    """Coefficient of t**degree in Delta u - P[(u.grad)u], divided by i."""
    out, convection = {}, {}
    if degree < len(jets):
        for (k, m), v in jets[degree].items():
            _accumulate(out, (k, m), tuple(-_dot(k, k)*x for x in v))
    for i in range(max(0, degree-len(jets)+1), min(degree+1, len(jets))):
        for (p, m), a in jets[i].items():
            for (q, n), b in jets[degree-i].items():
                factor = _dot(q, a)
                if factor:
                    k = tuple(x + y for x, y in zip(p, q))
                    _accumulate(convection, (k, m+n), tuple(factor*x for x in b))
    for (k, m), v in convection.items():
        if k == ZERO:
            _check(v == ZERO, "nonzero mean convection")
        else:
            radial = Q(_dot(k, v), _dot(k, k))
            _accumulate(out, (k, m), tuple(x-radial*y for x, y in zip(v, k)))
    return {key: v for key, v in out.items() if any(v)}


def _vorticity_polynomial(jet, component, parity_axes, mode=None):
    """Selected coefficient, or all modes selected by a four-point difference."""
    first, second = parity_axes
    j, l = (component+1) % 3, (component+2) % 3
    result = {}
    for (k, power), v in jet.items():
        if mode is not None and k != mode:
            continue
        if k[first] % 2 and k[second] % 2:
            read = k[l]*v[j] - k[j]*v[l]
            result[power] = result.get(power, 0) + read
    return {m: value for m, value in result.items() if value}


def _majorant(jet):
    # The analytic norm uses the Euclidean vector norm. The coordinate sum
    # bounds it rationally. The Leray projector is Euclidean-contractive.
    return sum((1 + sum(map(abs, k))) * PARAMETER_RADIUS**m * sum(map(abs, v))
               for (k, m), v in jet.items())


def _polynomial_norm(polynomial):
    return sum(abs(a)*PARAMETER_RADIUS**m for m, a in polynomial.items())


def _support_bounds(jets, candidate_norm):
    # The initial x-axis carriers vanish at b=0 by translation invariance.
    # Each unit mode has weight 2; differentiation in b costs at most 4.
    change = candidate_norm - _majorant(jets[0]) + SOLUTION_RADIUS
    _check(change < Q(1, 12), "initial mode persistence")

    # Direct first-derivative checks from omega.grad(u) give b*cos(x)*cos(z),
    # b*cos(x)*cos(y) and cos(y)*cos(z) in these respective mixed channels.
    largest_tail = Q(0)
    for component, axes, power in ((0, (0, 2), 1), (1, (0, 1), 1), (2, (1, 2), 0)):
        for signs in product((-1, 1), repeat=2):
            k = [0, 0, 0]
            k[axes[0]], k[axes[1]] = signs
            reads = [_vorticity_polynomial(jet, component, axes, tuple(k)) for jet in jets]
            _check(reads[0] == {} and reads[1] == {power: Q(1, 4)},
                   "mixed vorticity derivative")
            tail = sum(TIME**d * _polynomial_norm(reads[d]) for d in range(2, len(jets)))
            largest_tail = max(largest_tail, tail + SOLUTION_RADIUS)
    _check(largest_tail < TIME/400, "mixed mode persistence")
    return change, largest_tail


def _verified_candidate(degree, radius, residual_limit):
    """Build all jets and check the complete continuum residual on [0, TIME]."""
    jets = [_initial_modes()]
    for d in range(degree):
        rhs = _rhs(jets, d)
        jets.append({key: tuple(Q(x, d+1) for x in v) for key, v in rhs.items()})
    for d, jet in enumerate(jets):
        for (k, m), v in jet.items():
            _check(sum(map(abs, k)) <= d+1 and 0 <= m <= d+1, "jet support")
            _check(_dot(k, v) == 0, "non-solenoidal coefficient")
            opposite = tuple(-x for x in k)
            _check(jet.get((opposite, m)) == tuple(-x for x in v), "Fourier reality")

    norms = tuple(_majorant(jet) for jet in jets)
    norm = sum(n * TIME**d for d, n in enumerate(norms))
    first_residual = _majorant(_rhs(jets, degree))
    residual = first_residual * TIME**degree
    for d in range(degree+1, 2*degree+1):
        # Each convolution has |k|_1 <= d+2, including modes absent from the candidate.
        pairs = sum(norms[i] * norms[d-i] for i in range(d-degree, degree+1))
        residual += (d+2) * TIME**d * pairs
    _check(norm < Q(53, 8) and residual < residual_limit, "residual majorants")
    a = Q(1, 16)
    _check(a*a == TIME, "heat kernel factor")
    _check(TIME*residual + a*(2*norm*radius + radius**2) < radius, "Picard ball")
    _check(2*a*(norm+radius) < 1, "Picard contraction")
    return jets, norms, norm, first_residual, residual


@lru_cache(maxsize=1)
def certificate():
    """Verify the fifth-order gain, parameter and support bounds."""
    jets, norms, norm, first_residual, residual = _verified_candidate(5, SOLUTION_RADIUS, Q(1, 2**28))
    observed = [_vorticity_polynomial(jet, 0, (0, 2)) for jet in jets]
    _check(observed == [{}, {1: 1}, {1: -2}, {1: Q(5, 3)}, {1: Q(-1, 3)},
                        {1: Q(-3059, 7425), 3: Q(221, 7425)}], "four-point response")
    gain = sum(poly.get(1, 0) * TIME**d for d, poly in enumerate(observed[:5]))
    fifth_cost = TIME**5 * _polynomial_norm(observed[5])
    linear_error = SOLUTION_RADIUS + fifth_cost
    _check(fifth_cost < Q(1, 2**40) and linear_error < Q(1, 2**32), "linear error")

    _check(gain > 4*linear_error, "strict parameter monotonicity")
    _check(2*ALPHABET_RADIUS*(Q(1, 2**24)+linear_error) < gain, "23-bit return")

    companion = [_vorticity_polynomial(jet, 2, (1, 2)) for jet in jets]
    _check(companion[:2] == [{}, {0: 1}], "companion stretching derivative")
    companion_error = SOLUTION_RADIUS + sum(
        TIME**d * _polynomial_norm(companion[d]) for d in range(2, len(jets))
    )
    _check(companion_error < TIME/100, "companion support")
    change, largest_tail = _support_bounds(jets, norm)
    return VortexCertificate(
        time=TIME, gain=gain, fifth_linear=observed[5][1], fifth_cubic=observed[5][3],
        jet_norms=norms, first_residual_norm=first_residual, candidate_norm=norm,
        residual_norm=residual, solution_radius=SOLUTION_RADIUS, linear_error=linear_error,
        companion_error=companion_error, initial_mode_error=change,
        daughter_mode_error=largest_tail,
    )


@lru_cache(maxsize=1)
def refinement():
    """Verify the independent degree-six enclosure and the full 23-bit grid.

    For each center p=a*b+c*b**3 at b=X/M, the nearest rounding threshold
    has distance |2r-D|/(2**24 D), with r the residue of 2**23 D*p modulo
    the common denominator D. Oddness of p gives the same distance at -X.
    """
    degree = 6
    radius = Q(1, 2**40)
    jets, norms, norm, first_residual, residual = _verified_candidate(degree, radius, Q(9, 2**38))

    observed = [_vorticity_polynomial(jet, 0, (0, 2)) for jet in jets]
    _check(observed[6] == {1: Q(-41159, 44550), 3: Q(2131, 44550)},
           "sixth four-point coefficient")
    _check(all(poly.keys() <= {1, 3} for poly in observed), "sixth parameter powers")
    linear = sum(poly.get(1, 0)*TIME**d for d, poly in enumerate(observed))
    cubic = sum(poly.get(3, 0)*TIME**d for d, poly in enumerate(observed))
    common = lcm(linear.denominator, cubic.denominator)
    lin_num = int(linear*common) * ALPHABET_RADIUS**2
    cub_num = int(cubic*common)
    denominator = common * ALPHABET_RADIUS**3

    def distance_numerator(x):
        residue = (2**23 * x * (lin_num+cub_num*x*x)) % denominator
        return abs(2*residue-denominator)

    nearest = min(range(ALPHABET_RADIUS+1), key=distance_numerator)
    clearance = Q(distance_numerator(nearest), 2**24 * denominator)
    _check(clearance > radius, "23-bit threshold intersects refined enclosure")
    return RefinedVortexCertificate(
        time=TIME, degree=degree, linear=linear, cubic=cubic, jet_norms=norms,
        first_residual_norm=first_residual, candidate_norm=norm, residual_norm=residual,
        solution_radius=radius, minimum_threshold_distance=clearance,
        closest_abs_input=nearest,
    )


if __name__ == "__main__":
    c = certificate()
    print("Time", c.time)
    print("Quartic gain", c.gain)
    print("Degree-five residual coefficient majorant", c.first_residual_norm)
    print("PDE error radius", c.solution_radius)
    print("Absolute error from the quartic gain", c.linear_error)
