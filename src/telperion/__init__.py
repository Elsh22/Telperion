"""Telperion: gate-verified facts about a codebase.

The noun layer: what is known, and the sealed evidence behind it. Telperion never imports fleet.
Moved from fleet's `truths` package; Fact schema v1 and fact ids are unchanged.
"""

from telperion.schema import (  # noqa: F401
    SCHEMA_VERSION, EntityRef, Fact, GateKind, Observation, Predicate, Sandbox, Status,
)
from telperion.reports import GateReport, ReportSigner, SignedReport, runner_config_hash  # noqa: F401
from telperion.api import TruthStore, TruthsError, ForgedEvidenceError, UnpinnedRunnerError  # noqa: F401

__version__ = "0.1.0.dev0"
