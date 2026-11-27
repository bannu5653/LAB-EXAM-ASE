import pytest

from app import create_app


@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as client:
        yield client


def test_dashboard_page_loads(client):
    res = client.get("/")
    assert res.status_code == 200
    assert b"Student Assignment Tracker" in res.data


def test_health_endpoint(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_list_assignments(client):
    res = client.get("/api/assignments")
    assert res.status_code == 200
    data = res.get_json()
    assert isinstance(data, list)
    assert len(data) >= 1


def test_create_assignment_and_validation(client):
    bad_res = client.post("/api/assignments", json={"title": "Missing fields"})
    assert bad_res.status_code == 400

    res = client.post(
        "/api/assignments",
        json={
            "title": "Algorithms Homework 5",
            "course": "CS 350",
            "due_date": "2026-12-10",
            "priority": "high",
            "status": "pending",
            "notes": "Dynamic programming",
        },
    )
    assert res.status_code == 201
    created = res.get_json()
    assert created["title"] == "Algorithms Homework 5"
    assert created["course"] == "CS 350"


def test_update_assignment(client):
    res = client.patch("/api/assignments/1", json={"status": "completed"})
    assert res.status_code == 200
    assert res.get_json()["status"] == "completed"

    missing = client.patch("/api/assignments/9999", json={"status": "completed"})
    assert missing.status_code == 404


def test_delete_assignment(client):
    res = client.delete("/api/assignments/1")
    assert res.status_code == 200
    assert res.get_json() == {"deleted": 1}

    missing = client.delete("/api/assignments/1")
    assert missing.status_code == 404

