#!/usr/bin/env python3
"""Replay the signed source lift, certified positive-time sensor and one-word inverse."""
import argparse
import hashlib
import json
import struct
from fractions import Fraction as Q
from math import prod
from pathlib import Path

from n32_vortex_certificate import certificate, refinement

BASIS = (2, 3, 5, 7, 11, 13)
M = prod(BASIS)
BITS = 23
SCALE = 1 << BITS
SOURCE_SCHEMA = "cram-n32-cyclic-source-v1"
CRT_WEIGHTS = tuple((M // p) * pow(M // p, -1, p) for p in BASIS)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nearest(value):
    """Nearest integer, with an exact half rounded toward positive infinity."""
    return (2 * value.numerator + value.denominator) // (2 * value.denominator)


def encode_source(x):
    return {"schema": SOURCE_SCHEMA, "primary": [x % p for p in BASIS], "adjacent": x % (M + 1)}


def lift(packet):
    require(isinstance(packet, dict) and packet.get("schema") == SOURCE_SCHEMA, "invalid source schema")
    primary, adjacent = packet.get("primary"), packet.get("adjacent")
    require(isinstance(primary, list) and len(primary) == len(BASIS), "six primary lanes required")
    require(all(type(r) is int and 0 <= r < p for r, p in zip(primary, BASIS)), "invalid primary residue")
    require(type(adjacent) is int and 0 <= adjacent <= M, "invalid adjacent residue")

    a = sum(r * w for r, w in zip(primary, CRT_WEIGHTS)) % M
    winding = (a - adjacent) % (M + 1)
    if winding == M:
        winding = -1
    x = a + M * winding
    require(-M <= x <= M, "the combined observation is outside the signed source window")
    return x


def word_range(cert, x, bits=BITS):
    lo, hi = cert.enclose(Q(x, M))
    scale = 1 << bits
    return nearest(scale * lo), nearest(scale * hi)


def decode(cert, word):
    require(type(word) is int, "sensor word must be an integer")
    x = nearest(Q(M * word, SCALE) / cert.gain)
    require(-M <= x <= M, "word outside the source window")
    first, last = word_range(cert, x)
    if first != last:
        first, last = word_range(refinement(), x)
    require(first <= word <= last, "word outside the certified observation enclosure")
    return x


def observe(cert, packet):
    x = lift(packet)
    lo, hi = cert.refined_enclose(Q(x, M))
    first, last = nearest(SCALE * lo), nearest(SCALE * hi)
    require(first == last, "the refined PDE enclosure did not settle the word")
    return {
        "schema": "n32-vortex-observation-v1",
        "normalized_time": str(cert.time),
        "observable": "(wx000-wx200-wx002+wx202)/4 in normalized vorticity units",
        "enclosure": [str(lo), str(hi)],
        "fractional_bits": BITS,
        "word": first,
    }


def replay(tape_path=None):
    cert = certificate()
    fine = refinement()
    scale22 = SCALE // 2
    coarse_upper = nearest(scale22 * (cert.gain + cert.linear_error))
    coarse_lower = nearest(-scale22 * (cert.gain + cert.linear_error))
    sensor_bound = M * (cert.linear_error + Q(1, 2 * SCALE)) / cert.gain
    require(sensor_bound < Q(1, 2), "the fine quantizer lacks separation")
    require(coarse_upper - coarse_lower + 1 < 2 * M + 1, "coarse counting bound")
    require(2**15 < 2*M+1 <= 2**16, "payload lower bound")
    max_word = nearest(SCALE * (cert.gain + cert.linear_error))
    require(max_word < 2**15, "signed 16-bit payload bound")

    unique = double = 0
    previous_last = None
    words = []
    coarse_counts = {}
    first_collision = None
    for x in range(-M, M + 1):
        require(lift(encode_source(x)) == x, "source StarLift failed")
        first, last = word_range(cert, x)
        require(0 <= last-first <= 1, "unexpected sensor interval width")
        require(previous_last is None or previous_last < first, "two source enclosures share a word")
        previous_last = last
        for word in range(first, last + 1):
            require(nearest(Q(M * word, SCALE) / cert.gain) == x, "half-cell bound failed")
        unique += first == last
        double += first != last
        actual, upper = word_range(fine, x)
        require(first <= actual == upper <= last, "sixth-order word")
        require(decode(cert, actual) == x, "word-only inverse failed")
        words.append(actual)
        if first_collision is None:
            left, right = word_range(cert, x, BITS - 1)
            if left == right:
                if left in coarse_counts:
                    first_collision = {"sources": [coarse_counts[left], x], "word": left}
                else:
                    coarse_counts[left] = x
    require(first_collision is not None, "expected a specific coarse collision")
    require(len({tuple(encode_source(x)["primary"]) for x in [-M, 0, M]}) == 1, "primary collision")
    require([lift({**encode_source(x), "diagnostics": {"arbitrary": 1}}) for x in [-M, 0, M]]
            == [-M, 0, M], "diagnostic independence")
    tape = struct.pack(f"<{len(words)}h", *words)
    if tape_path is not None:
        tape_path.write_bytes(tape)
    jumps = [b-a for a, b in zip(words, words[1:])]
    return {
        "schema": "n32-vortex-return-certificate-v1",
        "M": M, "primary_basis": BASIS, "period_after_adjacent": M * (M + 1),
        "signed_sources": 2 * M + 1, "normalized_time": str(cert.time),
        "linear_gain": str(cert.gain),
        "fifth_jet_solution_radius": str(cert.solution_radius),
        "uniform_linear_observation_error_bound": str(cert.linear_error),
        "jet_majorants": [str(n) for n in cert.jet_norms],
        "residual_majorant": str(cert.residual_norm),
        "fractional_bits": BITS, "maximum_integer_decoding_error": str(sensor_bound),
        "certified_signed_word_range": [-max_word, max_word],
        "fixed_width_signed_payload_bits": 16,
        "fifth_order_singletons": unique, "fifth_order_straddling_a_threshold": double,
        "sixth_order_exact_words_decoded": len(words),
        "sixth_order_solution_radius": str(fine.solution_radius),
        "sixth_order_residual_majorant": str(fine.residual_norm),
        "minimum_distance_to_sensor_threshold": str(fine.minimum_threshold_distance),
        "nearest_absolute_input": fine.closest_abs_input,
        "initial_mode_change_bound": str(cert.initial_mode_error),
        "mixed_mode_error_bound": str(cert.daughter_mode_error),
        "spectrum_new_frequencies_lower_bound": {"nonzero_input": 12, "zero_input": 4},
        "step_counts": {str(step): jumps.count(step) for step in sorted(set(jumps))},
        "tape_format": "ascending X from -30030, signed int16 little-endian",
        "tape_bytes": len(tape), "tape_sha256": hashlib.sha256(tape).hexdigest(),
        "coarse_fractional_bits": BITS - 1,
        "coarse_word_range": [coarse_lower, coarse_upper],
        "coarse_word_count_upper_bound": coarse_upper - coarse_lower + 1,
        "coarse_collision": first_collision,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="operation", required=True)
    check = commands.add_parser("check", help="verify the analytic certificate and every signed source")
    check.add_argument("--tape", type=Path, help="also write all exact signed return words")
    observer = commands.add_parser("observe", help="bound the actual PDE observation for a Rust source packet")
    observer.add_argument("source", type=Path)
    reader = commands.add_parser("read", help="decode a signed 23-fractional-bit sensor word")
    reader.add_argument("word", type=int)
    args = parser.parse_args()
    try:
        if args.operation == "read":
            print(decode(certificate(), args.word))
            return
        if args.operation == "observe":
            with args.source.open(encoding="utf8") as stream:
                result = observe(certificate(), json.load(stream))
        else:
            result = replay(args.tape)
        print(json.dumps(result, indent=2))
    except (ValueError, OSError) as error:
        parser.exit(2, str(error) + "\n")


if __name__ == "__main__":
    main()
