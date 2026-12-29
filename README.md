# Telperion

Gate-verified facts about a codebase. A fact ("this test passes at commit c1", "a.py depends on
b.py") enters Telperion only inside a report sealed by the gate that observed it, never from a
model or a caller's say-so. Facts go stale when the files they depend on change, are re-verified
or retracted by re-running the same gate, and are never deleted.

Standard library only (Python 3.11+, sqlite3). Moved from the `truths` package in
[fleet](https://github.com/Elsh22/fleet); Fact schema v1 and fact ids are unchanged.

```python
from telperion import GateReport, Observation, ReportSigner, TruthStore, runner_config_hash
from telperion.schema import EntityKind, EntityRef, GateKind, Predicate, Sandbox

signer = ReportSigner(key)                      # the gate runner's key; lanes never hold it
store = TruthStore("facts.db", signer, pinned_runner_configs={runner_config_hash(PINNED)})
ob = Observation(EntityRef(EntityKind.TEST, "tests/test_a.py::test_x"), Predicate.PASSES, "c1", ("src/a.py",))
report = GateReport(gate="pytest", gate_kind=GateKind.TEST, command="pytest -q", output=out, exit_code=0,
                    sandbox=Sandbox.DOCKER_NONET, repo="myrepo", commit="c1", ran_at=now,
                    observations=(ob,), mission="M1", asset="claude", runner_config=PINNED)
store.record(signer.sign(report))               # dicts, unsigned or tampered reports raise
store.mark_stale(["src/a.py"], "c2")            # then reverify() with the same gate
```

    python3 -m unittest discover -s tests -t .      # or: pytest

## Errors

- `TruthsError`: base class for Telperion's store errors. Raised directly when a fact id is not found (for example, in a lookup by id).
- `ForgedEvidenceError`: a subclass of `TruthsError`. Raised by `record()` when it is given something that is not a `SignedReport`, or when the report's seal does not verify against the gate key.
- `UnpinnedRunnerError`: a subclass of `TruthsError`. Raised by `record()` when a test gate ran with a runner config that fleet didn't pin.
- `ReportError`: a `ValueError` (not a `TruthsError`). Raised when a gate report is invalid (missing gate, repo or commit, an unpinned test runner config, a disallowed sandbox, or an obligation the gate kind cannot assert), and when `reverify` is given a report for a different gate or repo.

Status: pre-alpha. See [ROADMAP.md](ROADMAP.md). The name is reserved on PyPI (0.0.1 placeholder);
0.1.0 is the first real release.
