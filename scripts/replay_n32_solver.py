#!/usr/bin/env python3
"""Close six round trips across Rust, the continuum verifier and a word-only receiver."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from n32_vortex_certificate import certificate
from verify_n32_vortex_return import observe, require

FIXTURES = (-30030, -17013, 0, 2050, 13017, 30030)
HERE = Path(__file__).resolve().parent


def production(arena, fixture, packet_path=None, returned=None):
    environment = dict(os.environ)
    for key in ("CRAM_N32_TAPE", "CRAM_N32_RETURN_X"):
        environment.pop(key, None)
    environment["CRAM_N32_X"] = str(fixture)
    if packet_path is not None:
        environment["CRAM_N32_TAPE"] = str(packet_path)
    if returned is not None:
        environment["CRAM_N32_RETURN_X"] = str(returned)
    command = ["cargo", "test", "--locked", "--release", "-p", "ns_regularity",
               "--test", "n32_cyclic_roundtrip", "export_source_packet", "--", "--exact"]
    subprocess.run(command, cwd=arena, env=environment, stdout=sys.stderr, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--solver", type=Path, required=True, help="N32 repository containing arena/")
    parser.add_argument("--evidence", type=Path, help="write the Rust packets and round-trip receipts here")
    args = parser.parse_args()
    arena = args.solver.resolve() / "arena"
    receipts, packets = [], {}
    with tempfile.TemporaryDirectory() as directory:
        for fixture in FIXTURES:
            source = Path(directory) / f"{fixture}.json"
            production(arena, fixture, packet_path=source)
            packet = json.loads(source.read_text())
            sensor = observe(certificate(), packet)
            stripped = {key: packet[key] for key in ("schema", "primary", "adjacent")}
            require(observe(certificate(), stripped) == sensor, "sensor used extra Rust diagnostics")
            # This new process receives only the positive-time signed word.
            receiver = subprocess.run([sys.executable, "-OB", str(HERE / "verify_n32_vortex_return.py"),
                                       "read", str(sensor["word"])], check=True, capture_output=True, text=True)
            returned = int(receiver.stdout)
            production(arena, fixture, returned=returned)
            receipts.append({"source_packet": f"tapes/{fixture}.json", "sensor": sensor,
                             "returned_x": returned, "raw_vorticity_entries_matched": 3*32**3})
            packets[source.name] = source.read_bytes()
    report = json.dumps({"schema": "n32-vortex-closed-loop-v1", "exchanges": receipts}, indent=2) + "\n"
    if args.evidence:
        paths = args.evidence / "tapes"
        paths.mkdir(parents=True, exist_ok=True)
        for name, contents in packets.items():
            (paths / name).write_bytes(contents)
        (args.evidence / "exchanges.json").write_text(report)
    sys.stdout.write(report)


if __name__ == "__main__":
    main()
