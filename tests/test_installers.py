"""Tests for scripts/install.ps1, scripts/install.sh, and scripts/verify_repo.py."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import verify_repo  # noqa: E402


class TestInstallers(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.target = Path(self.tmp.name) / "consumer-project"
        self.target.mkdir()

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_verify_repo_passes(self) -> None:
        self.assertEqual(verify_repo.verify(REPO_ROOT), [])

    def test_ps1_rejects_self_target(self) -> None:
        if not shutil.which("pwsh") and not shutil.which("powershell"):
            self.skipTest("PowerShell not available")
        shell = shutil.which("pwsh") or "powershell"
        proc = subprocess.run(
            [shell, "-NoProfile", "-File", str(REPO_ROOT / "scripts" / "install.ps1"), "-Target", str(REPO_ROOT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(proc.returncode, 0)

    def test_ps1_install_and_safe_overwrite(self) -> None:
        if not shutil.which("pwsh") and not shutil.which("powershell"):
            self.skipTest("PowerShell not available")
        shell = shutil.which("pwsh") or "powershell"

        # Initial clean install
        proc = subprocess.run(
            [shell, "-NoProfile", "-File", str(REPO_ROOT / "scripts" / "install.ps1"), "-Target", str(self.target)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((self.target / "CLAUDE.md").is_file())
        self.assertTrue((self.target / ".claude" / "skills" / "unslop-mind" / "SKILL.md").is_file())
        self.assertTrue((self.target / ".agents" / "skills" / "unslop-mind" / "SKILL.md").is_file())
        self.assertFalse((self.target / "skills" / "unslop-mind" / "SKILL.md").exists())

        # Second run without -Force must refuse to overwrite
        (self.target / "CLAUDE.md").write_text("custom rules", encoding="utf-8")
        proc2 = subprocess.run(
            [shell, "-NoProfile", "-File", str(REPO_ROOT / "scripts" / "install.ps1"), "-Target", str(self.target)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(proc2.returncode, 0)
        self.assertEqual((self.target / "CLAUDE.md").read_text(encoding="utf-8"), "custom rules")

        # -Backup preserves old file as .bak and updates
        proc3 = subprocess.run(
            [shell, "-NoProfile", "-File", str(REPO_ROOT / "scripts" / "install.ps1"), "-Target", str(self.target), "-Backup"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc3.returncode, 0, proc3.stderr)
        self.assertEqual((self.target / "CLAUDE.md.bak").read_text(encoding="utf-8"), "custom rules")

    def test_ps1_single_agent_filter(self) -> None:
        if not shutil.which("pwsh") and not shutil.which("powershell"):
            self.skipTest("PowerShell not available")
        shell = shutil.which("pwsh") or "powershell"
        sub_target = Path(self.tmp.name) / "claude-only"
        proc = subprocess.run(
            [
                shell,
                "-NoProfile",
                "-File",
                str(REPO_ROOT / "scripts" / "install.ps1"),
                "-Target",
                str(sub_target),
                "-Agent",
                "claude",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertTrue((sub_target / "CLAUDE.md").is_file())
        self.assertTrue((sub_target / ".claude" / "skills" / "unslop-mind" / "SKILL.md").is_file())
        self.assertFalse((sub_target / "AGENTS.md").exists())

    def _assert_backups_keep_original(self, cmd: list[str]) -> None:
        (self.target / "CLAUDE.md").write_text("original", encoding="utf-8")
        for edit in (None, "second edit"):
            if edit:
                (self.target / "CLAUDE.md").write_text(edit, encoding="utf-8")
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual((self.target / "CLAUDE.md.bak").read_text(encoding="utf-8"), "original")
        self.assertEqual((self.target / "CLAUDE.md.bak.1").read_text(encoding="utf-8"), "second edit")

    def test_ps1_second_backup_keeps_original(self) -> None:
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell not available")
        script = str(REPO_ROOT / "scripts" / "install.ps1")
        self._assert_backups_keep_original(
            [shell, "-NoProfile", "-File", script, "-Target", str(self.target), "-Backup"]
        )

    def test_sh_second_backup_keeps_original(self) -> None:
        # On Windows "bash" may resolve to WSL, which cannot read Windows paths.
        if sys.platform == "win32" or not shutil.which("bash"):
            self.skipTest("bash test runs on Linux/macOS")
        script = str(REPO_ROOT / "scripts" / "install.sh")
        self._assert_backups_keep_original(["bash", script, str(self.target), "--backup"])

    def _link_dir(self, src: Path, dst: Path) -> None:
        if sys.platform == "win32":  # a junction needs no administrator rights
            subprocess.run(["cmd", "/c", "mklink", "/J", str(dst), str(src)], check=True, capture_output=True)
        else:
            os.symlink(src, dst)

    def _assert_refused_without_writing(self, cmd: list[str]) -> None:
        before = sorted(self.target.rglob("*"))
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
        self.assertNotEqual(proc.returncode, 0, proc.stdout)
        self.assertEqual(sorted(self.target.rglob("*")), before)

    def _check_unsafe_targets(self, base: list[str], force: str) -> None:
        outside = Path(self.tmp.name) / "outside"
        outside.mkdir()

        with self.subTest("existing later file"):
            path = self.target / ".github" / "copilot-instructions.md"
            path.parent.mkdir()
            path.write_text("mine", encoding="utf-8")
            self._assert_refused_without_writing(base)
            shutil.rmtree(path.parent)

        with self.subTest("linked folder"):
            self._link_dir(outside, self.target / ".claude")
            self._assert_refused_without_writing([*base, force])
            self.assertEqual(list(outside.iterdir()), [])
            (self.target / ".claude").rmdir() if sys.platform == "win32" else (self.target / ".claude").unlink()

        with self.subTest("folder where a file goes"):
            (self.target / "GEMINI.md").mkdir()
            self._assert_refused_without_writing([*base, force])
            (self.target / "GEMINI.md").rmdir()

        with self.subTest("file where a folder goes"):
            (self.target / ".cursor").write_text("x", encoding="utf-8")
            self._assert_refused_without_writing([*base, force])
            (self.target / ".cursor").unlink()

        if sys.platform != "win32":  # file symlinks need administrator rights on Windows
            with self.subTest("linked file"):
                (outside / "rules.md").write_text("mine", encoding="utf-8")
                os.symlink(outside / "rules.md", self.target / "GEMINI.md")
                self._assert_refused_without_writing([*base, force])
                self.assertEqual((outside / "rules.md").read_text(encoding="utf-8"), "mine")

    def test_ps1_refuses_unsafe_targets(self) -> None:
        shell = shutil.which("pwsh") or shutil.which("powershell")
        if not shell:
            self.skipTest("PowerShell not available")
        script = str(REPO_ROOT / "scripts" / "install.ps1")
        self._check_unsafe_targets([shell, "-NoProfile", "-File", script, "-Target", str(self.target)], "-Force")

    def test_sh_refuses_unsafe_targets(self) -> None:
        if sys.platform == "win32" or not shutil.which("bash"):
            self.skipTest("bash test runs on Linux/macOS")
        script = str(REPO_ROOT / "scripts" / "install.sh")
        self._check_unsafe_targets(["bash", script, str(self.target)], "--force")


if __name__ == "__main__":
    unittest.main()
