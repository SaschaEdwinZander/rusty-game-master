#!/usr/bin/env python3
"""Self-verification checks for rusty-game-master (Python 3 stdlib; optional PyYAML for YAML checks)."""

from __future__ import annotations

import ast
import json
import os
import pathlib
import re
import sys
import tomllib

try:
    import yaml
except ImportError:
    yaml = None

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent

FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.DOTALL)
MD_LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
PLACEHOLDER_RE = re.compile(r"\{\{[A-Z0-9_]+\}\}")
ACTION_USES_RE = re.compile(r"^\s*(?:-\s*)?uses:\s*([^\s#]+)")
FULL_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
FENCE_RE = re.compile(r"```.*?```", re.DOTALL)

ABSOLUTE_HOME_RE = re.compile(r"/(?:home|Users)/[A-Za-z0-9._-]+")
AGENTS_MAX_LINES = 40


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
    modules_dir = REPO_ROOT / "templates" / "modules"
    if modules_dir.is_dir():
        docs.extend(sorted(modules_dir.glob("*/README.md")))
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


def check_yaml_files(errors: list[str]) -> None:
    if yaml is None:
        if os.environ.get("CI"):
            errors.append("PyYAML is required in CI for YAML validation.")
        else:
            print("WARNING: PyYAML not installed; skipping YAML syntax checks locally.", file=sys.stderr)
        return

    yaml_paths = sorted(
        {
            *REPO_ROOT.rglob("*.yml"),
            *REPO_ROOT.rglob("*.yaml"),
        }
    )
    for yaml_path in yaml_paths:
        if ".git" in yaml_path.parts:
            continue
        rel = yaml_path.relative_to(REPO_ROOT)
        raw = yaml_path.read_text(encoding="utf-8")
        sanitized = PLACEHOLDER_RE.sub("placeholder", raw)
        try:
            yaml.safe_load(sanitized)
        except yaml.YAMLError as exc:
            errors.append(f"{rel}: invalid YAML ({exc})")


def check_agents_line_limits(errors: list[str]) -> None:
    for rel_str in ("AGENTS.md", "templates/core/AGENTS.md"):
        path = REPO_ROOT / rel_str
        if not path.is_file():
            errors.append(f"{rel_str}: missing required file.")
            continue
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        if line_count > AGENTS_MAX_LINES:
            errors.append(f"{rel_str}: {line_count} lines exceeds limit of {AGENTS_MAX_LINES}.")


def check_python_files(errors: list[str]) -> None:
    for py_path in sorted(REPO_ROOT.rglob("*.py")):
        if ".git" in py_path.parts or "__pycache__" in py_path.parts or not py_path.is_file():
            continue
        rel = py_path.relative_to(REPO_ROOT)
        try:
            source = py_path.read_text(encoding="utf-8")
            ast.parse(source, filename=str(rel))
        except SyntaxError as exc:
            errors.append(f"{rel}: invalid Python syntax ({exc})")


def check_script_permissions(errors: list[str]) -> None:
    if os.name == "nt":
        return

    for sh_path in sorted(REPO_ROOT.rglob("*.sh")):
        if ".git" in sh_path.parts or not sh_path.is_file():
            continue
        rel = sh_path.relative_to(REPO_ROOT)
        if not bool(sh_path.stat().st_mode & 0o111):
            errors.append(f"{rel}: shell script must be executable.")

    for py_path in sorted(REPO_ROOT.rglob("*.py")):
        if ".git" in py_path.parts or "__pycache__" in py_path.parts or not py_path.is_file():
            continue
        first_line = py_path.read_text(encoding="utf-8").splitlines()[:1]
        if first_line and first_line[0].startswith("#!"):
            rel = py_path.relative_to(REPO_ROOT)
            if not bool(py_path.stat().st_mode & 0o111):
                errors.append(f"{rel}: Python script with shebang must be executable.")


def check_personal_leaks(errors: list[str]) -> None:
    for path in sorted(REPO_ROOT.rglob("*")):
        if not path.is_file() or ".git" in path.parts or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(REPO_ROOT)
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        home_match = ABSOLUTE_HOME_RE.search(content)
        if home_match:
            errors.append(f"{rel}: contains absolute home path {home_match.group(0)!r}.")


def main() -> int:
    errors: list[str] = []
    check_skills(errors)
    check_markdown_links(errors)
    check_toml_files(errors)
    check_json_files(errors)
    check_yaml_files(errors)
    check_pinned_actions(errors)
    check_agents_line_limits(errors)
    check_python_files(errors)
    check_script_permissions(errors)
    check_personal_leaks(errors)

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    print("OK: all repository checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
