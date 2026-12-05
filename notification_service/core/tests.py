"""Code map: Notification service: in-app notification records and email-only notification delivery. File: tests.py."""
import json
import os
from unittest.mock import patch
from django.test import TestCase, Client, override_settings
from .models import Notification


# Class NotificationApiTests: NotificationApiTests groups related data or behavior for this service.
class NotificationApiTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client()
        self.headers = {"HTTP_X_INTERNAL_TOKEN": os.getenv("NOTIFICATION_SERVICE_TOKEN", "dev-notification-token")}

    # Function test_health: test_health handles part of this module service workflow.
    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    # Function test_internal_endpoint_rejects_missing_token: test_internal_endpoint_rejects_missing_token handles part of this module service workflow.
    def test_internal_endpoint_rejects_missing_token(self):
        response = self.client.get("/internal/notifications?recipient_id=3")
        self.assertEqual(response.status_code, 403)

    @patch("core.views.send_channels")
    # Function test_create_and_list_notification: test_create_and_list_notification handles part of this module service workflow.
    def test_create_and_list_notification(self, send_channels):
        payload = {"recipient_id": 3, "report_id": 12, "message": "Fire nearby"}
        created = self.client.post("/internal/notifications", data=json.dumps(payload), content_type="application/json", **self.headers)
        self.assertEqual(created.status_code, 201)
        listed = self.client.get("/internal/notifications?recipient_id=3", **self.headers)
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()), 1)
        send_channels.assert_called_once()

    # Function test_notification_payload_validation_returns_400: test_notification_payload_validation_returns_400 handles part of this module service workflow.
    def test_notification_payload_validation_returns_400(self):
        response = self.client.post("/internal/notifications", data='{}', content_type="application/json", **self.headers)
        self.assertEqual(response.status_code, 400)

    # Browser push endpoints are intentionally absent from the email-only application.
    def test_push_subscription_endpoint_is_removed(self):
        response = self.client.post("/push/subscribe", data=json.dumps({"recipient_id": 1}), content_type="application/json", **self.headers)
        self.assertEqual(response.status_code, 404)
