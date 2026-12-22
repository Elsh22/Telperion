"""Moving truths to telperion must not break existing facts (ROADMAP rule 2).

The golden database and expected_v1.json were written by fleet's `truths` package (v0.4.9).
Telperion must (1) produce identical fact ids, statuses and history for the same scenario, and
(2) open that database as-is and keep using it.
"""
from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tests.golden.make_golden import KEY, PINNED, plain, scenario

import telperion
from telperion.schema import SCHEMA_VERSION

GOLDEN = Path(__file__).parent / "golden"


class TestGoldenCompat(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.expected = json.loads((GOLDEN / "expected_v1.json").read_text())

    def tearDown(self):
        self.tmp.cleanup()

    def test_schema_version_is_still_1(self):
        self.assertEqual(SCHEMA_VERSION, "1")

    def test_same_scenario_same_ids_statuses_history(self):
        got = json.loads(json.dumps(scenario("telperion", Path(self.tmp.name) / "t.db")))
        self.assertEqual(sorted(got["facts"]), sorted(self.expected["facts"]), "fact id hashing changed")
        self.assertEqual(got, self.expected)

    def test_opens_a_truths_database_unchanged(self):
        db = Path(self.tmp.name) / "truths_v1.db"
        shutil.copy(GOLDEN / "truths_v1.db", db)
        signer = telperion.ReportSigner(KEY)
        ts = telperion.TruthStore(db, signer, pinned_runner_configs={telperion.runner_config_hash(PINNED)})
        try:
            for fid, fact in self.expected["facts"].items():
                self.assertEqual(json.loads(json.dumps(plain(ts.fact(fid)))), fact)
                hist = [{k: e[k] for k in ("from_status", "to_status")} for e in ts.history(fid)]
                self.assertEqual(hist, self.expected["history"][fid])
            # and it keeps working: a new sealed report records into the old file
            from telperion.schema import EntityKind, EntityRef, GateKind, Predicate, Sandbox
            ob = telperion.Observation(EntityRef(EntityKind.TEST, "tests/test_c.py::test_z"), Predicate.PASSES, "c3", ("src/c.py",))
            rep = telperion.GateReport(gate="pytest", gate_kind=GateKind.TEST, command="pytest -q", output="ok",
                                       exit_code=0, sandbox=Sandbox.DOCKER_NONET, repo="golden", commit="c3",
                                       ran_at="2026-12-21T21:00:00-05:00", observations=(ob,), mission="G2",
                                       asset="claude", runner_config=PINNED)
            self.assertEqual(len(ts.record(signer.sign(rep))), 1)
        finally:
            ts.close()


if __name__ == "__main__":
    unittest.main()
