# Disclosure Inventory

This inventory documents the allowlisted clean-seed boundary generated from
frozen authoring commit `d5325bddc20da56d9cd40cf25cbfd9a1bd532ce7` of the
private founding house.

## Intentionally retained

- `RFC-0000` through `RFC-0007` are exact byte copies from the frozen authoring
  commit, with authorship, interlocutors, citations, and historical references
  preserved in `constitution/PROVENANCE.md`.
- `LICENSE` and `NOTICE` establish the unified Apache License 2.0 terms cleared
  by Zen Bañez (see `RIGHTS-STATUS.md`).
- Builder and arrival-kit credit (`Sol`, `Katuwang`, `Linaw`, `Aletheios`) and
  steward attribution (`Zen Bañez`) appear only as release provenance and build
  author mapping, not as local receiving-house participant registrations.

## Intentionally excluded

- founding-house Git history, intents, workspaces, decisions, deliberations,
  progress state, participant rosters, live author maps, evidence, warrants, and
  generated status;
- prototyping lab records and history;
- domain workflow kits (maintained separately in `zenbanez/zenos-templates`);
- credentials, tokens, keys, runtime configuration, local absolute paths, and
  client or organization records.

## Mechanical boundary checks

The allowlist manifest (`tools/build_manifest.py`) rejects unexpected or missing
paths, and `tools/verify_release.py` (maintainer-only, with `--source-repo`)
plus `.github/scripts/run_checks.py` reject credential patterns, absolute user
paths, symlinks, unallowlisted binaries, `pull_request_target`, and hosted secret
references.
