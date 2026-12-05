"""Code map: Report service: fire reports, comments, voting, and report events. File: tests.py."""
import json
import os
from django.test import TestCase, Client
from .models import Report


# Class ReportApiTests: ReportApiTests groups related data or behavior for this service.
class ReportApiTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client(HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))

    # Function test_health: test_health handles part of this module service workflow.
    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    # Function test_create_report_and_fetch_it: test_create_report_and_fetch_it handles part of this module service workflow.
    def test_create_report_and_fetch_it(self):
        strict_client = Client(enforce_csrf_checks=True, HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))
        response = strict_client.post("/reports", data=json.dumps({
            "title": "Smoke near the forest", "description": "Visible smoke",
            "author_id": 42, "latitude": 36.7, "longitude": 3.5,
        }), content_type="application/json")
        self.assertEqual(response.status_code, 201)
        report_id = response.json()["id"]
        detail = self.client.get(f"/reports/{report_id}")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["author_id"], 42)

    # Function test_missing_author_is_rejected: test_missing_author_is_rejected handles part of this module service workflow.
    def test_missing_author_is_rejected(self):
        response = self.client.post("/reports", data=json.dumps({"title": "Missing author"}), content_type="application/json")
        self.assertEqual(response.status_code, 400)

    # Function test_unknown_report_returns_404: test_unknown_report_returns_404 handles part of this module service workflow.
    def test_unknown_report_returns_404(self):
        self.assertEqual(self.client.get("/reports/99999").status_code, 404)

    # Function test_invalid_coordinates_are_rejected: test_invalid_coordinates_are_rejected handles part of this module service workflow.
    def test_invalid_coordinates_are_rejected(self):
        response = self.client.post("/reports", data=json.dumps({"title": "Fire", "author_id": 4, "latitude": 300, "longitude": 1}), content_type="application/json")
        self.assertEqual(response.status_code, 400)

    # Function test_patch_updates_authority_status: test_patch_updates_authority_status handles part of this module service workflow.
    def test_patch_updates_authority_status(self):
        report = Report.objects.create(title="Fire", author_id=7)
        response = self.client.patch(f"/reports/{report.pk}", data=json.dumps({"status": "in_progress", "is_official": True, "actor_id": 7, "actor_role": "authority"}), content_type="application/json")
        self.assertEqual(response.status_code, 200)
        report.refresh_from_db()
        self.assertEqual(report.status, "in_progress")
        self.assertTrue(report.is_official)
