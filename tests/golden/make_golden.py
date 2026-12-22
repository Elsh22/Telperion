"""Regenerate the compatibility golden from fleet's `truths` package (run once, from a fleet checkout).

    PYTHONPATH=/path/to/fleet python3 tests/golden/make_golden.py <pkg>

<pkg> is `truths` for the golden itself. The test runs the same scenario with `telperion` and
requires identical fact ids, statuses and history, and that telperion opens this database as-is.
"""
from __future__ import annotations

import dataclasses
import enum
import importlib
import json
import sys
from pathlib import Path

KEY = b"golden-key-" + b"g" * 21
PINNED = "[pytest]\naddopts =\n# fleet-owned golden runner config\n"
T = "2026-12-21T20:00:00-05:00"


def plain(x):
    if isinstance(x, enum.Enum):
        return x.value
    if dataclasses.is_dataclass(x):
        return {f.name: plain(getattr(x, f.name)) for f in dataclasses.fields(x)}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, dict):
        return {k: plain(v) for k, v in x.items()}
    return x


def scenario(pkg: str, db: Path) -> dict:
    t = importlib.import_module(pkg)
    s = importlib.import_module(pkg + ".schema")
    K, P, G, SB = s.EntityKind, s.Predicate, s.GateKind, s.Sandbox

    def rep(*obs, kind=G.TEST, commit="c1", gate="pytest", output="ok"):
        return t.GateReport(gate=gate, gate_kind=kind, command="pytest -q", output=output, exit_code=0,
                            sandbox=SB.DOCKER_NONET if kind is G.TEST else SB.STATIC, repo="golden", commit=commit,
                            ran_at=T, observations=tuple(obs), mission="G1", asset="codex",
                            runner_config=PINNED if kind is G.TEST else None)

    signer = t.ReportSigner(KEY)
    ts = t.TruthStore(db, signer, pinned_runner_configs={t.runner_config_hash(PINNED)})
    test = lambda n: s.EntityRef(K.TEST, n)  # noqa: E731
    path = lambda n: s.EntityRef(K.PATH, n)  # noqa: E731
    a = ts.record(signer.sign(rep(t.Observation(test("tests/test_a.py::test_x"), P.PASSES, "c1", ("src/a.py",)))))[0]
    b = ts.record(signer.sign(rep(t.Observation(path("src/a.py"), P.DEPENDS_ON, path("src/b.py"), ("src/a.py",)),
                                  kind=G.ANALYSIS, gate="pygraph")))[0]
    c = ts.record(signer.sign(rep(t.Observation(test("tests/test_b.py::test_y"), P.PASSES, "c1", ("src/b.py",)))))[0]
    d = ts.record(signer.sign(rep(t.Observation(test("tests/test_b.py::test_y"), P.FAILS, "c1", ("src/b.py",)), output="1 failed")))[0]
    ts.mark_stale(["src/a.py"], "c2")
    ts.reverify(a.id, signer.sign(rep(t.Observation(test("tests/test_a.py::test_x"), P.PASSES, "c1", ("src/a.py",)), commit="c2")))
    ids = sorted({a.id, b.id, c.id, d.id})
    out = {"facts": {fid: plain(ts.fact(fid)) for fid in ids},
           "history": {fid: [{k: e[k] for k in ("from_status", "to_status")} for e in ts.history(fid)] for fid in ids}}
    ts.close()
    return out


if __name__ == "__main__":
    pkg = sys.argv[1] if len(sys.argv) > 1 else "truths"
    here = Path(__file__).parent
    db = here / "truths_v1.db"
    db.unlink(missing_ok=True)
    data = scenario(pkg, db)
    (here / "expected_v1.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    print(f"wrote {db.name} and expected_v1.json: {len(data['facts'])} facts")
