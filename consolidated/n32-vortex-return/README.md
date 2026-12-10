# A finite return through three-dimensional vortex stretching

One four-site vorticity reading is zero for all 60,061 allowed initial states. At normalized time (1/256) it identifies every state. Vortex stretching generates its first signal. A continuum residual enclosure certifies each returned 16-bit word. At 23 fractional bits all words are distinct. At 22 bits the neighboring starts −30,030 and −30,029 both read −16,256. [White paper with proofs](whitepaper.pdf) · [TeX source](whitepaper.tex)

The source chart has the six prime lanes 2, 3, 5, 7, 11, 13 and a sister modulo 30,031. A zero primary packet alone admits −30,030, 0 and 30,030. The sister recovers the signed initial amplitude. At positive time every input retains its initial frequencies. At least twelve new signed Fourier frequencies appear for nonzero input and four for zero. The scope is this specified periodic family and time interval. General 3D global regularity remains open.

## Reproduce the evidence

From the NS-Regularity root with Python 3.9 or later, run

```sh
python3 -OB scripts/verify_n32_vortex_return.py check --tape /tmp/return.i16le
cmp /tmp/return.i16le consolidated/n32-vortex-return/return.i16le
python3 -OB scripts/verify_n32_vorticity_jets.py --compare-certificate scripts
python3 -OB scripts/verify_n32_vortex_return.py observe consolidated/n32-vortex-return/tapes/2050.json
python3 -OB scripts/verify_n32_vortex_return.py read 2219
```

The final command returns 2050 from the word alone. At the closest rounding boundary, `read 20526` returns 18959. The exact least distance to a threshold exceeds the sixth-order enclosure radius. [Rational certificate and tape hash](certificate.json)

The complete tape is 120,122 bytes. Its SHA-256 is `afe702ffb0a1f56387a51a8bad5bcdc24759f0b8549687970f54760ac609b093`. Row zero corresponds to −30,030. Each successive source occupies the next two bytes as a little-endian signed integer. [Complete sensor tape](return.i16le)

## Close the loop with the N32 solver

Use the solver revision with the production probe and the ns-lean revision with the finite source and inverse lemmas. [N32 solver change](https://github.com/Skyelabz210/NS-3D-solver_n32-ntt6/pull/2) · [Lean companion change](https://github.com/Skyelabz210/ns-lean/pull/1)

```sh
python3 -OB scripts/replay_n32_solver.py --solver ../NS-3D-solver_n32-ntt6
```

This command launches Rust to produce each of six signed source packets, runs the word-only receiver in a fresh process, and returns the decoded amplitude to Rust for a comparison at all 98,304 component entries. It also tests that removing the transform diagnostics leaves the continuum reading unchanged. The production integer step and its CRT-v4 implementation are stationary on this family at `nu_scaled=dt_latt=1`. Both consequently have zero mixed contrast. The prescribed continuum interpolation evolves by its own validated equation. [Six closed-loop exchanges](exchanges.json) · [Raw Rust packets](tapes) · [Reusable skill](../../.agents/skills/n32-vortex-return/SKILL.md)

In the ns-lean checkout, use the pinned Lean 4.14.0 compiler to check both modules and replay the complete tape.

```sh
lake build NSTorus.StarRoundTrip NSTorus.CheckStarRoundTripTape
lake env lean --run NSTorus/CheckStarRoundTripTape.lean ../NS-Regularity/consolidated/n32-vortex-return/return.i16le
```

Lean checks the calibrated integer rule and its margin on every row. Changing the word at source 2050 from 2219 to 2220 violates that margin. The full legacy root build was outside this verification. The detailed continuum argument and the exact coefficient checks are in the paper and the Python verifier. To rebuild the PDF, run `latexmk -pdf -outdir=/tmp/n32-paper consolidated/n32-vortex-return/whitepaper.tex` after creating the output directory.
