import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(
            activities,
            {"Chess Club": {"participants": ["alice@example.com", "bob@example.com"]}},
            clear=True,
        )
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_unregister_removes_only_selected_participant(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(), {"message": "Unregistered alice@example.com from Chess Club"}
        )
        self.assertEqual(activities["Chess Club"]["participants"], ["bob@example.com"])
        listed = self.client.get("/activities").json()
        self.assertEqual(listed["Chess Club"]["participants"], ["bob@example.com"])
        response = self.client.post(
            "/activities/Chess%20Club/signup", params={"email": "alice@example.com"}
        )
        self.assertEqual(response.status_code, 200)

    def test_unknown_activity_and_participant_are_rejected(self):
        missing_activity = self.client.delete(
            "/activities/Unknown/signup", params={"email": "alice@example.com"}
        )
        missing_participant = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "unknown@example.com"}
        )

        self.assertEqual(missing_activity.status_code, 404)
        self.assertEqual(missing_activity.json(), {"detail": "Activity not found"})
        self.assertEqual(missing_participant.status_code, 404)
        self.assertEqual(
            missing_participant.json(), {"detail": "Student not signed up for this activity"}
        )
        self.assertEqual(
            activities["Chess Club"]["participants"], ["alice@example.com", "bob@example.com"]
        )

    def test_unregister_requires_email(self):
        response = self.client.delete("/activities/Chess%20Club/signup")

        self.assertEqual(response.status_code, 422)
        self.assertEqual(
            activities["Chess Club"]["participants"], ["alice@example.com", "bob@example.com"]
        )


if __name__ == "__main__":
    unittest.main()
