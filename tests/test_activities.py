import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class ActivityTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(
            activities,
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
            clear=True,
        )
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_root_redirects_to_the_application(self):
        response = self.client.get("/", follow_redirects=False)

        self.assertEqual(response.status_code, 307)
        self.assertEqual(response.headers["location"], "/static/index.html")

    def test_list_activities_returns_activity_details(self):
        response = self.client.get("/activities")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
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

    def test_signup_is_visible_in_activity_listing(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "bob@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Signed up bob@example.com for Chess Club"}
        )
        listed = self.client.get("/activities").json()
        self.assertEqual(
            listed["Chess Club"]["participants"], ["alice@example.com", "bob@example.com"]
        )
        self.assertEqual(listed["Art Club"]["participants"], [])

    def test_duplicate_signup_is_rejected_without_changing_participants(self):
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.json(), {"detail": "Student already signed up for this activity"}
        )
        self.assertEqual(activities["Chess Club"]["participants"], ["alice@example.com"])

    def test_signup_for_unknown_activity_is_rejected(self):
        response = self.client.post(
            "/activities/Unknown/signup", params={"email": "bob@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json(), {"detail": "Activity not found"})
        self.assertEqual(activities["Chess Club"]["participants"], ["alice@example.com"])

    def test_signup_requires_email(self):
        response = self.client.post("/activities/Chess%20Club/signup")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(activities["Chess Club"]["participants"], ["alice@example.com"])


if __name__ == "__main__":
    unittest.main()
