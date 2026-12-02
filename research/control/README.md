# CRAM / Navier–Stokes research loop

The canonical queue is [ledger.json](ledger.json) on `codex/ns-research-control-v1` in NS-Regularity. An external supervisor can wake a bounded controller turn. The branch and durable events carry the state across workers, devices and restarts. New data and runnable counterexamples belong beside verified results. Holes, failed tactics and unavailable infrastructure each have their own outcome.

## One dispatch cycle

Use a trusted copy of this CLI, a controller clone with its Git author configured, and a remote named `origin` for the canonical repository. A supervisor supplies a stable request ID per dispatch and an independent worker identity. Only the controller has write access in this protocol. The repository owner's normal permissions still apply.

```sh
python3 -B research/control/controller.py --repo . status
python3 -B research/control/controller.py --repo . dispatch wake-001 worker-01 --ttl 1800
python3 -B research/control/controller.py --repo . apply /path/to/submit-event.json
python3 -B research/control/controller.py --repo . apply /path/to/verify-event.json
```

1. **Controller** selects a ready ticket, reserves its owned paths and returns a fenced lease with a version and expiry. It hands the spec to a bounded worker. Before reusing a replayed claim, check that its token and expiry are still live on the canonical head. A controller turn can issue independent leases without waiting for a PR review.
2. **Discoverer** uses a separate checkout at the exact candidate SHA. It measures observations and costs, then returns an immutable JSON receipt. The receipt names the source, hypotheses, normalization, input, dependency hashes, toolchain, command, stdout, checker and limits. A failed experiment also records the witness or missing lemma and its next fork.
3. **Challenger** uses a separate checkout and can try aliasing examples, missing observations, perturbed assumptions, or a wholly different line. An active same-repository writer owns its declared files or subdirectories. Read-only independent workers claim an empty path list. A challenger returns a separate receipt for its own ticket.
4. **Verifier** uses trusted code and its own build directory. It replays pinned inputs, compares output bytes and hashes, and records the audit plus measured cost. The controller accepts the verifier event only for the pending receipt and from a different identity. Reviewer access and branch protection are deployment permissions; the public lease token is a concurrency fence. Review gates publication or merge of that result; it never blocks unrelated work.

The CLI never dispatches shell text from tickets. The outer supervisor launches only trusted experiment entry points or an isolated reviewed candidate. No daemon, hosted CI, shared filesystem, or unlimited worker capacity is assumed. If a turn ends, leave a runnable ticket with command, pins, data and ownership in the queue. Check the ledger after a failed push or network response.

### Recovery

Every event has one logical ID with a canonical JSON SHA-256. Same ID and same bytes replay the recorded result; different bytes fail. The experiment key also binds repository, revisions, exact scoped question, hypotheses, inputs, physical normalization, method and command. A live lease excludes competing claims and overlapping writers. After expiry, reclaim with the current ticket version. Submissions must match the worker, lease token, ticket version and deadline. Rebase or changed assumptions create a new keyed ticket; the old results, including pending receipts, remain in history.

Git publication constructs objects and a commit with the observed head as parent and pushes an explicit expected-head lease. A lost race requires reading the new head and retrying. The CLI uses a private index and does not edit the checkout. JSON events, receipt contents and verifier records are immutable files. The aggregate ledger is a snapshot. Inspect the individual files under `events/`, `receipts/` and `audits/` to reproduce each outcome. The initial deployment may batch compatible transitions with one checked ref update; ordering and event results are stored in the snapshot and events.

Engineering states are PASS, FAIL, INFRA_BLOCKED and NOT_RUN. Scientific states are OPEN, SCOPED_RESULT and REFUTED. REFUTED requires a checked witness against the ticket's exact statement and hypotheses. A missing estimate stays OPEN. On an inconclusive or failed audit a remaining attempt can be rerun; exhaustion atomically creates a different-method job. Exhausting the strategy budget requires a different question. Other jobs continue. Discovery receipts and verifier audits record actual case counts and/or wall time. Network provisioning, proof builds, and expensive independent checks are separate from discovery.

### Trusted checks and artifacts

Use [the event schema](event.schema.json) as the exchange format. The controller checks race, identity, digest, receipt and state invariants independently. Git paths under `research/control/`, workflows, build pins and agent policy are controller-owned. Workers submit data to the controller; they do not edit trusted gates, public ledgers or receipts. Run [gate.py](gate.py) from a reviewed checkout. Its preflight compares full Git commit trees (including new and renamed paths), validates path ownership and blob types, and reports source patterns for review. An empty scan is a preflight result. It cannot certify zero floats, correctness or absence of axioms. For a Lean result, run the separate `lean` command with trusted compiler digest, exact toolchain, local modules, paired declarations, trusted axiom policy and immutable dependency cache. It elaborates and audits named declarations on both revisions. Record missing toolchain or caches explicitly. See `gate.py lean --help` for the required arguments.

Run candidate code on a disposable worker before granting access to the publishing credential. Give each worker its own checkout, build directory, writable Lake and Rust target. Key any read-only cache by owning repo, exact commit, toolchain, lockfile digest, OS/architecture and target. Pin system packages when needed. The initial experiments use Python 3.12 standard library and Git. Record package retrieval and proof builds as separate costs.

```sh
python3 -B research/control/test_controller.py
python3 -B research/control/test_gate.py
python3 -IB research/experiments/signed_division.py research/experiments/signed_division.json
python3 -IB research/experiments/pr22_windows.py --pr22-scripts "$PINNED/scripts" --task binding
python3 -IB research/experiments/pr22_windows.py --pr22-scripts "$PINNED/scripts" --task restart
```

`PINNED` is a separate checkout of NS-Regularity PR #22 at `8e70480ad30004b945cd57077e871f890de58fcd`. In receipt commands it is mounted as `baseline/`. The replay helper materializes only the approved blobs from the two commits in an empty temporary directory. A verifier supplies independently reviewed Python SHA-256 allow-list entries with repeated `--allow-source`; the receipt cannot authorize its own executable. Use `python3 -B research/control/replay.py --help`.

### Scientific routing

Continuum estimates go to NS-Regularity, reusable residue mathematics to Theory-of-the-One, actual Lean declarations to their owning Lean project, and changes to the N32 implementation to NS-3D-solver_n32-ntt6. The hypothesis directs the first attempt, and alternative tactics may use other tools when they have a specified target. Preserve the fixed primary, same-source sister observations and exact arithmetic. Derive winding at the declared readout. Check the input domain and units whenever moving a reading to a continuum quantity.

The [populated-band restart experiment](../experiments/PR22_WINDOWS.md) freezes a physical datum and viscosity. Its signed enstrophy transfer, viscous loss, net rate, full-reference computation, error radius, tail and sensor cost are reported at matched times. A finite interval or a failed enclosure belongs in the ledger at that scope. Global smoothness requires an estimate through arbitrary refinements and restarts for general data.
