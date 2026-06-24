#!/usr/bin/env python3
"""State helper for Ralph Worktree Wave orchestration."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

STATE_VERSION = 1
DEFAULT_MAX_ITERATIONS = 3
DEFAULT_LANE_MAX_ITERATIONS = 5
STATE_DIR = ".codex"
STATE_FILE = "ralph-worktree-wave.local.json"
REPORT_FILE = "ralph-worktree-wave-report.md"
LANE_STATUSES = {
    "pending",
    "running",
    "done",
    "blocked",
    "failed",
    "conflict_risk",
    "merged",
}
FINAL_STATUSES = {"complete", "blocked", "cancelled", "max_iterations"}


class WaveStateError(Exception):
    """Raised when the wave state cannot be read or updated safely."""


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def workspace_root(value: str | None) -> Path:
    root = Path(value or os.getcwd()).expanduser().resolve()
    if not root.exists():
        raise WaveStateError(f"workspace does not exist: {root}")
    if not root.is_dir():
        raise WaveStateError(f"workspace is not a directory: {root}")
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
            raise WaveStateError(f"no Ralph worktree wave state found at {path}")
        return None

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise WaveStateError(f"state file is not valid JSON: {path}: {exc}") from exc

    validate_state(data)
    if require_active and data["status"] != "active":
        raise WaveStateError(f"Ralph worktree wave is not active: status={data['status']}")
    return data


def validate_state(data: dict[str, Any]) -> None:
    if data.get("schema_version") != STATE_VERSION:
        raise WaveStateError("unsupported state schema_version")
    if data.get("plugin") != "ralph-worktree-wave":
        raise WaveStateError("state file does not belong to ralph-worktree-wave")
    if data.get("status") not in {"active", *FINAL_STATUSES}:
        raise WaveStateError("invalid status")
    if not isinstance(data.get("prompt"), str) or not data["prompt"].strip():
        raise WaveStateError("prompt must be a non-empty string")
    if not isinstance(data.get("iteration"), int) or data["iteration"] < 1:
        raise WaveStateError("iteration must be a positive integer")
    if not isinstance(data.get("max_iterations"), int) or data["max_iterations"] < 0:
        raise WaveStateError("max_iterations must be a non-negative integer")
    if not isinstance(data.get("lane_max_iterations"), int) or data["lane_max_iterations"] < 0:
        raise WaveStateError("lane_max_iterations must be a non-negative integer")
    if not isinstance(data.get("lanes"), list):
        raise WaveStateError("lanes must be a list")
    if not isinstance(data.get("history"), list):
        raise WaveStateError("history must be a list")
    seen: set[str] = set()
    for lane in data["lanes"]:
        validate_lane(lane)
        lane_id = lane["id"]
        if lane_id in seen:
            raise WaveStateError(f"duplicate lane id: {lane_id}")
        seen.add(lane_id)


def validate_lane(lane: dict[str, Any]) -> None:
    for key in ("id", "branch", "worktree", "status"):
        if not isinstance(lane.get(key), str) or not lane[key].strip():
            raise WaveStateError(f"lane {key} must be a non-empty string")
    if lane["status"] not in LANE_STATUSES:
        raise WaveStateError(f"invalid lane status: {lane['status']}")
    if "iteration" in lane and (not isinstance(lane["iteration"], int) or lane["iteration"] < 1):
        raise WaveStateError("lane iteration must be a positive integer")


def parse_non_negative(value: int, label: str) -> int:
    if value < 0:
        raise WaveStateError(f"{label} must be 0 or a positive integer")
    return value


def add_event(data: dict[str, Any], event: str, note: str | None = None, lane_id: str | None = None) -> None:
    item: dict[str, Any] = {
        "at": utc_now(),
        "event": event,
        "iteration": data["iteration"],
    }
    if lane_id:
        item["lane_id"] = lane_id
    if note:
        item["note"] = note
    data["history"].append(item)
    data["updated_at"] = item["at"]


def output_status(root: Path, data: dict[str, Any] | None, *, decision: str | None = None) -> dict[str, Any]:
    if data is None:
        return {
            "active": False,
            "state_file": str(state_path(root)),
            "decision": "none",
            "message": "No Ralph worktree wave state found.",
        }
    lane_counts: dict[str, int] = {}
    for lane in data["lanes"]:
        lane_counts[lane["status"]] = lane_counts.get(lane["status"], 0) + 1
    result: dict[str, Any] = {
        "active": data["status"] == "active",
        "status": data["status"],
        "iteration": data["iteration"],
        "max_iterations": data["max_iterations"],
        "lane_max_iterations": data["lane_max_iterations"],
        "completion_promise": data["completion_promise"],
        "verification_command": data["verification_command"],
        "prompt": data["prompt"],
        "lane_counts": lane_counts,
        "lanes": data["lanes"],
        "state_file": str(state_path(root)),
        "last_event": data["history"][-1] if data["history"] else None,
    }
    if decision is not None:
        result["decision"] = decision
    return result


def init_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    existing = load_state(root)
    if existing and existing["status"] == "active" and not args.force:
        raise WaveStateError("an active Ralph worktree wave already exists; use --force to replace it")

    prompt = args.prompt.strip()
    if not prompt:
        raise WaveStateError("--prompt must not be empty")
    verification_command = args.verification_command.strip() if args.verification_command else None
    promise = args.completion_promise.strip() if args.completion_promise else None
    data: dict[str, Any] = {
        "schema_version": STATE_VERSION,
        "plugin": "ralph-worktree-wave",
        "status": "active",
        "prompt": prompt,
        "completion_promise": promise,
        "verification_command": verification_command,
        "iteration": 1,
        "max_iterations": parse_non_negative(args.max_iterations, "--max-iterations"),
        "lane_max_iterations": parse_non_negative(args.lane_max_iterations, "--lane-max-iterations"),
        "lanes": [],
        "started_at": utc_now(),
        "updated_at": utc_now(),
        "history": [],
    }
    add_event(data, "started", "wave initialized")
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


def status_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    return output_status(root, load_state(root))


def find_lane(data: dict[str, Any], lane_id: str) -> dict[str, Any]:
    for lane in data["lanes"]:
        if lane["id"] == lane_id:
            return lane
    raise WaveStateError(f"lane not found: {lane_id}")


def add_lane(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=True)
    assert data is not None
    lane_id = args.id.strip()
    if any(lane["id"] == lane_id for lane in data["lanes"]):
        raise WaveStateError(f"duplicate lane id: {lane_id}")
    lane: dict[str, Any] = {
        "id": lane_id,
        "branch": args.branch.strip(),
        "worktree": args.worktree.strip(),
        "status": args.status,
        "iteration": 1,
        "prompt": args.prompt.strip() if args.prompt else None,
        "test_command": args.test_command.strip() if args.test_command else None,
        "notes": [],
        "updated_at": utc_now(),
    }
    validate_lane(lane)
    if args.note:
        lane["notes"].append({"at": utc_now(), "note": args.note})
    data["lanes"].append(lane)
    add_event(data, "lane_added", args.note, lane_id=lane_id)
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


def update_lane(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=True)
    assert data is not None
    lane = find_lane(data, args.id)
    lane["status"] = args.status
    if args.iteration is not None:
        if args.iteration < 1:
            raise WaveStateError("--iteration must be a positive integer")
        lane["iteration"] = args.iteration
    lane["updated_at"] = utc_now()
    if args.note:
        lane.setdefault("notes", []).append({"at": utc_now(), "note": args.note})
    validate_lane(lane)
    add_event(data, "lane_updated", args.note or f"status={args.status}", lane_id=args.id)
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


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
    add_event(data, "advanced", args.note or "next main iteration")
    atomic_write_json(state_path(root), data)
    return output_status(root, data, decision="continue")


def finish_state(args: argparse.Namespace) -> dict[str, Any]:
    root = workspace_root(args.workspace)
    data = load_state(root, require_active=False)
    if data is None:
        raise WaveStateError("no Ralph worktree wave state found")
    data["status"] = args.status
    add_event(data, args.status, args.note)
    atomic_write_json(state_path(root), data)
    write_report(root, data, args.note or f"Wave marked {args.status}.")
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
        write_report(root, data, args.note or "Wave cancelled.")
    return output_status(root, data, decision="stop")


def write_report(root: Path, data: dict[str, Any], note: str) -> None:
    path = report_path(root)
    path.parent.mkdir(parents=True, exist_ok=True)
    counts: dict[str, int] = {}
    for lane in data["lanes"]:
        counts[lane["status"]] = counts.get(lane["status"], 0) + 1
    lines = [
        "# Ralph Worktree Wave Report",
        "",
        f"- Status: {data['status']}",
        f"- Main iteration: {data['iteration']}",
        f"- Max iterations: {data['max_iterations']}",
        f"- Lane max iterations: {data['lane_max_iterations']}",
        f"- Completion promise: {data['completion_promise'] or 'none'}",
        f"- Verification command: {data['verification_command'] or 'none'}",
        f"- Updated at: {data['updated_at']}",
        f"- Note: {note}",
        "",
        "## Lane Counts",
        "",
    ]
    if counts:
        for status, count in sorted(counts.items()):
            lines.append(f"- {status}: {count}")
    else:
        lines.append("- none")
    lines.extend(["", "## Lanes", ""])
    for lane in data["lanes"]:
        lines.append(f"- {lane['id']}: {lane['status']} ({lane['branch']} at {lane['worktree']})")
    lines.extend(["", "## Recent Events", ""])
    for item in data["history"][-10:]:
        lane_text = f" lane {item['lane_id']}" if item.get("lane_id") else ""
        note_text = f" - {item['note']}" if item.get("note") else ""
        lines.append(f"- {item['at']} iteration {item['iteration']}{lane_text}: {item['event']}{note_text}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage Ralph Worktree Wave state.")
    parser.add_argument("--workspace", help="Parent workspace root. Defaults to current directory.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    init = subparsers.add_parser("init", help="Create a Ralph Worktree Wave state file.")
    init.add_argument("--prompt", required=True)
    init.add_argument("--completion-promise")
    init.add_argument("--max-iterations", type=int, default=DEFAULT_MAX_ITERATIONS)
    init.add_argument("--lane-max-iterations", type=int, default=DEFAULT_LANE_MAX_ITERATIONS)
    init.add_argument("--verification-command")
    init.add_argument("--force", action="store_true")
    init.set_defaults(func=init_state)

    status = subparsers.add_parser("status", help="Print current wave state.")
    status.set_defaults(func=status_state)

    add = subparsers.add_parser("add-lane", help="Register a lane.")
    add.add_argument("--id", required=True)
    add.add_argument("--branch", required=True)
    add.add_argument("--worktree", required=True)
    add.add_argument("--prompt")
    add.add_argument("--test-command")
    add.add_argument("--status", choices=sorted(LANE_STATUSES), default="pending")
    add.add_argument("--note")
    add.set_defaults(func=add_lane)

    update = subparsers.add_parser("update-lane", help="Update a lane status.")
    update.add_argument("--id", required=True)
    update.add_argument("--status", choices=sorted(LANE_STATUSES), required=True)
    update.add_argument("--iteration", type=int)
    update.add_argument("--note")
    update.set_defaults(func=update_lane)

    next_cmd = subparsers.add_parser("next", help="Advance the main wave iteration.")
    next_cmd.add_argument("--note")
    next_cmd.set_defaults(func=next_iteration)

    finish = subparsers.add_parser("finish", help="Finish the wave.")
    finish.add_argument("--status", choices=["complete", "blocked", "max_iterations"], default="complete")
    finish.add_argument("--note")
    finish.set_defaults(func=finish_state)

    cancel = subparsers.add_parser("cancel", help="Cancel an active wave.")
    cancel.add_argument("--note")
    cancel.set_defaults(func=cancel_state)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        result = args.func(args)
    except WaveStateError as exc:
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps({"ok": True, **result}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
