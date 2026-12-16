---
name: n32-vortex-return
description: Reproduce or extend a finite-to-continuum-to-finite observation for the N32 periodic Navier–Stokes solver. Use for signed CRAM StarLift source packets, verified Fourier evolution, mixed vorticity measurements, sensor precision and word-only decoding.
---

# N32 vortex return

Work from the NS-Regularity checkout containing `scripts/n32_vortex_certificate.py`. For cross-repository replay use the companion solver revision linked in the paper directory. The normalized torus has period (2π), viscosity one and zero forcing. The saved experiment is defined by its source chart, time, sensor, units and rounding rule. [Paper and commands](../../../consolidated/n32-vortex-return/README.md)

## Reproduce the supplied result

1. Run `python3 -OB scripts/verify_n32_vortex_return.py check --tape /tmp/n32-return.i16le`. Compare the resulting counts and SHA-256 to the checked-in certificate. The tape carries little-endian signed 16-bit words in ascending source order.
2. Run `python3 -OB scripts/verify_n32_vorticity_jets.py --compare-certificate scripts`. The curl-first recurrence reconstructs the velocity from vorticity and checks the coefficients against the independent velocity-first recurrence.
3. To certify a particular Rust packet, run `python3 -OB scripts/verify_n32_vortex_return.py observe PATH_TO_SOURCE.json`. Read the schema, six small-prime residues and the adjacent residue. The chart divides the raw origin sample by eight **before** reducing it to these residues.
4. Pass only the emitted signed word to `python3 -OB scripts/verify_n32_vortex_return.py read WORD`. The receiver applies the calibrated gain and checks that the word lies in the image of the stated family. For the word 2219 the result is 2050.
5. Run `python3 -OB scripts/replay_n32_solver.py --solver PATH_TO_SOLVER` to get six new production measurements, certify their words, decode in a separate process and compare the regenerated field at every component and site. Add `--evidence DIRECTORY` to preserve these packets and receipts.
6. In the companion ns-lean checkout run `lean NSTorus/StarRoundTrip.lean` with its pinned compiler. This checks the finite source and conditional rounding theorems. The analytic hypotheses are supplied by the continuum proof. To check the complete returned tape inside Lean, build the two modules and run the tape-checker command in the paper directory README.

## Extend the experiment

- Specify the target quantifier and the family of finite inputs. Establish which coordinates the raw device measures, the modular period before and after StarLift, the signed decoding window, and a collision for any claimed insufficiency.
- State the spatial interpolation, continuum PDE, viscosity and time conversion. Differentiate the proposed observable at the initial state. Check its sign and normalization directly in physical coordinates.
- Compute the time polynomial with both Fourier signs or independent formulations. Bound the full continuum residual, including frequencies absent from the candidate. Supply the heat estimate, invariant ball, contraction constant and observable error bound in compatible norms.
- Prove strict gain or separation on the requested parameter range. Bound the noise and rounding error after normalization, then exhibit a smaller precision that necessarily collides. Recompute the quantized words only when their complete enclosures fit one cell.
- Run the production integer update on the same raw inputs and record exactly what it sees. Keep the word-only receiver in its own invocation. Feed its answer back to regenerate the finite state and compare all entries.
- In the result, identify the theorem's data family and time horizon, surveyed precedents, implementation limits, failed controls and the exact reproducible evidence.
