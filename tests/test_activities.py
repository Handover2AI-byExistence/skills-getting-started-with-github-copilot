import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "activities",
        {
            "Chess Club": {
                "description": "Play chess",
                "schedule": "Fridays",
                "max_participants": 12,
                "participants": ["alice@example.com"],
            },
            "Art Club": {
                "description": "Make art",
                "schedule": "Mondays",
                "max_participants": 10,
                "participants": [],
            },
        },
    )
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_root_redirects_to_the_application(client):
    response = client.get("/", follow_redirects=False)

    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_list_activities_returns_activity_details(client):
    response = client.get("/activities")

    assert response.status_code == 200
    assert response.json() == {
        "Chess Club": {
            "description": "Play chess",
            "schedule": "Fridays",
            "max_participants": 12,
            "participants": ["alice@example.com"],
        },
        "Art Club": {
            "description": "Make art",
            "schedule": "Mondays",
            "max_participants": 10,
            "participants": [],
        },
    }


def test_signup_is_visible_in_activity_listing(client):
    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": "bob@example.com"}
    )

    assert response.status_code == 200
    assert response.json() == {"message": "Signed up bob@example.com for Chess Club"}
    listed = client.get("/activities").json()
    assert listed["Chess Club"]["participants"] == ["alice@example.com", "bob@example.com"]
    assert listed["Art Club"]["participants"] == []


def test_duplicate_signup_is_rejected_without_changing_participants(client):
    response = client.post(
        "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert app_module.activities["Chess Club"]["participants"] == ["alice@example.com"]


def test_signup_for_unknown_activity_is_rejected(client):
    response = client.post(
        "/activities/Unknown/signup", params={"email": "bob@example.com"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert app_module.activities["Chess Club"]["participants"] == ["alice@example.com"]


def test_signup_requires_email(client):
    response = client.post("/activities/Chess%20Club/signup")

    assert response.status_code == 422
    assert app_module.activities["Chess Club"]["participants"] == ["alice@example.com"]
