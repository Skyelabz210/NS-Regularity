#!/usr/bin/env python3
"""Standalone curl-first exact replay on the angular torus.

Use e^(-ik.x), store real vorticity W and write velocity as iZ. Thus
Z = -k cross W / |k|^2 and curl(u cross w) = k cross (Z cross W).
Only an optional coefficient comparison reads the velocity-first certificate.
No source packets or reference word tables are read.
"""
import argparse
from collections import Counter
from fractions import Fraction as Q
from hashlib import sha256
from math import lcm
from pathlib import Path
from struct import pack
import sys


H = Q(1, 256)
M = 30030
SCALE = 2**23
RADIUS = Q(1, 2**40)


def cross(a, b):
    return (a[1]*b[2] - a[2]*b[1], a[2]*b[0] - a[0]*b[2],
            a[0]*b[1] - a[1]*b[0])


def norm2(k):
    return sum(x*x for x in k)


def inverse_curl(k, w):
    return tuple(Q(-x, norm2(k)) for x in cross(k, w))


def accumulate(terms, key, value):
    if key not in terms:
        terms[key] = list(value)
    else:
        for j in range(3):
            terms[key][j] += value[j]


def time_jet(vorticity, velocity, degree):
    rhs = {}
    for (k, m), w in vorticity[degree].items():
        accumulate(rhs, (k, m), tuple(-norm2(k)*x for x in w))
    for i in range(degree+1):
        for (p, m), z in velocity[i].items():
            for (q, n), w in vorticity[degree-i].items():
                flux = cross(z, w)
                if any(flux):
                    k = tuple(x+y for x, y in zip(p, q))
                    accumulate(rhs, (k, m+n), cross(k, flux))
    return {key: tuple(Q(x, degree+1) for x in vec)
            for key, vec in rhs.items() if any(vec)}


def jets():
    initial = {}
    for sign in (-1, 1):
        initial[((0, sign, 0), 0)] = (Q(1, 2), 0, 0)
        initial[((0, 0, sign), 0)] = (0, Q(1, 2), 0)
        initial[((sign, 0, 0), 1)] = (0, 0, Q(1, 2))
    vorticity = [initial]
    velocity = [{(k, m): inverse_curl(k, w) for (k, m), w in initial.items()}]
    for d in range(7):
        new_jet = time_jet(vorticity, velocity, d)
        vorticity.append(new_jet)
        velocity.append({(k, m): inverse_curl(k, w) for (k, m), w in new_jet.items()})
    return vorticity, velocity


def sensor(jet):
    coefficients = {}
    for (k, m), w in jet.items():
        if k[0] % 2 and k[2] % 2:
            coefficients[m] = coefficients.get(m, 0) + w[0]
    return {m: value for m, value in coefficients.items() if value}


def norm_majorant(jet):
    return sum((1+sum(map(abs, k)))*Q(5, 4)**m*sum(map(abs, vec))
               for (k, m), vec in jet.items())


def audit_residual(velocity):
    bounds = [norm_majorant(jet) for jet in velocity]
    size = sum(H**d * bounds[d] for d in range(7))
    first = 7*bounds[7]
    residual = H**6 * first
    for d in range(7, 13):
        convolution = sum(bounds[i]*bounds[d-i] for i in range(d-6, 7))
        residual += H**d * (d+2) * convolution
    self_map = H*residual + Q(1, 16)*(2*size*RADIUS + RADIUS**2)
    contraction = (size+RADIUS)/8
    if self_map >= RADIUS or contraction >= 1:
        raise RuntimeError("Failed Picard enclosure")
    print("First omitted residual coefficient majorant", first)
    print("Picard self-map ratio, contraction", self_map/RADIUS, contraction)


def word_scan(vorticity):
    polynomials = [sensor(jet) for jet in vorticity[:7]]
    if any(set(poly) - {1, 3} for poly in polynomials):
        raise ValueError("Unexpected parameter powers in six-jet observation")
    linear = sum(H**d * poly.get(1, 0) for d, poly in enumerate(polynomials))
    cubic = sum(H**d * poly.get(3, 0) for d, poly in enumerate(polynomials))
    denominator = lcm(linear.denominator*M, cubic.denominator*M**3, RADIUS.denominator)
    a = linear * denominator / M
    c = cubic * denominator / M**3
    error = RADIUS * denominator
    if any(number.denominator != 1 for number in (a, c, error)):
        raise ArithmeticError("Common denominator does not clear rational inputs")
    a, c, error = int(a), int(c), int(error)
    words, binary = [], bytearray()
    margin, nearest = None, None
    for x in range(-M, M+1):
        numerator = a*x + c*x**3
        word = (2*SCALE*numerator + denominator) // (2*denominator)
        lo = (2*SCALE*(numerator-error) + denominator) // (2*denominator)
        hi = (2*SCALE*(numerator+error) + denominator) // (2*denominator)
        if not lo == word == hi:
            raise ArithmeticError(f"Indeterminate quantization for {x}")
        words.append(word)
        binary.extend(pack("<h", word))
        for threshold in ((2*word-1)*denominator, (2*word+1)*denominator):
            distance = abs(threshold - 2*SCALE*numerator)
            if margin is None or distance < margin:
                margin, nearest = distance, x
    clearance = Q(margin, 2*SCALE*denominator)
    print("Sixth time Taylor coefficient of the observation", polynomials[-1])
    print("Sixth observation, linear and cubic", linear, cubic)
    print("Minimum threshold clearance and first minimizer", clearance, nearest)
    print("Signed-word bounds and histogram of successive differences",
          words[0], words[-1], Counter(v-u for u,v in zip(words,words[1:])))
    print("Little-endian signed-word bytes and SHA-256", len(binary), sha256(binary).hexdigest())


def compare_velocity_certificate(script_dir, vorticity):
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(Path(script_dir).resolve()))
    from n32_vortex_certificate import _initial_modes, _rhs
    jet = [_initial_modes()]
    for d in range(6):
        rhs = _rhs(jet, d)
        jet.append({key: tuple(Q(x, d+1) for x in v) for key, v in rhs.items()})
    for d, terms in enumerate(jet):
        positive_curl = {(k, m): tuple(-x for x in cross(k, v))
                         for (k, m), v in terms.items()}
        if positive_curl != vorticity[d]:
            raise ArithmeticError(f"Coefficient comparison failed at degree {d}")
    print("Matched independent velocity-first coefficients", sum(map(len, jet)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--compare-certificate", metavar="SCRIPT_DIRECTORY")
    args = parser.parse_args()
    vorticity, velocity = jets()
    canonical = "\n".join(str((d, k, m, tuple(map(str, vorticity[d][k, m]))))
                          for d in range(7) for k, m in sorted(vorticity[d]))
    print("Counts of Fourier-mode/parameter-power terms by order", list(map(len, vorticity)))
    print("Vorticity jet SHA-256 through degree six", sha256(canonical.encode()).hexdigest())
    audit_residual(velocity)
    word_scan(vorticity)
    if args.compare_certificate:
        compare_velocity_certificate(args.compare_certificate, vorticity)


if __name__ == "__main__":
    main()
