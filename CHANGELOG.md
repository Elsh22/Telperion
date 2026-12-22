# Changelog

## 0.1.0 (2026-12-21)
- First real release. Moved from fleet's `truths` package (fleet v0.4.9) with no behavior change:
  Fact schema v1, HMAC-sealed gate reports, SQLite TruthStore, staleness and reverify,
  append-only history, pinned runner configs, structural vs behavioral trust levels.
- Golden compatibility test: a database written by `truths` opens unchanged, and fact ids are identical.
- Released from CI via PyPI Trusted Publishing after a human approves the `pypi` environment.
