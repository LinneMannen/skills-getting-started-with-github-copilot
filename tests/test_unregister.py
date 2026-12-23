import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.app import activities, app


class UnregisterTests(unittest.TestCase):
    def setUp(self):
        self.activities = patch.dict(
            activities,
            {
                "Chess Club": {"participants": ["student@example.com", "other@example.com"]},
                "Art Club": {"participants": ["student@example.com"]},
            },
            clear=True,
        )
        self.activities.start()
        self.addCleanup(self.activities.stop)
        self.client = TestClient(app)

    def test_unregister_removes_only_the_requested_registration(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(activities["Chess Club"]["participants"], ["other@example.com"])
        self.assertEqual(activities["Art Club"]["participants"], ["student@example.com"])

    def test_unknown_activity_returns_not_found(self):
        response = self.client.delete(
            "/activities/Missing/signup", params={"email": "student@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Activity not found")

    def test_unknown_participant_returns_not_found_without_changing_list(self):
        response = self.client.delete(
            "/activities/Chess%20Club/signup", params={"email": "missing@example.com"}
        )

        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.json()["detail"], "Student not signed up for this activity")
        self.assertEqual(
            activities["Chess Club"]["participants"], ["student@example.com", "other@example.com"]
        )
