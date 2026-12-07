# Contributing to ZenOS

Contributions to the clean seed (`zenbanez/zenos`) are welcome via pull request. (Domain workflow templates belong in [`zenbanez/zenos-templates`](https://github.com/zenbanez/zenos-templates).)

1. Open an issue or work from an explicit proposal describing scope, rights impact, security boundary, and tests.
2. Create a branch from `main`; do not push directly to `main`.
3. Preserve author identity and sign commits with Developer Certificate of Origin (`git commit -s` / `Signed-off-by:`) under Apache-2.0 (`LICENSE` §5).
4. Run `python .github/scripts/run_checks.py --base BASE_COMMIT` and `python tools/test_operating_refresh.py` from a clean committed tree (`BASE_COMMIT` = target branch tip, not your own HEAD).
5. Never use `pull_request_target` to execute untrusted fork code and never expose secrets to pull-request jobs.

No contributor may import private living-house records, client data, credentials, or third-party material that conflicts with Apache-2.0 + `NOTICE`. See `GOVERNANCE.md` and `SECURITY.md`.
