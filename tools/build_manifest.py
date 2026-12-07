#!/usr/bin/env python3
"""Maintainer tool: build or verify ZenOS clean seed's explicit allowlist manifest.

Requires access to the frozen authoring repository via `--source-repo` to verify
exact-copy Git blobs (RFC-0000..RFC-0007, LICENSE, arrival-infographic.svg).
Adopters do not need `--source-repo`; run `tools/test_operating_refresh.py` and
`.github/scripts/run_checks.py --base HEAD` instead.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
SOURCE_COMMIT = "d5325bddc20da56d9cd40cf25cbfd9a1bd532ce7"
MANIFEST_PATH = "provenance/manifest.json"
PROVENANCE_PATH = "provenance/release-provenance.json"
CONTROL_PATHS = {MANIFEST_PATH, PROVENANCE_PATH}

EXACT = {
    "constitution/RFC-0000-constitution-v2.md": "constitution/RFC-0000-constitution-v2.md",
    "constitution/RFC-0001-composition.md": "constitution/RFC-0001-composition.md",
    "constitution/RFC-0002-dynamics.md": "constitution/RFC-0002-dynamics.md",
    "constitution/RFC-0003-knowing.md": "constitution/RFC-0003-knowing.md",
    "constitution/RFC-0004-participation.md": "constitution/RFC-0004-participation.md",
    "constitution/RFC-0005-instantiation.md": "constitution/RFC-0005-instantiation.md",
    "constitution/RFC-0006-access.md": "constitution/RFC-0006-access.md",
    "constitution/RFC-0007-deliberation.md": "constitution/RFC-0007-deliberation.md",
    "LICENSE": "workspaces/WS-0028-public-readiness-and-sustainable-ci/notes/license-set/LICENSE",
    "arrival-infographic.svg": "workspaces/WS-0028-public-readiness-and-sustainable-ci/notes/human-arrival/arrival-infographic.svg",
}

ARRIVAL_AUTHORED = {
    "README.md", "WELCOME.md", "prompt-flow.md",
    "provenance/HUMAN-ARRIVAL-PROVENANCE.md",
}

REFRESH_AUTHORED = {
    ".github/scripts/run_checks.py", ".github/workflows/constitutional-ci.yml",
    "ADOPTION.md", "AGENTS.md", "CONTRIBUTING.md", "ONBOARDING.md",
    "RIGHTS-STATUS.md", "evidence/warrants/README.md", "provenance/VALIDATION.md",
    "tools/bootstrap_instance.py", "tools/build_manifest.py", "tools/test_operating_refresh.py",
}

AUTHORED = {
    ".gitattributes", ".github/scripts/run_checks.py", ".github/workflows/constitutional-ci.yml", ".gitignore",
    "ADOPTION.md", "AGENTS.md", "CONTRIBUTING.md", "GOVERNANCE.md", "NOTICE", "ONBOARDING.md", "README.md",
    "RIGHTS-STATUS.md", "SECURITY.md", "SUPPORT.md", "WELCOME.md",
    "prompt-flow.md",
    "archive/README.md", "archive/evidence/.gitkeep", "archive/projects/.gitkeep", "archive/workspaces/.gitkeep",
    "constitution/PROVENANCE.md", "decisions/README.md", "decisions/templates/decision.md",
    "decisions/templates/deliberation.md", "evidence/README.md", "evidence/sources/README.md",
    "evidence/warrants/README.md", "evidence/warrants/warrant-example.json", "examples/first-cycle.md",
    "inbox/README.md", "intents/README.md", "intents/progress/README.md", "intents/progress/index.md",
    "intents/progress/template.md", "intents/templates/intent.md", "knowledge/README.md", "knowledge/index.md",
    "knowledge/log.md", "knowledge/templates/concept.md", "modules/registry.md", "participants/README.md",
    "participants/authors-map.md", "participants/templates/agent.md", "participants/templates/human.md",
    "projects/README.md", "projects/templates/project.md", "provenance/FORK-SECURITY.md",
    "provenance/DISCLOSURE-REVIEW.md", "provenance/HUMAN-ARRIVAL-PROVENANCE.md",
    "provenance/SOURCE-PROVENANCE.md", "provenance/VALIDATION.md",
    "provenance/build-authors-map.md", "tools/bootstrap_instance.py",
    "tools/build_manifest.py", "tools/test_operating_refresh.py", "tools/verify_release.py", "workflows/README.md", "workflows/bootstrap.md",
    "workflows/deliberation.md", "workflows/intent-progress.md", "workflows/returned-wisdom.md",
    "workspaces/README.md", "workspaces/templates/delegations.md", "workspaces/templates/workspace.md",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def source_bytes(repo: Path, source_path: str) -> bytes:
    result = subprocess.run(
        [
            "git", "-c", f"safe.directory={repo}", "-C", str(repo), "show",
            f"{SOURCE_COMMIT}:{source_path}",
        ],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode("utf-8", "replace").strip())
    return result.stdout


def all_output_paths() -> set[str]:
    paths: set[str] = set()
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts:
            continue
        paths.add(path.relative_to(ROOT).as_posix())
    return paths


def validate_path(path: str) -> None:
    pure = PurePosixPath(path)
    if pure.is_absolute() or ".." in pure.parts or ":" in path or "\\" in path:
        raise RuntimeError(f"unsafe target path: {path}")


def build(source_repo: Path) -> tuple[dict, dict]:
    allowed = set(EXACT) | AUTHORED | CONTROL_PATHS
    actual = all_output_paths()
    extras = sorted(actual - allowed)
    missing = sorted((set(EXACT) | AUTHORED) - actual)
    if extras or missing:
        raise RuntimeError(f"allowlist mismatch; extras={extras}; missing={missing}")
    if len({p.lower() for p in allowed}) != len(allowed):
        raise RuntimeError("case-colliding allowlist paths")

    entries = []
    for target in sorted(set(EXACT) | AUTHORED, key=lambda p: p.encode("utf-8")):
        validate_path(target)
        data = (ROOT / target).read_bytes()
        if target in EXACT:
            expected = source_bytes(source_repo, EXACT[target])
            if data != expected:
                raise RuntimeError(f"exact-copy mismatch: {target}")
            origin = "frozen-authoring-exact-copy"
            source_path = EXACT[target]
            source_hash = sha256(expected)
            if target.startswith("constitution/"):
                rights = "Apache-2.0 (LICENSE + NOTICE); steward-cleared 2026-12-07"
                disclosure = "cleared-exact-constitutional-source"
                role = "normative-core"
            elif target == "arrival-infographic.svg":
                rights = "Apache-2.0 (LICENSE + NOTICE); steward-reviewed human-arrival source"
                disclosure = "cleared-human-arrival-source"
                role = "arrival-guidance"
            else:
                rights = "Apache-2.0 (LICENSE)"
                disclosure = "cleared-license-instrument"
                role = "license"
        else:
            origin = "authored-for-seed"
            source_path = None
            source_hash = None
            if target in REFRESH_AUTHORED:
                rights = "Apache-2.0 (LICENSE + NOTICE)"
                disclosure = "cleared-operating-refresh"
                role = "operating-core"
            elif target in ARRIVAL_AUTHORED:
                rights = "Apache-2.0 (LICENSE + NOTICE); Katuwang source attribution preserved"
                disclosure = "cleared-human-arrival-adaptation"
                role = "arrival-guidance"
            else:
                rights = "Apache-2.0 (LICENSE + NOTICE)"
                disclosure = "cleared-seed-artifact"
                role = "operating-core"
        entries.append({
            "target_path": target,
            "output_sha256": sha256(data),
            "origin": origin,
            "source_path": source_path,
            "source_sha256": source_hash,
            "mode": "exact-copy" if target in EXACT else "authored-for-seed",
            "role": role,
            "required": True,
            "disclosure_class": disclosure,
            "rights_ref": rights,
            "canonical_after_instantiation": "local-instance",
            "update_policy": "local-steward-proposal-only",
        })

    digest_input = b"".join(
        e["target_path"].encode("utf-8") + b"\0" + e["output_sha256"].encode("ascii") + b"\n"
        for e in entries
    )
    manifest = {
        "schema_version": "zenos-seed-manifest-v1",
        "release_id": "zenos-v0.1-clean-seed",
        "source": {
            "origin": "founding-house-frozen-authoring-snapshot",
            "git_object_format": "sha1",
            "source_commit_oid": SOURCE_COMMIT,
        },
        "build": {
            "procedure_ref": "tools/build_manifest.py",
            "procedure_sha256": next(e["output_sha256"] for e in entries if e["target_path"] == "tools/build_manifest.py"),
            "deterministic_inputs_only": True,
        },
        "review": {
            "build_authority": "INT-0029 / WS-0028/D-010..D-025",
            "rights_clearance": "cleared-2026-12-07-apache-2.0",
            "disclosure_review": "WS-0028 clean-seed containment & disclosure verified",
            "security_review": "host-neutral CI + fresh-clone harness verified",
        },
        "control_paths": sorted(CONTROL_PATHS),
        "excluded_classes": [
            "private-instance-record", "evidence-source", "warrant-trail",
            "participant-registry", "generated-status", "credential-or-runtime",
            "client-data", "domain-template",
        ],
        "entries": entries,
        "output_content_sha256": sha256(digest_input),
    }
    manifest_bytes = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    provenance = {
        "schema_version": "zenos-seed-provenance-v1",
        "release_id": "zenos-v0.1-clean-seed",
        "source_commit_oid": SOURCE_COMMIT,
        "refresh_base_commit_oid": "d43a0a63fdb536b673f7fe067cef1ae3078a85b4",
        "manifest_sha256": sha256(manifest_bytes),
        "output_content_sha256": manifest["output_content_sha256"],
        "history_posture": "clean single-commit snapshot; no source Git objects copied",
        "license": "Apache-2.0",
        "steward_rights_cleared": True,
        "field_deployment_authorized": False,
    }
    return manifest, provenance


def sync_exact_copies(source_repo: Path) -> None:
    for target, source_path in EXACT.items():
        destination = ROOT / target
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(source_bytes(source_repo, source_path))


def normalize_authored_text() -> None:
    """Materialize authored seed files with host-neutral LF bytes."""
    for target in AUTHORED:
        path = ROOT / target
        data = path.read_bytes()
        if b"\0" in data:
            raise RuntimeError(f"authored output is not text: {target}")
        path.write_bytes(data.replace(b"\r\n", b"\n").replace(b"\r", b"\n"))


def serialized(value: dict) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Maintainer-only allowlist manifest builder/verifier (requires --source-repo)."
    )
    parser.add_argument("--source-repo", required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source_repo = args.source_repo.resolve()
    if args.write:
        sync_exact_copies(source_repo)
        normalize_authored_text()
    manifest, provenance = build(source_repo)
    expected_manifest, expected_provenance = serialized(manifest), serialized(provenance)
    if args.write:
        (ROOT / MANIFEST_PATH).write_bytes(expected_manifest)
        (ROOT / PROVENANCE_PATH).write_bytes(expected_provenance)
        print(f"manifest_sha256={sha256(expected_manifest)}")
        print(f"output_content_sha256={manifest['output_content_sha256']}")
        return 0
    for rel, expected in ((MANIFEST_PATH, expected_manifest), (PROVENANCE_PATH, expected_provenance)):
        if not (ROOT / rel).exists() or (ROOT / rel).read_bytes() != expected:
            raise RuntimeError(f"generated control file differs: {rel}")
    print("PASS: deterministic allowlist manifest and exact-copy verification")
    print(f"manifest_sha256={sha256(expected_manifest)}")
    print(f"output_content_sha256={manifest['output_content_sha256']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
