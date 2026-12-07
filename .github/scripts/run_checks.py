#!/usr/bin/env python3
"""Host-neutral, dependency-free constitutional checks for a ZenOS base house."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED_META = {"id", "type", "status", "version", "steward", "created", "updated", "supersedes"}
WARRANT_FIELDS = {"version", "warrant_id", "agent", "action", "target", "content_hash", "from", "issued_at"}
REQUIRED_PATHS = [
    "constitution", "intents", "intents/progress", "participants", "workspaces",
    "evidence/sources", "evidence/warrants", "knowledge", "decisions", "projects",
    "workflows", "inbox", "archive", "modules", "provenance", "AGENTS.md",
    "ONBOARDING.md", ".github/workflows/constitutional-ci.yml",
]


def git(*args: str, check: bool = True) -> str:
    result = subprocess.run(
        ["git", *args], cwd=ROOT, text=True, encoding="utf-8",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    if check and result.returncode:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def git_succeeds(*args: str) -> bool:
    return subprocess.run(
        ["git", *args], cwd=ROOT, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    ).returncode == 0


def tracked_files() -> list[Path]:
    return [ROOT / p for p in git("ls-files").splitlines() if p]


def parse_frontmatter(path: Path) -> dict[str, str] | None:
    text = path.read_text(encoding="utf-8")
    lines = text.replace("\r\n", "\n").split("\n")
    if not lines or lines[0] != "---":
        return None
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError(f"{path.relative_to(ROOT)} has unclosed frontmatter")
    meta: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"{path.relative_to(ROOT)} has malformed frontmatter line: {line}")
        key, value = line.split(":", 1)
        meta[key.strip()] = value.strip().strip('"\'')
    return meta


def is_template(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix().lower()
    return "/templates/" in f"/{rel}" or rel.endswith("/template.md") or "example" in path.name.lower()


def check_clean_tree() -> list[str]:
    problems = []
    if not git_succeeds("diff", "--quiet") or not git_succeeds("diff", "--cached", "--quiet"):
        problems.append("worktree or index is dirty; checks read committed Git objects")
    return problems


def git_bytes(*args: str) -> bytes:
    return subprocess.run(["git", *args], cwd=ROOT, check=True,
                          stdout=subprocess.PIPE).stdout


def trail_blobs(commit: str) -> dict[str, tuple[str, str]]:
    trails = {}
    for record in git_bytes("ls-tree", "-rz", commit, "--", "evidence/warrants").split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        if path.endswith(b".jsonl"):
            if kind != "blob" or mode not in {"100644", "100755"}:
                raise ValueError(f"warrant trail is not a regular file: {path!r}")
            trails[path.decode("utf-8")] = (mode, oid)
    return trails


def check_append_only(base: str) -> list[str]:
    problems: list[str] = []
    pin = git("rev-parse", "--verify", "--end-of-options", base + "^{commit}").strip()
    if not git_succeeds("merge-base", "--is-ancestor", pin, "HEAD"):
        return ["comparison base is not an ancestor of HEAD; refresh or integrate the reviewed base"]
    before, after = trail_blobs(pin), trail_blobs("HEAD")
    print(f"  Warrant comparison base: {pin}")
    for name, (_, oid) in after.items():
        for number, line in enumerate(git_bytes("cat-file", "blob", oid).decode("utf-8").splitlines(), 1):
            if not line.strip():
                problems.append(f"{name}:{number}: blank warrant line")
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                problems.append(f"{name}:{number}: invalid JSON: {exc}")
                continue
            if not isinstance(item, dict):
                problems.append(f"{name}:{number}: warrant is not a JSON object")
                continue
            missing = WARRANT_FIELDS - item.keys()
            if missing:
                problems.append(f"{name}:{number}: missing {sorted(missing)}")
            if not re.fullmatch(r"w_[A-Za-z0-9]{10,}", str(item.get("warrant_id", ""))):
                problems.append(f"{name}:{number}: non-random-style warrant_id")
            if not re.fullmatch(r"sha256:[0-9a-f]{64}", str(item.get("content_hash", ""))):
                problems.append(f"{name}:{number}: invalid content_hash")

    for name, (old_mode, old_oid) in before.items():
        if name not in after:
            problems.append(f"warrant trail deleted or renamed: {name}")
            continue
        new_mode, new_oid = after[name]
        if old_mode != new_mode:
            problems.append(f"warrant trail file mode changed: {name}")
        if old_oid != new_oid:
            prefix = git_bytes("cat-file", "blob", old_oid)
            current = git_bytes("cat-file", "blob", new_oid)
            if not current.startswith(prefix) or (prefix and not prefix.endswith(b"\n")):
                problems.append(f"warrant trail is not a byte-for-byte append: {name}")
    return problems


def record_markdown(path: Path) -> bool:
    rel = path.relative_to(ROOT).as_posix()
    if path.suffix != ".md" or is_template(path) or path.name == "README.md":
        return False
    return rel.startswith(("intents/", "participants/humans/", "participants/agents/", "participants/machinery/", "workspaces/", "decisions/", "projects/"))


def check_frontmatter() -> list[str]:
    problems: list[str] = []
    for path in tracked_files():
        if not record_markdown(path):
            continue
        try:
            meta = parse_frontmatter(path)
        except ValueError as exc:
            problems.append(str(exc))
            continue
        if meta is None:
            problems.append(f"{path.relative_to(ROOT)}: record lacks frontmatter")
            continue
        missing = REQUIRED_META - meta.keys()
        if missing:
            problems.append(f"{path.relative_to(ROOT)}: missing metadata {sorted(missing)}")
    return problems


def check_id_uniqueness() -> list[str]:
    seen: dict[str, str] = {}
    problems: list[str] = []
    for path in tracked_files():
        if path.suffix != ".md" or is_template(path):
            continue
        try:
            meta = parse_frontmatter(path)
        except ValueError:
            continue
        if not meta or not meta.get("id"):
            continue
        identifier = meta["id"]
        rel = path.relative_to(ROOT).as_posix()
        if identifier in seen:
            problems.append(f"duplicate id {identifier!r}: {seen[identifier]} and {rel}")
        else:
            seen[identifier] = rel
    return problems


def mapped_authors() -> set[str]:
    values: set[str] = set()
    for rel in ("participants/authors-map.md", "provenance/build-authors-map.md"):
        path = ROOT / rel
        if not path.exists():
            continue
        for match in re.finditer(r"`([^`]+\s<[^`<>]+>)`", path.read_text(encoding="utf-8")):
            values.add(match.group(1))
    return values


def check_author_mapping() -> list[str]:
    problems: list[str] = []
    allowed = mapped_authors()
    raw = git("log", "--format=%an <%ae>%x1f%B%x1e")
    for record in raw.split("\x1e"):
        if not record.strip():
            continue
        author, _, body = record.partition("\x1f")
        author = author.strip()
        if author not in allowed:
            problems.append(f"unmapped Git author: {author}")
        # Ambiguous mappings are handled by receiving-house extensions. The
        # base map contains no ambiguous real rows.
        if author.count("<") != 1:
            problems.append(f"malformed Git author: {author}")
    return sorted(set(problems))


def check_delegation_references() -> list[str]:
    problems: list[str] = []
    delegation_text = "\n".join(
        p.read_text(encoding="utf-8") for p in tracked_files()
        if p.name == "delegations.md" and not is_template(p)
    )
    for path in tracked_files():
        if "evidence/warrants" not in path.as_posix() or path.suffix != ".jsonl":
            continue
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            delegation = item.get("context", {}).get("delegation") if isinstance(item.get("context"), dict) else None
            if delegation and delegation.split("/")[-1] not in delegation_text:
                problems.append(f"{path.relative_to(ROOT)}:{number}: delegation {delegation!r} not found")
    return problems


def check_layout() -> list[str]:
    return [f"missing required path: {path}" for path in REQUIRED_PATHS if not (ROOT / path).exists()]


CHECKS = [
    ("Clean committed state", check_clean_tree),
    ("Record frontmatter and versioning", check_frontmatter),
    ("Identifier uniqueness", check_id_uniqueness),
    ("Participant and build-author mapping", check_author_mapping),
    ("Delegation references", check_delegation_references),
    ("Layout conformance", check_layout),
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, help="reviewed canonical base commit or ref")
    args = parser.parse_args()
    failed = False
    checks = CHECKS[:1] + [("Append-only warrant trails", lambda: check_append_only(args.base))] + CHECKS[1:]
    for name, check in checks:
        try:
            problems = check()
        except Exception as exc:  # fail closed with a visible cause
            problems = [f"check crashed: {exc}"]
        if problems:
            failed = True
            print(f"FAIL: {name}")
            for problem in problems:
                print(f"  - {problem}")
        else:
            print(f"PASS: {name}")
    print("\nLOCAL CONSTITUTIONAL RESULT: " + ("FAIL" if failed else "PASS"))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
