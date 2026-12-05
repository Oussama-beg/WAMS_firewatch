"""Code map: Media service: validates and stores uploaded report images and videos. File: tests.py."""
import tempfile
import os
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, Client, override_settings
from .models import Media


# Class MediaApiTests: MediaApiTests groups related data or behavior for this service.
class MediaApiTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client(HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))
        self.temp_media = tempfile.TemporaryDirectory()
        self.settings_override = override_settings(MEDIA_ROOT=self.temp_media.name)
        self.settings_override.enable()

    # Function tearDown: Clean up resources created by a test case.
    def tearDown(self):
        self.settings_override.disable()
        self.temp_media.cleanup()

    # Function test_health: test_health handles part of this module service workflow.
    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    # Function test_upload_image_creates_metadata_and_file: test_upload_image_creates_metadata_and_file handles part of this module service workflow.
    def test_upload_image_creates_metadata_and_file(self):
        upload = SimpleUploadedFile("fire.jpg", b"fake-image-content", content_type="image/jpeg")
        strict_client = Client(enforce_csrf_checks=True, HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))
        response = strict_client.post("/media", {"report_id": "11", "uploader_id": "4", "file": upload})
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Media.objects.count(), 1)

    # Function test_rejects_missing_report_and_uploader_ids: test_rejects_missing_report_and_uploader_ids handles part of this module service workflow.
    def test_rejects_missing_report_and_uploader_ids(self):
        upload = SimpleUploadedFile("fire.jpg", b"fake-image-content", content_type="image/jpeg")
        response = self.client.post("/media", {"file": upload})
        self.assertEqual(response.status_code, 400)

    # Function test_rejects_non_media_content_type: test_rejects_non_media_content_type handles part of this module service workflow.
    def test_rejects_non_media_content_type(self):
        upload = SimpleUploadedFile("payload.txt", b"text", content_type="text/plain")
        response = self.client.post("/media", {"report_id": "11", "uploader_id": "4", "file": upload})
        self.assertEqual(response.status_code, 400)
