#!/usr/bin/env python3
"""Tests for ralph_worktree_wave_state.py."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("ralph_worktree_wave_state.py")
SPEC = importlib.util.spec_from_file_location("ralph_worktree_wave_state", MODULE_PATH)
assert SPEC and SPEC.loader
state = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(state)


class RalphWorktreeWaveStateTests(unittest.TestCase):
    def capture(self):
        from contextlib import ExitStack, redirect_stderr, redirect_stdout
        from io import StringIO

        self.output = StringIO()
        self.error_output = StringIO()
        stack = ExitStack()
        stack.enter_context(redirect_stdout(self.output))
        stack.enter_context(redirect_stderr(self.error_output))
        return stack

    def run_cli(self, workspace: Path, *args: str) -> dict:
        code = state.main(["--workspace", str(workspace), *args])
        self.assertEqual(code, 0)
        return json.loads(self.output.getvalue())

    def test_init_add_update_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                result = self.run_cli(
                    root,
                    "init",
                    "--prompt",
                    "Fix all tests",
                    "--completion-promise",
                    "ALL TESTS GREEN",
                    "--max-iterations",
                    "2",
                    "--lane-max-iterations",
                    "4",
                    "--verification-command",
                    "npm test",
                )
            self.assertTrue(result["active"])
            self.assertEqual(result["iteration"], 1)
            self.assertEqual(result["lane_max_iterations"], 4)

            with self.capture():
                result = self.run_cli(
                    root,
                    "add-lane",
                    "--id",
                    "auth",
                    "--branch",
                    "ralph/auth",
                    "--worktree",
                    ".worktrees/ralph-auth",
                    "--prompt",
                    "Fix auth tests",
                    "--test-command",
                    "npm test -- auth",
                )
            self.assertEqual(result["lane_counts"], {"pending": 1})

            with self.capture():
                result = self.run_cli(root, "update-lane", "--id", "auth", "--status", "merged")
            self.assertEqual(result["lane_counts"], {"merged": 1})

    def test_rejects_duplicate_lane(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                self.run_cli(root, "init", "--prompt", "Fix all tests")
            with self.capture():
                self.run_cli(root, "add-lane", "--id", "docs", "--branch", "ralph/docs", "--worktree", ".worktrees/docs")
            with self.capture():
                code = state.main(
                    [
                        "--workspace",
                        str(root),
                        "add-lane",
                        "--id",
                        "docs",
                        "--branch",
                        "ralph/docs-2",
                        "--worktree",
                        ".worktrees/docs-2",
                    ]
                )
            self.assertEqual(code, 1)

    def test_next_stops_at_max_iterations_and_writes_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                self.run_cli(root, "init", "--prompt", "Fix all tests", "--max-iterations", "1")
            with self.capture():
                result = self.run_cli(root, "next")
            self.assertEqual(result["decision"], "stop")
            self.assertEqual(result["status"], "max_iterations")
            self.assertTrue((root / ".codex" / "ralph-worktree-wave-report.md").exists())

    def test_cancel_is_idempotent_for_missing_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                result = self.run_cli(root, "cancel")
            self.assertFalse(result["active"])
            self.assertEqual(result["decision"], "none")


if __name__ == "__main__":
    unittest.main()
