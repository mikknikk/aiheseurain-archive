#!/usr/bin/env python3
"""Audit every archived task's monitor identity without changing archived data."""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
YEAR_RE = re.compile(r"^\\d{4}$")
MONTH_RE = re.compile(r"^(0[1-9]|1[0-2])$")
MONITOR_RE = re.compile(r"^[a-z0-9]+(?:[-_][a-z0-9]+)*$")


def main():
    errors = []
    task_dirs = []
    metadata_count = 0

    for year_dir in sorted(ROOT.iterdir()):
        if not year_dir.is_dir() or not YEAR_RE.fullmatch(year_dir.name):
            continue
        for month_dir in sorted(year_dir.iterdir()):
            if not month_dir.is_dir() or not MONTH_RE.fullmatch(month_dir.name):
                continue
            for task_dir in sorted(month_dir.iterdir()):
                if task_dir.is_dir():
                    task_dirs.append(task_dir)

    for task_dir in task_dirs:
        metadata_path = task_dir / "metadata.json"
        if not metadata_path.is_file():
            errors.append(f"{task_dir.relative_to(ROOT)}: metadata.json missing")
            continue
        try:
            metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
        except Exception as exc:
            errors.append(f"{metadata_path.relative_to(ROOT)}: invalid JSON: {exc}")
            continue
        metadata_count += 1

        task_id = metadata.get("task_id")
        topic_id = metadata.get("topic_id")
        task_type_id = metadata.get("task_type_id")
        monitor_id = metadata.get("monitor_id")

        if task_id and task_id != task_dir.name:
            errors.append(f"{metadata_path.relative_to(ROOT)}: task_id does not match directory")
        if not topic_id or not task_type_id:
            errors.append(f"{metadata_path.relative_to(ROOT)}: topic_id/task_type_id missing")
        if not isinstance(monitor_id, str) or not MONITOR_RE.fullmatch(monitor_id):
            errors.append(f"{metadata_path.relative_to(ROOT)}: monitor_id missing or invalid")
            continue

        expected_prefix = f"{topic_id}_{task_type_id}"
        if monitor_id != expected_prefix and not monitor_id.startswith(expected_prefix + "_"):
            errors.append(
                f"{metadata_path.relative_to(ROOT)}: monitor_id {monitor_id!r} "
                f"does not belong to {topic_id}/{task_type_id}"
            )

    print(f"Archived task directories: {len(task_dirs)}")
    print(f"Metadata files validated: {metadata_count}")
    print(f"Errors: {len(errors)}")
    for error in errors[:100]:
        print(f"ERROR: {error}")
    if len(errors) > 100:
        print(f"... and {len(errors) - 100} more errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
