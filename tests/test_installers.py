"""Tests for scripts/install.ps1, scripts/install.sh, and scripts/verify_repo.py."""

from __future__ import annotations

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


if __name__ == "__main__":
    unittest.main()
