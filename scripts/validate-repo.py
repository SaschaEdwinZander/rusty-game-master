#!/usr/bin/env python3
"""Self-verification checks for rusty-game-master (Python 3 stdlib only)."""

from __future__ import annotations

import json
import pathlib
import re
import sys
import tomllib

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ACTION_USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)")
FULL_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)

# Split literals so this script does not contain the forbidden tokens itself.
FORBIDDEN_PERSONAL_RE = re.compile(
    "|".join(["sas" + "cha", "edwin" + "zander"]),
    re.IGNORECASE,
)


def parse_frontmatter(text: str) -> dict[str, str] | None:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None
    data: dict[str, str] = {}
    for raw_line in match.group(1).splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or ":" not in line:
            continue
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def check_skills(errors: list[str]) -> None:
    skills_dir = REPO_ROOT / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md"))
    if not skill_files:
        errors.append("No skills/*/SKILL.md files found.")
        return

    for skill_md in skill_files:
        rel = skill_md.relative_to(REPO_ROOT)
        folder_name = skill_md.parent.name
        fm = parse_frontmatter(skill_md.read_text(encoding="utf-8"))
        if fm is None:
            errors.append(f"{rel}: missing or malformed YAML frontmatter.")
            continue
        if fm.get("name") != folder_name:
            errors.append(f"{rel}: frontmatter name {fm.get('name')!r} != folder {folder_name!r}.")
        if not fm.get("description"):
            errors.append(f"{rel}: frontmatter description is empty.")
        if fm.get("disable-model-invocation") != "true":
            errors.append(f"{rel}: expected disable-model-invocation: true.")


def iter_markdown_docs() -> list[pathlib.Path]:
    docs: list[pathlib.Path] = []
    for root_file in ("README.md", "AGENTS.md", "GLOSSARY.md"):
        candidate = REPO_ROOT / root_file
        if candidate.is_file():
            docs.append(candidate)
    for subdir in ("docs", "playbook", "skills"):
        path = REPO_ROOT / subdir
        if path.is_dir():
            docs.extend(sorted(path.rglob("*.md")))
    return docs


def check_markdown_links(errors: list[str]) -> None:
    for md_path in iter_markdown_docs():
        rel = md_path.relative_to(REPO_ROOT)
        text = FENCE_RE.sub("", md_path.read_text(encoding="utf-8"))
        for target in MD_LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:", "#")):
                continue
            if "{{" in target:
                continue
            path_part = target.split("#", 1)[0]
            if not path_part:
                continue
            resolved = (md_path.parent / path_part).resolve()
            if not resolved.exists():
                errors.append(f"{rel}: broken relative link -> {target}")


def check_toml_files(errors: list[str]) -> None:
    for toml_path in sorted(REPO_ROOT.rglob("*.toml")):
        if ".git" in toml_path.parts:
            continue
        rel = toml_path.relative_to(REPO_ROOT)
        raw = toml_path.read_text(encoding="utf-8")
        sanitized = PLACEHOLDER_RE.sub("placeholder", raw)
        try:
            tomllib.loads(sanitized)
        except tomllib.TOMLDecodeError as exc:
            errors.append(f"{rel}: invalid TOML ({exc})")


def check_json_files(errors: list[str]) -> None:
    for json_path in sorted(REPO_ROOT.rglob("*.json")):
        if ".git" in json_path.parts:
            continue
        rel = json_path.relative_to(REPO_ROOT)
        raw = json_path.read_text(encoding="utf-8")
        sanitized = PLACEHOLDER_RE.sub("placeholder", raw)
        try:
            json.loads(sanitized)
        except json.JSONDecodeError as exc:
            errors.append(f"{rel}: invalid JSON ({exc})")


def check_pinned_actions(errors: list[str]) -> None:
    for yml_path in sorted(REPO_ROOT.rglob("*.yml")):
        if ".git" in yml_path.parts or "workflows" not in yml_path.parts:
            continue
        rel = yml_path.relative_to(REPO_ROOT)
        for lineno, line in enumerate(yml_path.read_text(encoding="utf-8").splitlines(), start=1):
            match = ACTION_USES_RE.match(line)
            if not match:
                continue
            spec = match.group(1)
            if spec.startswith("./") or "@" not in spec:
                continue
            ref = spec.rsplit("@", 1)[1]
            if FULL_SHA_RE.match(ref) or PLACEHOLDER_RE.fullmatch(ref):
                continue
            errors.append(f"{rel}:{lineno}: GitHub Action must be pinned to a full SHA or placeholder: {spec}")


def check_personal_leaks(errors: list[str]) -> None:
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(REPO_ROOT)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        match = FORBIDDEN_PERSONAL_RE.search(content)
        if match:
            errors.append(f"{rel}: contains personal identifier {match.group(0)!r}.")


def main() -> int:
    errors: list[str] = []
    check_skills(errors)
    check_markdown_links(errors)
    check_toml_files(errors)
    check_json_files(errors)
    check_pinned_actions(errors)
    check_personal_leaks(errors)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: all repository checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
