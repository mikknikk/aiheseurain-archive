#!/usr/bin/env python3
"""Generate static JSON views of the Aiheseurain archive for Valvomo."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from email.utils import parsedate_to_datetime
from pathlib import Path
from zoneinfo import ZoneInfo

HELSINKI = ZoneInfo("Europe/Helsinki")


def read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
        return value if isinstance(value, dict) else {}
    except (OSError, json.JSONDecodeError) as exc:
        print(f"WARNING: Cannot read {path}: {exc}", file=sys.stderr)
        return {}


def iso_from_rfc822(value: str | None) -> str | None:
    if not value:
        return None
    try:
        parsed = parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=HELSINKI)
        return parsed.isoformat()
    except (TypeError, ValueError, OverflowError):
        return None


def count_screenings(path: Path) -> int | None:
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"WARNING: Cannot read {path}: {exc}", file=sys.stderr)
        return None

    if isinstance(data, list):
        return len(data)
    if isinstance(data, dict):
        for key in ("screenings", "events", "results", "items"):
            value = data.get(key)
            if isinstance(value, list):
                return len(value)
        return len(data) if data else 0
    return None


def collect_tasks(archive_root: Path) -> list[dict]:
    tasks: list[dict] = []

    for year_dir in sorted(archive_root.iterdir() if archive_root.exists() else []):
        if not year_dir.is_dir() or not year_dir.name.isdigit() or len(year_dir.name) != 4:
            continue
        for month_dir in sorted(year_dir.iterdir()):
            if not month_dir.is_dir() or not month_dir.name.isdigit():
                continue
            for task_dir in sorted(month_dir.iterdir()):
                if not task_dir.is_dir():
                    continue

                publication = read_json(task_dir / ".publication.json")
                metadata = read_json(task_dir / "metadata.json")
                failure = read_json(task_dir / ".failure.json")
                task_snapshot = read_json(task_dir / ".task.json")
                task_id = str(publication.get("task_id") or task_dir.name)
                topic_id = str(
                    publication.get("topic_id")
                    or metadata.get("topic_id")
                    or failure.get("topic_id")
                    or task_snapshot.get("topic_id")
                    or ""
                )
                task_type_id = str(
                    publication.get("task_type_id")
                    or metadata.get("task_type_id")
                    or failure.get("task_type_id")
                    or task_snapshot.get("task_type_id")
                    or ""
                )
                has_report = (task_dir / "item.xml").is_file()
                has_no_report = (task_dir / "no-report").is_file()
                completed = (task_dir / "task-completed").is_file()

                failed = (task_dir / "task-failed").is_file()

                if failed:
                    result = "failed"
                    status = "failed"
                elif has_report:
                    result = "report"
                    status = "completed" if completed else "incomplete"
                elif has_no_report:
                    result = "no-report"
                    status = "completed" if completed else "incomplete"
                else:
                    result = "unknown"
                    status = "completed" if completed else "incomplete"

                pub_date = str(publication.get("pubDate") or "") or None
                published_at = iso_from_rfc822(pub_date)

                task = {
                    "task_id": task_id,
                    "monitor_id": str(
                        publication.get("monitor_id")
                        or metadata.get("monitor_id")
                        or failure.get("monitor_id")
                        or task_snapshot.get("monitor_id")
                        or (f"{topic_id}-{task_type_id}" if topic_id and task_type_id else "")
                    ),
                    "topic_id": topic_id,
                    "task_type_id": task_type_id,
                    "archive_path": task_dir.relative_to(archive_root).as_posix(),
                    "status": status,
                    "result": result,
                    "failure_reason": failure.get("failure_reason") or ((task_dir / "task-failed").read_text(encoding="utf-8").strip() if failed else None),
                    "expected_task_id": failure.get("expected_task_id"),
                    "failed_at": failure.get("failed_at"),
                    "period_start": metadata.get("period_start") or task_snapshot.get("period_start"),
                    "period_end": metadata.get("period_end"),
                    "profiles": task_snapshot.get("profiles") if isinstance(task_snapshot.get("profiles"), list) else [],
                    "pubDate": pub_date,
                    "published_at": published_at,
                    "guid": publication.get("guid"),
                    "has_report": has_report,
                    "has_no_report": has_no_report,
                    "has_screenings": (task_dir / "screenings.json").is_file(),
                    "screening_count": count_screenings(task_dir / "screenings.json"),
                }
                tasks.append(task)

    tasks.sort(
        key=lambda item: item.get("published_at")
        or item.get("period_end")
        or item.get("period_start")
        or "",
        reverse=True,
    )
    return tasks


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive-root", type=Path, default=Path("."))
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    archive_root = args.archive_root.resolve()
    output_dir = args.output_dir.resolve()
    tasks = collect_tasks(archive_root)

    topic_map: dict[str, dict] = {}
    for task in tasks:
        topic_id = task["topic_id"] or "tuntematon"
        topic = topic_map.setdefault(
            topic_id,
            {"topic_id": topic_id, "task_count": 0, "report_count": 0,
             "no_report_count": 0, "latest_task_at": None},
        )
        topic["task_count"] += 1
        if task["result"] == "report":
            topic["report_count"] += 1
        elif task["result"] == "no-report":
            topic["no_report_count"] += 1
        task_time = task.get("published_at") or task.get("period_end") or task.get("period_start")
        if task_time and (not topic["latest_task_at"] or task_time > topic["latest_task_at"]):
            topic["latest_task_at"] = task_time

    topics = sorted(topic_map.values(), key=lambda item: item["topic_id"].casefold())
    generated_at = datetime.now(HELSINKI).isoformat()
    overview = {
        "generated_at": generated_at,
        "task_count": len(tasks),
        "completed_count": sum(1 for task in tasks if task["status"] == "completed"),
        "incomplete_count": sum(1 for task in tasks if task["status"] == "incomplete"),
        "failed_count": sum(1 for task in tasks if task["status"] == "failed"),
        "report_count": sum(1 for task in tasks if task["result"] == "report"),
        "no_report_count": sum(1 for task in tasks if task["result"] == "no-report"),
        "topic_count": len(topics),
        "latest_task": tasks[0] if tasks else None,
    }

    write_json(output_dir / "overview.json", overview)
    write_json(output_dir / "tasks.json", {"generated_at": generated_at, "tasks": tasks})
    write_json(output_dir / "topics.json", {"generated_at": generated_at, "topics": topics})

    print(
        f"Generated Valvomo data: {len(tasks)} tasks, {len(topics)} topics "
        f"-> {output_dir}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
