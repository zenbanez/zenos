# Clean-Seed Validation Record

Seed authoring baseline commit: `d5325bddc20da56d9cd40cf25cbfd9a1bd532ce7`.

## Builder verification (maintainer-only)

- `tools/build_manifest.py --write` deterministically verifies `RFC-0000`–`RFC-0007`,
  `LICENSE`, and `arrival-infographic.svg` byte-for-byte against frozen Git blobs,
  and normalizes all authored text to LF (`\n`).
- `tools/verify_release.py` (maintainer-only, requires `--source-repo`) confirms
  manifest integrity, zero secrets/user-paths/symlinks/binaries, read-only hosted
  CI permissions, and SVG safety.

## Adopter verification (no source repo required)

- `python tools/test_operating_refresh.py` exercises an isolated fresh clone with
  bootstrap instantiation, segmented warrant trails, byte-exact append checks,
  edit/deletion refusal, and fail-closed handling of missing base refs.
- `python .github/scripts/run_checks.py --base BASE_COMMIT` enforces clean tree,
  append-only warrant trails, frontmatter/ID uniqueness, mapped Git authors,
  delegation references, and required directory layout.

## Synthetic cold-arrival history

Prior independent cold-arrival verification (`D-010`/`D-011`/`D-013`) proved a
fresh participant cloning only the clean seed can bootstrap an intent, workspace,
delegation, participant/author entry, warrant segment, concept, and decision
with all checks passing (`LOCAL CONSTITUTIONAL RESULT: PASS`).

## Hosted review-boundary repair

When GitHub evaluates a merge commit attributed to the steward, the distribution
`provenance/build-authors-map.md` maps that identity cleanly (`Zen Bañez <zen@banezglobal.com>`)
for seed CI without granting receiving-house participant standing inside any
adopter's instantiated house.
