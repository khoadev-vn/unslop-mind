"""Tests for scripts/unslop.py (audit, trace, doctor)."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import unslop  # noqa: E402


SAMPLE_SLOP_DIFF = """diff --git a/src/a.py b/src/a.py
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/src/a.py
@@ -0,0 +1,5 @@
+def run():
+    print("debug")
+    try:
+        return 1
+    except Exception: pass
diff --git a/src/b.ts b/src/b.ts
new file mode 100644
index 0000000..1111111
--- /dev/null
+++ b/src/b.ts
@@ -0,0 +1,3 @@
+// TODO: wire real handler
+console.log("hi");
+try { x(); } catch (e) {}
diff --git a/src/c.py b/src/c.py
new file mode 100644
--- /dev/null
+++ b/src/c.py
@@ -0,0 +1 @@
+x = 1
diff --git a/src/d.py b/src/d.py
new file mode 100644
--- /dev/null
+++ b/src/d.py
@@ -0,0 +1 @@
+y = 2
"""


class TestUnslopCLI(unittest.TestCase):
    def test_parse_unified_diff_catches_slop_signals(self) -> None:
        report = unslop.parse_unified_diff(SAMPLE_SLOP_DIFF)
        codes = {f.code for f in report.findings}
        self.assertIn("SILENT-CATCH-PY", codes)
        self.assertIn("SILENT-CATCH-JS", codes)
        self.assertIn("DEBUG-LOG", codes)
        self.assertIn("UNFINISHED-MARKER", codes)
        self.assertIn("FILE-SPRAWL", codes)

    def test_parse_clean_diff_has_zero_findings(self) -> None:
        clean_diff = """diff --git a/src/app.py b/src/app.py
index 1111111..2222222 100644
--- a/src/app.py
+++ b/src/app.py
@@ -1,2 +1,3 @@
 def add(a: int, b: int) -> int:
+    # Explicit pure helper
     return a + b
"""
        report = unslop.parse_unified_diff(clean_diff)
        self.assertEqual(report.findings, [])
        self.assertEqual(report.files_changed, 1)

    def test_validate_stream_trace(self) -> None:
        valid = (
            "[DATA]   OrderStatus = pending | paid\n"
            "[CUT]    One 20-line function, no factory\n"
            "[INVERT] Guard duplicate webhook with idempotency key\n"
            "[GROUND] Reuse withTx() in src/db/tx.ts\n"
            "[PROOF]  Run unit test for double submit\n"
        )
        ok, issues = unslop.validate_stream_trace(valid)
        self.assertTrue(ok, issues)

        invalid = "[DATA]   ok\n[CUT]    \n"
        ok2, issues2 = unslop.validate_stream_trace(invalid)
        self.assertFalse(ok2)
        self.assertTrue(any("[INVERT]" in i for i in issues2))
        self.assertTrue(any("[CUT]" in i for i in issues2))

    def test_doctor_on_empty_and_repo_root(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rc_empty = unslop.main(["doctor", tmp, "--strict"])
            self.assertEqual(rc_empty, 1)

        rows = unslop.check_doctor(REPO_ROOT)
        active = {rel for _, rel, status in rows if status == "OK"}
        self.assertIn("CLAUDE.md", active)
        self.assertIn("AGENTS.md", active)
        self.assertIn("GEMINI.md", active)

    def test_audit_cli_on_temp_git_repo_strict(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            subprocess.run(["git", "init", "-b", "main"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.email", "t@example.com"], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "config", "user.name", "Tester"], cwd=repo, check=True, capture_output=True)
            f = repo / "app.py"
            f.write_text("def ok():\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-m", "init"], cwd=repo, check=True, capture_output=True)

            f.write_text("def ok():\n    print('leftover')\n    return 1\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=repo, check=True, capture_output=True)
            rc = unslop.main(["audit", str(repo), "--staged", "--strict"])
            self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
