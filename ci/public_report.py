"""Export only reviewed case names and actual statuses for GitHub Pages."""
import json
import os
import re
import sys
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

CASES = (
    "API-001 — Получение списка проектов",
    "API-002 — Создание задачи",
    "API-003 — Чтение задачи по ID",
    "API-004 — Изменение названия и описания",
    "API-005 — Перемещение задачи",
    "API-006 — Запрос списка проектов без токена",
    "API-007 — Запрос отсутствующей задачи",
)
STATUSES = {"passed", "failed", "broken", "skipped"}


def export(raw, out):
    seen = set()
    out.mkdir()
    for path in raw.glob("*-result.json"):
        case = json.loads(path.read_text(encoding="utf-8"))
        name, status = case["name"], case["status"]
        if name not in CASES or name in seen or status not in STATUSES:
            raise ValueError("Unexpected case or status")
        seen.add(name)
        uid = str(uuid5(NAMESPACE_URL, name))
        public = dict(uuid=uid, historyId=uid, name=name, fullName=name, status=status)
        (out / f"{uid}-result.json").write_text(json.dumps(public), encoding="utf-8")
    if seen != set(CASES):
        raise ValueError("Incomplete API run")


def diploma_report(snapshot, out):
    cases = json.loads(snapshot.read_text(encoding="utf-8"))
    out.mkdir()
    for case in cases:
        name = case["name"]
        api = name.startswith("API-")
        group = "tests.api" if api else "tests.ui"
        module = "test_tasks" if api else "test_tasks_ui"
        story = "Управление задачами YouGile" if api else "Управление задачами на доске YouGile"
        uid = str(uuid5(NAMESPACE_URL, name))
        result = {key: case[key] for key in ("name", "status", "start", "stop")}
        result.update(uuid=uid, historyId=uid, fullName=f"{group}.{module}#{name}")
        result["steps"] = [
            {key: step[key] for key in ("name", "status", "start", "stop")}
            for step in case["steps"]
        ]
        labels = {"parentSuite": group, "suite": module, "story": story,
                  "package": f"{group}.{module}", "language": "python", "framework": "pytest"}
        result["labels"] = [{"name": key, "value": value} for key, value in labels.items()]
        (out / f"{uid}-result.json").write_text(json.dumps(result), encoding="utf-8")


def audit(site):
    if not (site / "index.html").is_file():
        raise ValueError("Report missing")
    key = os.environ.get("YOUGILE_API_KEY", "").encode()
    sensitive = re.compile(
        rb"ru\.yougile\.com/(team|api-v2)/|github_pat_[A-Za-z0-9_]{20,}|"
        rb"gh[pousr]_[A-Za-z0-9]{20,}|Bearer\s+[A-Za-z0-9._~+/-]{12,}|"
        rb"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", re.I
    )
    for path in site.rglob("*"):
        if path.is_symlink():
            raise ValueError("Unexpected link")
        if path.is_file():
            if "attachments" in path.relative_to(site).parts:
                raise ValueError("Unexpected attachment")
            data = path.read_bytes()
            if (key and key in data) or sensitive.search(data):
                raise ValueError("Sensitive content found")


if __name__ == "__main__":
    if sys.argv[1] == "export":
        export(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "diploma":
        diploma_report(Path(sys.argv[2]), Path(sys.argv[3]))
    elif sys.argv[1] == "audit":
        audit(Path(sys.argv[2]))
    else:
        raise SystemExit("Expected export or audit")
