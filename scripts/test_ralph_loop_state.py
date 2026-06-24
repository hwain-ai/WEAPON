#!/usr/bin/env python3
"""Tests for ralph_loop_state.py."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

MODULE_PATH = Path(__file__).with_name("ralph_loop_state.py")
SPEC = importlib.util.spec_from_file_location("ralph_loop_state", MODULE_PATH)
assert SPEC and SPEC.loader
state = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(state)


class RalphLoopStateTests(unittest.TestCase):
    def run_cli(self, workspace: Path, *args: str) -> dict:
        code = state.main(["--workspace", str(workspace), *args])
        self.assertEqual(code, 0)
        return json.loads(self.output.getvalue())

    def capture(self):
        from contextlib import ExitStack, redirect_stderr, redirect_stdout
        from io import StringIO

        self.output = StringIO()
        self.error_output = StringIO()
        stack = ExitStack()
        stack.enter_context(redirect_stdout(self.output))
        stack.enter_context(redirect_stderr(self.error_output))
        return stack

    def test_init_status_and_next(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                result = self.run_cli(root, "init", "--prompt", "Fix tests", "--max-iterations", "2")
            self.assertTrue(result["active"])
            self.assertEqual(result["iteration"], 1)

            with self.capture():
                result = self.run_cli(root, "next")
            self.assertEqual(result["decision"], "continue")
            self.assertEqual(result["iteration"], 2)

            with self.capture():
                result = self.run_cli(root, "next")
            self.assertEqual(result["decision"], "stop")
            self.assertEqual(result["status"], "max_iterations")
            self.assertTrue((root / ".codex" / "ralph-loop-report.md").exists())

    def test_rejects_second_active_loop_without_force(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                self.run_cli(root, "init", "--prompt", "One")
            with self.capture():
                code = state.main(["--workspace", str(root), "init", "--prompt", "Two"])
            self.assertEqual(code, 1)

    def test_completion_promise_finishes_loop(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                self.run_cli(
                    root,
                    "init",
                    "--prompt",
                    "Build it",
                    "--completion-promise",
                    "TASK COMPLETE",
                )
            with self.capture():
                result = self.run_cli(root, "check-promise", "--text", "<promise> TASK   COMPLETE </promise>")
            self.assertEqual(result["decision"], "stop")
            self.assertTrue(result["promise_matches"])
            self.assertEqual(result["status"], "complete")

    def test_cancel_is_idempotent_for_missing_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.capture():
                result = self.run_cli(root, "cancel")
            self.assertFalse(result["active"])
            self.assertEqual(result["decision"], "none")


if __name__ == "__main__":
    unittest.main()
