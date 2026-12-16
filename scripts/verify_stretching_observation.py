#!/usr/bin/env python3
"""Exact Fourier replay for the reflection-symmetric stretching fixture."""

from fractions import Fraction as Q
from itertools import product
from math import prod

from verify_continuation import (
    GaussianRational as G, ZERO, add_term, nonlinear, positive_laplacian,
    require, scale_vector, slab_report, two_pi_bounds, validate_poly,
)


def velocity(n, b):
    """Fourier coefficients of v + b w on the unit torus."""
    field = {}
    for i, j, k in product((-1, 1), repeat=3):
        vector = (G(im=Q(-i, 8)), G(im=Q(j, 8)), G())
        add_term(field, 0, (i*n, j*n, k*n), vector)
    for i, k in product((-1, 1), repeat=2):
        vector = (G(im=-i*b/4), G(), G(im=k*b/4))
        add_term(field, 0, (2*i*n, 0, 2*k*n), vector)
    validate_poly(field)
    return field


def inner(left, right):
    """Real L2 pairing with normalized torus measure."""
    return sum(a.re*b.re + a.im*b.im
               for key, vector in left.items()
               for a, b in zip(vector, right.get(key, ZERO)))


def check_sample_symmetries(field, grids):
    for (_, mode), vector in field.items():
        require(all(k % grid == 0 for grid in grids for k in mode),
                "a grid translation changes the field")
        for axis in range(3):
            reflected_mode = list(mode)
            reflected_mode[axis] *= -1
            expected = list(vector)
            expected[axis] = expected[axis].scale(-1)
            require(field.get((0, tuple(reflected_mode))) == tuple(expected),
                    "a coordinate reflection changes the polar velocity")


def displaced_x_velocity(field, n):
    # Evaluate at (1/(8n), 1/(4n), 0) in Q[z]/(z^4+1), z = exp(2πi/8).
    # The imaginary part of a coefficient multiplies z^2.
    coeffs = [Q(0)] * 4
    for (_, (kx, ky, kz)), vector in field.items():
        require(kx % n == ky % n == kz % n == 0, "wrong frequency scale")
        exponent = (kx + 2*ky) // n
        for power, value in ((exponent, vector[0].re), (exponent + 2, vector[0].im)):
            index = power % 8
            coeffs[index % 4] += value if index < 4 else -value
    require(coeffs[1:] == [0, 0, 0], "displaced sample is outside the rational fixture")
    return coeffs[0]


def signed_star_readout(primary, sister):
    lanes = (2, 3, 5, 7, 11, 13)
    period = prod(lanes)
    # CRT only at the declared shell readout. Winding is required modulo M+1.
    shell = sum(r*(period//p)*pow(period//p, -1, p)
                for r, p in zip(primary, lanes, strict=True)) % period
    winding = (shell - sister) % (period + 1)
    joint = period * (period + 1)
    reading = (shell + period*winding + period) % joint - period
    require(-period <= reading <= period, "outside the declared sample window")
    return reading


def certify_rate_interval(b):
    """Enclose the physical enstrophy rate of the unit-viscosity, n=1 solution."""
    field = {key: scale_vector(v, 400) for key, v in velocity(1, b).items()}
    smoothing, radius = Q(1, 2**18), Q(1, 32)
    require(slab_report(field, 1, smoothing**2, 0, smoothing, radius) is not None,
            "the continuum residual did not certify the claimed time interval")
    lap = positive_laplacian(field)
    work = -inner(lap, nonlinear(field))
    diss = inner(lap, lap)
    q, eps = two_pi_bounds()
    lo, hi = q - eps, q + eps
    # Divide the enstrophy rate by (2π)^4. Bound derivative moments of the
    # A3 error using r/(1+r)^3 <= 1/8 and r^2/(1+r)^3 <= 4/27 for integer r>=0.
    grad = sum(sum(map(abs, k))*sum(z.upper_abs() for z in v) for (_, k), v in field.items())
    lap_bound = sum(z.upper_abs() for v in lap.values() for z in v)
    dgrad, dlap = radius/8, 4*radius/27
    discrepancy = ((grad + dgrad)**3 - grad**3)/lo + (2*lap_bound + dlap)*dlap
    lower = (min(work/lo, work/hi) - diss - discrepancy) / 400**2
    upper = (max(work/lo, work/hi) - diss + discrepancy) / 400**2
    return lower, upper


def check(n, grids):
    primary_inputs = []
    sensors = []
    for b in (Q(-1, 4), Q(1, 4)):
        field = velocity(n, b)
        check_sample_symmetries(field, grids)
        lap = positive_laplacian(field)
        work = -inner(lap, nonlinear(field)) / n**3
        palinstrophy = inner(lap, lap) / n**4
        require(inner(field, field) == Q(9, 32), "kinetic norm")
        require(inner(field, lap) / n**2 == 1, "enstrophy norm")
        require(work == -5*b/16 and palinstrophy == Q(17, 4), "enstrophy identity")
        sample = displaced_x_velocity(field, n)
        sensors.append(4*sample)
        encoded = 4*30030*sample
        require(encoded.denominator == 1 and abs(encoded) <= 30030, "sample window")
        primary = tuple(int(encoded) % p for p in (2, 3, 5, 7, 11, 13))
        primary_inputs.append(primary)
        require(signed_star_readout(primary, int(encoded) % 30031) == encoded,
                "adjacent-star projection")
    require(primary_inputs == [(0,)*6, (0,)*6], "missing primary collision")
    require(sensors == [-1, 1], "displaced sensor did not resolve the sign")
    print(f"n={n}, grid sizes={grids}, displaced signs=-1,+1; "
          "signed star readings=-30030,+30030")


if __name__ == "__main__":
    require(certify_rate_interval(Q(-1, 4))[0] > Q(1, 2), "growth certificate")
    require(certify_rate_interval(Q(1, 4))[1] < -9, "decay certificate")
    print("Normalized continuum enstrophy rates >1/2 and <-9 on 0 <= ν n² t <= 2^-36.")
    check(32, (32,))
    check(96, (16, 24, 32, 48, 96))
