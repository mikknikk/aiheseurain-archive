#!/usr/bin/env python3
"""One-time, idempotent monitor ID migration of archived JSON metadata."""
import json
from pathlib import Path

IDS = json.loads("{\"striimauskulttuuri|news-report\":\"striimauskulttuuri_news-report_striimaajat-ja-aiheet\",\"euroviisut|news-report\":\"euroviisut_news-report\",\"tokusatsu|review\":\"tokusatsu_review\",\"taylor-swift|news-report\":\"taylor-swift_news-report\",\"gurmeet-ram-rahim|news-report\":\"gurmeet-ram-rahim_news-report\",\"avaruus|news-report\":\"avaruus_news-report\",\"tolkien|news-report\":\"tolkien_news-report\",\"ohjelmoitava-elektroniikka|practical-guide\":\"ohjelmoitava-elektroniikka_practical-guide\",\"muumit|news-report\":\"muumit_news-report\",\"intialaiset-elokuvat|news-report\":\"intialaiset-elokuvat_news-report_intialaiset-elokuvantekijat\",\"intialaiset-elokuvat|screening-monitor\":\"intialaiset-elokuvat_screening-monitor\",\"wakaliwood|news-report\":\"wakaliwood_news-report\",\"muumit|event-monitor\":\"muumit_event-monitor\",\"shakkidraamat|news-report\":\"shakkidraamat_news-report\",\"uutiset|news-report\":\"uutiset_news-report\",\"tokusatsu|news-report\":\"tokusatsu_news-report\"}")
for publication in Path(".").glob("[0-9][0-9][0-9][0-9]/[0-9][0-9]/*/.publication.json"):
    directory = publication.parent
    def read(name):
        p = directory / name
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    pub, meta, task, failure = (read(n) for n in (".publication.json", "metadata.json", ".task.json", ".failure.json"))
    sources = (pub, meta, task, failure)
    topic = next((v.get("topic_id") for v in sources if v.get("topic_id")), None)
    kind = next((v.get("task_type_id") for v in sources if v.get("task_type_id")), None)
    monitor = IDS.get(f"{topic}|{kind}")
    if not monitor:
        continue
    for name in (".publication.json", "metadata.json", ".task.json", ".failure.json"):
        path = directory / name
        if not path.exists():
            continue
        data = read(name)
        if data.get("monitor_id") == monitor:
            continue
        # Preserve explicitly distinct historical monitors.
        old = data.get("monitor_id")
        if old and old not in (f"{topic}-{kind}", f"{topic}_{kind}"):
            continue
        data["monitor_id"] = monitor
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
