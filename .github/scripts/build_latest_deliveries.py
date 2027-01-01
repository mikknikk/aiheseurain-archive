#!/usr/bin/env python3
"""Build a deterministic index of the latest completed delivery per monitor."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HELSINKI = ZoneInfo("Europe/Helsinki")
YEAR_MONTH = __import__("re").compile(r"^\d{4}/(0[1-9]|1[0-2])$")


def read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        raise ValueError(f"Cannot read valid JSON from {path}: {exc}") from exc


def completion_times(root: Path) -> dict[str, str]:
    """Read completion-marker commit times in one Git operation."""
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "log", "--format=%cI%x09%H", "--name-only", "--", ":(glob)**/task-completed"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return {}

    times: dict[str, str] = {}
    current_time: str | None = None
    for line in result.stdout.splitlines():
        if "\t" in line:
            current_time = line.split("\t", 1)[0].strip()
        elif line.endswith("/task-completed") and current_time:
            # git log is newest-first; retain the first occurrence per marker.
            times.setdefault(line.strip(), current_time)
    return times


def completion_time(
    root: Path,
    task_dir: Path,
    metadata: dict,
    snapshot: dict,
    marker_times: dict[str, str],
) -> str | None:
    relative_marker = (task_dir / "task-completed").relative_to(root).as_posix()
    value = marker_times.get(relative_marker)
    if value:
        try:
            parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
            return parsed.astimezone(HELSINKI).isoformat()
        except ValueError:
            pass

    # Legacy fallback only. New deliveries should always have a committed
    # completion marker, whose Git commit time is the authoritative value.
    for value in (metadata.get("period_end"), snapshot.get("completed_at")):
        if isinstance(value, str):
            try:
                parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if parsed.tzinfo is not None:
                    return parsed.astimezone(HELSINKI).isoformat()
            except ValueError:
                continue
    return None

def collect_latest(root: Path) -> dict:
    latest: dict[str, dict] = {}
    completed_count = 0
    marker_times = completion_times(root)

    for year_dir in sorted(root.iterdir()):
        if not year_dir.is_dir() or not year_dir.name.isdigit() or len(year_dir.name) != 4:
            continue
        for month_dir in sorted(year_dir.iterdir()):
            if not month_dir.is_dir() or not month_dir.name.isdigit() or len(month_dir.name) != 2:
                continue
            if not 1 <= int(month_dir.name) <= 12:
                continue
            for task_dir in sorted(month_dir.iterdir()):
                if not task_dir.is_dir() or not (task_dir / "task-completed").is_file():
                    continue

                metadata = read_json(task_dir / "metadata.json")
                snapshot = read_json(task_dir / ".task.json")
                publication = read_json(task_dir / ".publication.json") if (task_dir / ".publication.json").is_file() else {}

                topic_id = metadata.get("topic_id") or snapshot.get("topic_id") or publication.get("topic_id")
                task_type_id = metadata.get("task_type_id") or snapshot.get("task_type_id") or publication.get("task_type_id")
                monitor_id = (
                    metadata.get("monitor_id")
                    or snapshot.get("monitor_id")
                    or publication.get("monitor_id")
                )
                if not monitor_id and topic_id and task_type_id:
                    profiles = snapshot.get("profiles") or []
                    monitor_id = "_".join([topic_id, task_type_id, *profiles]) if profiles else f"{topic_id}-{task_type_id}"
                if not isinstance(monitor_id, str) or not monitor_id.strip():
                    print(f"WARNING: skipping {task_dir}: monitor_id missing", file=sys.stderr)
                    continue

                completed_at = completion_time(root, task_dir, metadata, snapshot, marker_times)
                if completed_at is None:
                    print(f"WARNING: completion time unavailable for {task_dir}", file=sys.stderr)

                relative = task_dir.relative_to(root).as_posix()
                state_files = {
                    name: f"{relative}/{name}"
                    for name in ("events.json", "screenings.json", "tv-broadcasts.json")
                    if (task_dir / name).is_file()
                }
                entry = {
                    "monitor_id": monitor_id,
                    "topic_id": topic_id,
                    "task_type_id": task_type_id,
                    "profile_ids": snapshot.get("profiles") if isinstance(snapshot.get("profiles"), list) else [],
                    "task_id": task_dir.name,
                    "archive_path": relative,
                    "completed_at": completed_at,
                    "state_files": state_files,
                }
                completed_count += 1
                current = latest.get(monitor_id)
                # Compare parsed instants, not strings with differing offsets.
                def sort_key(item: dict) -> tuple:
                    value = item.get("completed_at")
                    if not value:
                        return (0, "")
                    try:
                        return (1, datetime.fromisoformat(value).timestamp())
                    except (TypeError, ValueError, OverflowError):
                        return (0, "")
                if current is None or sort_key(entry) > sort_key(current):
                    latest[monitor_id] = entry

    ordered = dict(sorted(latest.items(), key=lambda pair: pair[0]))
    timestamps = [entry["completed_at"] for entry in ordered.values() if entry["completed_at"]]
    updated_at = max(timestamps, key=lambda value: datetime.fromisoformat(value).timestamp()) if timestamps else None
    return {
        "schema_version": "1.0",
        "updated_at": updated_at,
        "completed_delivery_count": completed_count,
        "monitor_count": len(ordered),
        "monitors": ordered,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-root", type=Path, default=Path("."))
    parser.add_argument("--output", type=Path, default=Path("latest-deliveries.json"))
    args = parser.parse_args()
    root = args.archive_root.resolve()
    output = args.output.resolve()
    index = collect_latest(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(index, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Indexed {index['completed_delivery_count']} completed deliveries across {index['monitor_count']} monitors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
