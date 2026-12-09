import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "activities",
        {"Chess Club": {"participants": ["alice@example.com", "bob@example.com"]}},
    )
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_unregister_removes_only_selected_participant(client):
    response = client.delete(
        "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Unregistered alice@example.com from Chess Club"}
    assert app_module.activities["Chess Club"]["participants"] == ["bob@example.com"]
    listed = client.get("/activities").json()
    assert listed["Chess Club"]["participants"] == ["bob@example.com"]
    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
    )
    assert response.status_code == 200


def test_unknown_activity_and_participant_are_rejected(client):
    missing_activity = client.delete(
        "/activities/Unknown/signup", params={"email": "alice@example.com"}
    )
    missing_participant = client.delete(
        "/activities/Chess%20Club/signup", params={"email": "unknown@example.com"}
    )

    assert missing_activity.status_code == 404
    assert missing_activity.json() == {"detail": "Activity not found"}
    assert missing_participant.status_code == 404
    assert missing_participant.json() == {"detail": "Student not signed up for this activity"}
    assert app_module.activities["Chess Club"]["participants"] == [
        "alice@example.com",
        "bob@example.com",
    ]


def test_unregister_requires_email(client):
    response = client.delete("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert app_module.activities["Chess Club"]["participants"] == [
        "alice@example.com",
        "bob@example.com",
    ]
