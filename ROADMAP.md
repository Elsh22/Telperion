# Telperion roadmap

Telperion is built by fleet (https://github.com/Elsh22/fleet) as an ordinary target repo, and
fleet uses Telperion to seal its own gate evidence. Two rules keep that from going circular.

## Rules

1. **Fleet uses a released Telperion, never the copy it is editing.** fleet pins a published
   version (`telperion==0.1.x`). This repo is a target repo like any other. Fleet moves to a newer
   Telperion only after it is released and a human bumps the pin. A lane must never edit the code
   that judges its own work.
2. **Moving or changing code never breaks existing facts.** Fact schema v1 is frozen (additive
   changes only): `schema_version "1"` and the exact fact-id hashing stay. `tests/test_golden_compat.py`
   checks that a database written by fleet's `truths` (v0.4.9) opens and verifies unchanged, and that
   the same scenario yields identical ids, statuses and history. Never regenerate the golden to make
   a change pass.
3. **Standard library only.** No runtime dependencies.
4. **Releases come from CI, and a human approves each one.** A `v*` tag (only Elsh22 may create
   one) starts `publish.yml`. It checks that the tag matches the pyproject version, runs the tests, and
   builds. The publish job then waits on the `pypi` environment until Elsh22 approves, and uploads via
   PyPI Trusted Publishing (no stored token, signed provenance). Nothing ships without a human, the
   same rule as fleet. The 0.0.1 placeholder is the only release made outside this path.

## Versions

- **0.1 Core.** What `truths` does today: Fact schema v1, sealed evidence (HMAC access check),
  SQLite store, staleness and reverify, append-only history, pinned runner configs, trust levels.
- **ONTOLOGY.md (design doc, before any 0.2 code).** The object and link model: what an object
  type and a link type are, how they are declared and validated, and how they map onto Fact v1
  (additively). Queries depend on this, so it comes first.
- **0.2 Query.** Graph queries over the model in ONTOLOGY.md (what depends on X, what covers a
  path), a diff of facts between two commits, JSON export.
- **0.3 Ontology layer.** Object and link types declared in a schema file (Foundry-style),
  validated, with entity kinds beyond repo, path, symbol and test.
- **0.4 Actions (optional).** Declared actions whose preconditions are verified facts, with a
  reversibility class and a blast radius.
- **1.0.** Ed25519 signatures instead of HMAC (verifiers can no longer mint reports), and a frozen
  public API.

Non-goals: an OWL/RDF reasoner, a server, a model in the loop.

## How fleet builds it

Until fleet's `fleet run` exists, missions run by hand. Order on the fleet side:
1. token normalization (done, fleet v0.4.9);
2. finish gates (pinned runner config files, baseline cache, flake and quarantine, budgets,
   acceptance injection);
3. `fleet run mission.toml`: one MissionSpec, one lane, gates, bundle into quarantine, human merge.

Layout at L1 (Seed), one lane:
- you, or a strong model, write each mission with lintable acceptance checks;
- Claude builds;
- Codex or a local Ollama model reviews (always a different vendor from the builder);
- you merge.

### 0.1 missions
- **M1 (done):** package skeleton, pyproject, CI, publish workflow.
- **M2 (done):** truths tests ported (analysis-gate tests stay in fleet, which owns those gates);
  golden compatibility test.
- **M3:** API docs for record, get, facts_at, mark_stale, reverify, history.
- **M4 (in fleet):** depend on `telperion==0.1.*`, keep a `truths` re-export shim for one version,
  then drop it.
- **Release 0.1.0:** tag `v0.1.0`; the publish workflow uploads it.
