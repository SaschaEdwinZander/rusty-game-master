#!/usr/bin/env python3
"""Functional smoke tests for repository scripts (Python 3 stdlib only)."""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
INSTALL_SKILLS = REPO_ROOT / "scripts" / "install-skills.py"
CHECK_MODULE_SIZE = REPO_ROOT / "templates" / "core" / "scripts" / "check-module-size.py"
TEMPLATE_VERIFY = REPO_ROOT / "templates" / "core" / "scripts" / "verify.py"


def _is_link(path: pathlib.Path) -> bool:
    return path.is_symlink() or (
        hasattr(os.path, "isjunction") and os.path.isjunction(path)
    )


def _skill_dirs() -> list[pathlib.Path]:
    return sorted(
        path.parent for path in (REPO_ROOT / "skills").glob("*/SKILL.md")
    )


def _write_rs(path: pathlib.Path, prod_lines: int, test_lines: int = 0) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"fn line_{i}() {{}}" for i in range(prod_lines)]
    if test_lines > 0:
        lines.append("#[cfg(test)]")
        lines.extend(f"// test line {i}" for i in range(test_lines - 1))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


class InstallSkillsTests(unittest.TestCase):
    def test_install_skills_dry_run(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / "skills"
            result = subprocess.run(
                [sys.executable, str(INSTALL_SKILLS), "--dry-run", "--target", str(target)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("[dry-run]", result.stdout)
            self.assertFalse(target.exists())

    def test_install_skills_install_idempotent_uninstall(self) -> None:
        expected_skills = _skill_dirs()
        self.assertTrue(expected_skills)

        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / "skills"

            install = subprocess.run(
                [sys.executable, str(INSTALL_SKILLS), "--target", str(target)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(install.returncode, 0, install.stderr)
            for skill_dir in expected_skills:
                link = target / skill_dir.name
                self.assertTrue(_is_link(link), f"Expected symlink or junction: {link}")
                self.assertEqual(link.resolve(), skill_dir.resolve())

            reinstall = subprocess.run(
                [sys.executable, str(INSTALL_SKILLS), "--target", str(target)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(reinstall.returncode, 0, reinstall.stderr)
            self.assertIn("Already linked:", reinstall.stdout)

            uninstall = subprocess.run(
                [sys.executable, str(INSTALL_SKILLS), "--uninstall", "--target", str(target)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(uninstall.returncode, 0, uninstall.stderr)
            for skill_dir in expected_skills:
                self.assertFalse((target / skill_dir.name).exists())
                self.assertFalse(_is_link(target / skill_dir.name))

    def test_install_skills_refuses_existing_directory(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp) / "skills"
            existing = target / "start-rust-project"
            existing.mkdir(parents=True)
            marker = existing / "keep.txt"
            marker.write_text("keep", encoding="utf-8")

            result = subprocess.run(
                [sys.executable, str(INSTALL_SKILLS), "--target", str(target)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(result.returncode, 0)
            self.assertTrue(existing.is_dir())
            self.assertFalse(_is_link(existing))
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")


class CheckModuleSizeTests(unittest.TestCase):
    def test_check_module_size_default_limit_and_cfg_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            ok_rs = root / "src" / "ok.rs"
            _write_rs(ok_rs, prod_lines=450, test_lines=100)

            passing = subprocess.run(
                [sys.executable, str(CHECK_MODULE_SIZE)],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(passing.returncode, 0, passing.stderr)

            _write_rs(ok_rs, prod_lines=451, test_lines=100)
            failing = subprocess.run(
                [sys.executable, str(CHECK_MODULE_SIZE)],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(failing.returncode, 0)
            self.assertIn("src/ok.rs has 451 production lines", failing.stderr)

    def test_check_module_size_legacy_ratchet(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            script = root / "check-module-size.py"
            shutil.copy2(CHECK_MODULE_SIZE, script)
            content = script.read_text(encoding="utf-8").replace(
                '# "src/legacy_module.rs": 520,',
                '"src/legacy.rs": 460,',
                1,
            )
            self.assertIn('"src/legacy.rs": 460,', content)
            script.write_text(content, encoding="utf-8")

            legacy_rs = root / "src" / "legacy.rs"
            _write_rs(legacy_rs, prod_lines=460)

            passing = subprocess.run(
                [sys.executable, str(script)],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(passing.returncode, 0, passing.stderr)

            _write_rs(legacy_rs, prod_lines=461)
            failing = subprocess.run(
                [sys.executable, str(script)],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(failing.returncode, 0)
            self.assertIn("legacy ratchet ceiling: 460", failing.stderr)


class TemplateVerifyTests(unittest.TestCase):
    def test_verify_help(self) -> None:
        result = subprocess.run(
            [sys.executable, str(TEMPLATE_VERIFY), "--help"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--quiet", result.stdout)


if __name__ == "__main__":
    unittest.main()
