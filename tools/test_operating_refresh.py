#!/usr/bin/env python3
"""Adopter smoke check: exercise the clean seed in a disposable local clone."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]


def command(root, *args, expected=0, contains=None):
    result = subprocess.run(args, cwd=root, text=True, encoding="utf-8",
                            stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if result.returncode != expected or (contains and contains not in result.stdout):
        raise AssertionError(f"{args!r}: expected {expected}, got {result.returncode}\n{result.stdout}")
    return result.stdout.strip()


def main():
    pin = command(ROOT, "git", "rev-parse", "HEAD")
    with tempfile.TemporaryDirectory(prefix="zenos-operating-test-") as scratch:
        clone = Path(scratch) / "house"
        command(ROOT, "git", "clone", "--quiet", "--no-local", "--no-checkout", str(ROOT), str(clone))
        command(clone, "git", "switch", "--quiet", "-c", "local-house", pin)
        command(clone, "git", "config", "user.name", "Synthetic Steward")
        command(clone, "git", "config", "user.email", "steward@example.invalid")

        def commit(label):
            command(clone, "git", "add", "-A")
            command(clone, "git", "commit", "--quiet", "-m", label)
            return command(clone, "git", "rev-parse", "HEAD")

        def guard(base, *, expected=0, contains=None):
            command(clone, sys.executable, ".github/scripts/run_checks.py", "--base",
                    base, expected=expected, contains=contains)

        command(clone, sys.executable, "tools/bootstrap_instance.py",
                "--date", "2026-12-01", "--issued-at", "2026-12-01T00:00:00Z",
                "--steward-id", "steward", "--steward-name", "Synthetic Steward",
                "--steward-email", "steward@example.invalid", "--participant-id", "tester",
                "--participant-name", "Synthetic Tester", "--participant-email", "tester@example.invalid",
                "--agent-string", "tester-cold-start-v1", "--warrant-id", "w_dc4ceb8192f1",
                "--observation-warrant-id", "w_a948910ffb25", "--segment-suffix", "db3cb8a72e11")
        first = commit("Synthetic first cycle")
        guard(pin)
        old = next((clone / "evidence/warrants/tester-cold-start-v1").rglob("*.jsonl"))
        original = old.read_bytes()
        row = json.loads(original.splitlines()[-1])
        row.update(warrant_id="w_eb1e9c0a836f", **{"from": row["warrant_id"]})
        new = old.with_name("WS-0001-D-001-742f410cdcba.jsonl")
        new.write_bytes((json.dumps(row) + "\n").encode())
        row.update(warrant_id="w_e48d89fab683", **{"from": row["warrant_id"]})
        old.write_bytes(original + (json.dumps(row) + "\n").encode())
        appended = commit("Add a segment and append to the existing trail")
        guard(first)

        old.write_bytes(old.read_bytes().replace(b"w_dc4ceb8192f1", b"w_b677febcec1b", 1))
        commit("Edit the old trail")
        guard(appended, expected=1, contains="not a byte-for-byte append")
        old.unlink()
        commit("Delete the old trail")
        guard(appended, expected=1, contains="warrant trail deleted or renamed")
        guard("missing-review-base", expected=1, contains="check crashed")
    print("PASS: fresh clone, segmented bootstrap, append, edit/deletion refusal, missing base")


if __name__ == "__main__":
    raise SystemExit(main())
