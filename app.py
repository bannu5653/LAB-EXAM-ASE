from __future__ import annotations

import os
from datetime import date, timedelta
from typing import Any

from flask import Flask, jsonify, render_template, request


def create_app() -> Flask:
    app = Flask(__name__)

    today = date.today()
    assignments: list[dict[str, Any]] = [
        {
            "id": 1,
            "title": "Linear Algebra Problem Set 4",
            "course": "MATH 201",
            "due_date": (today + timedelta(days=2)).isoformat(),
            "priority": "high",
            "status": "in_progress",
            "notes": "Focus on eigenvalues and diagonalization proofs.",
        },
        {
            "id": 2,
            "title": "Dockerize Microservice Lab",
            "course": "CS 340",
            "due_date": (today + timedelta(days=5)).isoformat(),
            "priority": "medium",
            "status": "pending",
            "notes": "Write multi-stage Dockerfile and unit tests.",
        },
        {
            "id": 3,
            "title": "Literature Review Draft",
            "course": "ENG 105",
            "due_date": (today - timedelta(days=1)).isoformat(),
            "priority": "high",
            "status": "completed",
            "notes": "Submitted PDF via campus portal.",
        },
        {
            "id": 4,
            "title": "Database Indexing Quiz Prep",
            "course": "CS 310",
            "due_date": (today + timedelta(days=7)).isoformat(),
            "priority": "low",
            "status": "pending",
            "notes": "Review B-trees and hash indexes.",
        },
    ]
    next_id = {"value": 5}

    valid_statuses = {"pending", "in_progress", "completed"}
    valid_priorities = {"low", "medium", "high"}

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/health")
    def health():
        return jsonify({"status": "ok"}), 200

    @app.get("/api/assignments")
    def list_assignments():
        status_filter = request.args.get("status")
        course_filter = request.args.get("course")

        results = assignments
        if status_filter and status_filter != "all":
            results = [a for a in results if a["status"] == status_filter]
        if course_filter and course_filter != "all":
            results = [a for a in results if a["course"].lower() == course_filter.lower()]

        return jsonify(results), 200

    @app.post("/api/assignments")
    def create_assignment():
        data = request.get_json(silent=True) or {}
        title = str(data.get("title", "")).strip()
        course = str(data.get("course", "")).strip()
        due_date = str(data.get("due_date", "")).strip()

        if not title or not course or not due_date:
            return (
                jsonify({"error": "Fields 'title', 'course', and 'due_date' are required."}),
                400,
            )

        priority = str(data.get("priority", "medium")).lower()
        if priority not in valid_priorities:
            priority = "medium"

        status = str(data.get("status", "pending")).lower()
        if status not in valid_statuses:
            status = "pending"

        assignment = {
            "id": next_id["value"],
            "title": title,
            "course": course,
            "due_date": due_date,
            "priority": priority,
            "status": status,
            "notes": str(data.get("notes", "")).strip(),
        }
        next_id["value"] += 1
        assignments.append(assignment)
        return jsonify(assignment), 201

    @app.patch("/api/assignments/<int:assignment_id>")
    def update_assignment(assignment_id: int):
        data = request.get_json(silent=True) or {}
        target = next((a for a in assignments if a["id"] == assignment_id), None)
        if target is None:
            return jsonify({"error": "Assignment not found."}), 404

        for field in ("title", "course", "due_date", "notes"):
            if field in data:
                value = str(data[field]).strip()
                if field in ("title", "course", "due_date") and not value:
                    return jsonify({"error": f"Field '{field}' cannot be empty."}), 400
                target[field] = value

        if "priority" in data:
            priority = str(data["priority"]).lower()
            if priority not in valid_priorities:
                return jsonify({"error": "Invalid priority value."}), 400
            target["priority"] = priority

        if "status" in data:
            status = str(data["status"]).lower()
            if status not in valid_statuses:
                return jsonify({"error": "Invalid status value."}), 400
            target["status"] = status

        return jsonify(target), 200

    @app.delete("/api/assignments/<int:assignment_id>")
    def delete_assignment(assignment_id: int):
        idx = next((i for i, a in enumerate(assignments) if a["id"] == assignment_id), None)
        if idx is None:
            return jsonify({"error": "Assignment not found."}), 404
        removed = assignments.pop(idx)
        return jsonify({"deleted": removed["id"]}), 200

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)

