"""Application API for the simulated recruitment portal (SYNTHETIC data only).

Endpoints
  GET   /applications                  list (optional filters: status, role, reviewer_role)
  GET   /applications/<id>             read one application
  POST  /applications                  create (server assigns the id, status starts as "open")
  PATCH /applications/<id>/status      change status (header X-Actor-Role, rules from Task 01)
"""
import csv
import json
import re
import sys
from pathlib import Path

from flask import Flask, jsonify, request

ROOT = Path(__file__).resolve().parent.parent
BASELINE_WORKFLOW = ROOT / "baseline" / "workflow.json"
BASELINE_SCHEMA = ROOT / "baseline" / "schema.json"
DEFAULT_DATA = ROOT / "data" / "working" / "practice-data.csv"


class DataError(Exception):
    """Raised when the input data is missing, empty or invalid."""


def read_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def load_records(path):
    """Read the CSV. A missing or empty file is an error, never a silent pass."""
    p = Path(path)
    if not p.exists() or p.stat().st_size == 0:
        raise DataError(f"Input missing or empty: {p.name}")
    with open(p, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise DataError(f"Input has a header but no records: {p.name}")
    return rows


def create_app(data_file=DEFAULT_DATA):
    workflow = read_json(BASELINE_WORKFLOW)
    schema = read_json(BASELINE_SCHEMA)
    props = schema["properties"]
    required = schema["required"]
    id_pattern = re.compile(props["application_id"]["pattern"])

    def check_record(rec):
        """Return a list of problems (empty list = valid)."""
        errors = []
        for field in required:
            if not str(rec.get(field, "")).strip():
                errors.append(f"missing {field}")
        for field in rec:
            if field not in props:
                errors.append(f"unknown field {field}")
        for field in ("role", "status", "reviewer_role"):
            value = rec.get(field)
            if value and value not in props[field]["enum"]:
                errors.append(f"invalid {field}={value}")
        app_id = rec.get("application_id")
        if app_id and not id_pattern.match(str(app_id)):
            errors.append(f"bad application_id {app_id}")
        return errors

    # Load the synthetic practice records into memory (no database).
    store = {}
    for i, row in enumerate(load_records(data_file), start=1):
        problems = check_record(row)
        if problems:
            raise DataError(f"row {i}: " + "; ".join(problems))
        if row["application_id"] in store:
            raise DataError(f"row {i}: duplicate {row['application_id']}")
        store[row["application_id"]] = row

    def next_id():
        numbers = [int(key.split("-")[1]) for key in store]
        return f"APPLICATION-{max(numbers) + 1:04d}"

    def error(message, code, details=None):
        body = {"error": message}
        if details:
            body["details"] = details
        return jsonify(body), code

    app = Flask(__name__)

    @app.get("/applications")
    def list_applications():
        items = list(store.values())
        for field in ("status", "role", "reviewer_role"):
            value = request.args.get(field)
            if value is not None:
                if value not in props[field]["enum"]:
                    return error(f"invalid filter {field}={value}", 400)
                items = [r for r in items if r[field] == value]
        return jsonify({"count": len(items), "applications": items})

    @app.get("/applications/<application_id>")
    def get_application(application_id):
        rec = store.get(application_id)
        if rec is None:
            return error(f"{application_id} not found", 404)
        return jsonify(rec)

    @app.post("/applications")
    def create_application():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not body:
            return error("Request body must be a non-empty JSON object", 400)
        if "application_id" in body:
            return error("application_id is assigned by the server", 400)
        rec = dict(body)
        rec.setdefault("status", "open")
        rec["application_id"] = next_id()
        problems = check_record(rec)
        if problems:
            return error("validation failed", 400, problems)
        if rec["status"] != "open":
            return error("new applications must start with status 'open'", 400)
        store[rec["application_id"]] = rec
        return jsonify(rec), 201

    @app.patch("/applications/<application_id>/status")
    def change_status(application_id):
        rec = store.get(application_id)
        if rec is None:
            return error(f"{application_id} not found", 404)
        actor = request.headers.get("X-Actor-Role")
        if actor not in props["reviewer_role"]["enum"]:
            allowed = ", ".join(props["reviewer_role"]["enum"])
            return error(f"header X-Actor-Role must be one of: {allowed}", 400)
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or "status" not in body:
            return error('body must be JSON like {"status": "pending"}', 400)
        new_status = body["status"]
        if new_status not in props["status"]["enum"]:
            return error(f"invalid status={new_status}", 400)
        current = rec["status"]
        for t in workflow["transitions"]:
            if t["from"] == current and t["to"] == new_status:
                if actor not in t["allowed_roles"]:
                    return error(f"role '{actor}' not permitted for {current}->{new_status}", 403)
                rec["status"] = new_status
                return jsonify(rec)
        return error(f"transition {current}->{new_status} not defined", 409)

    return app


if __name__ == "__main__":
    try:
        application = create_app()
    except DataError as exc:
        print(f"Cannot start: {exc}")
        sys.exit(1)
    application.run(host="127.0.0.1", port=5000, debug=False)
