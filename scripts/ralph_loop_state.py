#!/usr/bin/env python3
"""State helper for the Codex Ralph Loop plugin."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATE_VERSION = 1
DEFAULT_MAX_ITERATIONS = 20
STATE_DIR = ".codex"
STATE_FILE = "ralph-loop.local.json"
REPORT_FILE = "ralph-loop-report.md"


class RalphStateError(Exception):
    """Raised when the Ralph state cannot be read or updated safely."""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def workspace_root(value: str | None) -> Path:
    root = Path(value or os.getcwd()).expanduser().resolve()
    if not root.exists():
        raise RalphStateError(f"workspace does not exist: {root}")
    if not root.is_dir():
        raise RalphStateError(f"workspace is not a directory: {root}")
    return root


def state_path(root: Path) -> Path:
    return root / STATE_DIR / STATE_FILE


def report_path(root: Path) -> Path:
    return root / STATE_DIR / REPORT_FILE


def atomic_write_json(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            json.dump(data, handle, indent=2, sort_keys=True)
            handle.write("\n")
        try:
            os.replace(temp_name, path)
        except PermissionError:
            if path.exists():
                path.unlink()
            os.replace(temp_name, path)
    finally:
        if os.path.exists(temp_name):
            os.unlink(temp_name)


def load_state(root: Path, *, require_active: bool = False) -> dict[str, Any] | None:
    path = state_path(root)
    if not path.exists():
        if require_active:
            raise RalphStateError(f"no Ralph loop state found at {path}")
        return None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise RalphStateError(f"state file is not valid JSON: {path}: {exc}") from exc

    validate_state(data)
    if require_active and data["status"] != "active":
        raise RalphStateError(f"Ralph loop is not active: status={data['status']}")
    return data


def validate_state(data: dict[str, Any]) -> None:
    if data.get("schema_version") != STATE_VERSION:
        raise RalphStateError("unsupported state schema_version")
    if data.get("plugin") != "ralph-loop":
        raise RalphStateError("state file does not belong to ralph-loop")
    if data.get("status") not in {"active", "complete", "cancelled", "max_iterations", "blocked"}:
        raise RalphStateError("invalid status")
    if not isinstance(data.get("prompt"), str) or not data["prompt"].strip():
        raise RalphStateError("prompt must be a non-empty string")
    if not isinstance(data.get("iteration"), int) or data["iteration"] < 1:
        raise RalphStateError("iteration must be a positive integer")
    if not isinstance(data.get("max_iterations"), int) or data["max_iterations"] < 0:
        raise RalphStateError("max_iterations must be a non-negative integer")
    promise = data.get("completion_promise")
    if promise is not None and (not isinstance(promise, str) or not promise.strip()):
        raise RalphStateError("completion_promise must be null or a non-empty string")
    if not isinstance(data.get("history"), list):
        raise RalphStateError("history must be a list")


def add_event(data: dict[str, Any], event: str, note: str | None = None) -> None:
    item: dict[str, Any] = {
        "at": utc_now(),
        "event": event,
        "iteration": data["iteration"],
    }
    if note:
        item["note"] = note
    data["history"].append(item)
    data["updated_at"] = item["at"]


def parse_max_iterations(value: int) -> int:
    if value < 0:
        raise RalphStateError("--max-iterations must be 0 or a positive integer")
    return value


def init_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    existing = load_state(root)
    if existing and existing["status"] == "active" and not args.force:
        raise RalphStateError("an active Ralph loop already exists; use --force to replace it")

    prompt = args.prompt.strip()
    if not prompt:
        raise RalphStateError("--prompt must not be empty")

    promise = args.completion_promise.strip() if args.completion_promise else None
    data: dict[str, Any] = {
        "schema_version": STATE_VERSION,
        "plugin": "ralph-loop",
        "status": "active",
        "prompt": prompt,
        "iteration": 1,
        "max_iterations": parse_max_iterations(args.max_iterations),
        "completion_promise": promise,
        "started_at": utc_now(),
        "updated_at": utc_now(),
        "history": [],
    }
    add_event(data, "started", "loop initialized")
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


def output_status(root: Path, data: dict[str, Any] | None, *, decision: str | None = None) -> dict[str, Any]:
    if data is None:
        return {
            "active": False,
            "state_file": str(state_path(root)),
            "decision": "none",
            "message": "No Ralph loop state found.",
        }

    result: dict[str, Any] = {
        "active": data["status"] == "active",
        "status": data["status"],
        "iteration": data["iteration"],
        "max_iterations": data["max_iterations"],
        "completion_promise": data["completion_promise"],
        "prompt": data["prompt"],
        "state_file": str(state_path(root)),
        "last_event": data["history"][-1] if data["history"] else None,
    }
    if decision is not None:
        result["decision"] = decision
    return result


def status_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    return output_status(root, load_state(root))


def next_iteration(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=True)
    assert data is not None

    max_iterations = data["max_iterations"]
    if max_iterations > 0 and data["iteration"] >= max_iterations:
        data["status"] = "max_iterations"
        add_event(data, "stopped", f"max_iterations reached: {max_iterations}")
        atomic_write_json(state_path(root), data)
        write_report(root, data, "Max iterations reached.")
        return output_status(root, data, decision="stop")

    data["iteration"] += 1
    add_event(data, "advanced", args.note or "next iteration")
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


PROMISE_RE = re.compile(r"<promise>(.*?)</promise>", re.DOTALL)


def normalize_promise(value: str) -> str:
    return " ".join(value.strip().split())


def extract_promise(text: str) -> str | None:
    match = PROMISE_RE.search(text)
    if not match:
        return None
    return normalize_promise(match.group(1))


def check_promise(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=True)
    assert data is not None

    expected = data.get("completion_promise")
    if not expected:
        return {
            **output_status(root, data, decision="continue"),
            "promise_detected": None,
            "promise_matches": False,
            "message": "No completion promise is configured.",
        }

    text = args.text
    if args.file:
        text = Path(args.file).read_text(encoding="utf-8")
    if text is None:
        raise RalphStateError("provide --text or --file")

    detected = extract_promise(text)
    matches = detected == normalize_promise(expected)
    if matches and not args.no_finish:
        data["status"] = "complete"
        add_event(data, "completed", f"matched completion promise: {expected}")
        atomic_write_json(state_path(root), data)
        write_report(root, data, f"Completion promise matched: {expected}")

    return {
        **output_status(root, data, decision="stop" if matches else "continue"),
        "promise_detected": detected,
        "promise_matches": matches,
    }


def finish_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=False)
    if data is None:
        raise RalphStateError("no Ralph loop state found")
    data["status"] = args.status
    add_event(data, args.status, args.note)
    atomic_write_json(state_path(root), data)
    write_report(root, data, args.note or f"Loop marked {args.status}.")
    return output_status(root, data, decision="stop")


def cancel_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root)
    if data is None:
        return output_status(root, None, decision="none")
    if data["status"] == "active":
        data["status"] = "cancelled"
        add_event(data, "cancelled", args.note or "cancelled")
        atomic_write_json(state_path(root), data)
        write_report(root, data, args.note or "Loop cancelled.")
    return output_status(root, data, decision="stop")


def write_report(root: Path, data: dict[str, Any], note: str) -> None:
    path = report_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# Ralph Loop Report",
        "",
        f"- Status: {data['status']}",
        f"- Iteration: {data['iteration']}",
        f"- Max iterations: {data['max_iterations']}",
        f"- Completion promise: {data['completion_promise'] or 'none'}",
        f"- Updated at: {data['updated_at']}",
        f"- Note: {note}",
        "",
        "## Prompt",
        "",
        data["prompt"],
        "",
        "## Recent Events",
        "",
    ]
    for item in data["history"][-10:]:
        note_text = f" - {item['note']}" if item.get("note") else ""
        lines.append(f"- {item['at']} iteration {item['iteration']}: {item['event']}{note_text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage Codex Ralph Loop state.")
    parser.add_argument("--workspace", help="Workspace root. Defaults to current directory.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Create a Ralph loop state file.")
    init.add_argument("--prompt", required=True, help="Prompt repeated on each iteration.")
    init.add_argument("--max-iterations", type=int, default=DEFAULT_MAX_ITERATIONS)
    init.add_argument("--completion-promise")
    init.add_argument("--force", action="store_true", help="Replace an active loop.")
    init.set_defaults(func=init_state)

    status = subparsers.add_parser("status", help="Print current state.")
    status.set_defaults(func=status_state)

    next_cmd = subparsers.add_parser("next", help="Advance to the next iteration.")
    next_cmd.add_argument("--note")
    next_cmd.set_defaults(func=next_iteration)

    check = subparsers.add_parser("check-promise", help="Check assistant output for the completion promise.")
    check.add_argument("--text")
    check.add_argument("--file")
    check.add_argument("--no-finish", action="store_true")
    check.set_defaults(func=check_promise)

    finish = subparsers.add_parser("finish", help="Mark a loop finished.")
    finish.add_argument("--status", choices=["complete", "blocked", "max_iterations"], default="complete")
    finish.add_argument("--note")
    finish.set_defaults(func=finish_state)

    cancel = subparsers.add_parser("cancel", help="Cancel an active loop.")
    cancel.add_argument("--note")
    cancel.set_defaults(func=cancel_state)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except RalphStateError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
