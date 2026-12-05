"""Code map: Geolocation service: coordinates, distance calculations, saved alert areas, and nearby matching. File: tests.py."""
import os
from django.test import TestCase, Client
from .models import Location
from .views import dist


# Class GeolocationTests: GeolocationTests groups related data or behavior for this service.
class GeolocationTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client(HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))

    # Function test_health: test_health handles part of this module service workflow.
    def test_health(self):
        self.assertEqual(self.client.get("/health").status_code, 200)

    # Function test_distance_same_point_is_zero: test_distance_same_point_is_zero handles part of this module service workflow.
    def test_distance_same_point_is_zero(self):
        self.assertAlmostEqual(dist(36.7, 3.1, 36.7, 3.1), 0.0, places=5)

    # Function test_distance_endpoint_returns_kilometres: test_distance_endpoint_returns_kilometres handles part of this module service workflow.
    def test_distance_endpoint_returns_kilometres(self):
        response = self.client.get("/distance?lat1=36.7&lon1=3.1&lat2=36.7&lon2=3.1")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["distance_km"], 0.0)

    # Function test_invalid_distance_is_400: test_invalid_distance_is_400 handles part of this module service workflow.
    def test_invalid_distance_is_400(self):
        self.assertEqual(self.client.get("/distance?lat1=x").status_code, 400)

    # Function test_invalid_location_payload_is_400: test_invalid_location_payload_is_400 handles part of this module service workflow.
    def test_invalid_location_payload_is_400(self):
        response = self.client.post("/locations", data='{}', content_type="application/json")
        self.assertEqual(response.status_code, 400)

    # Function test_create_and_filter_location: test_create_and_filter_location handles part of this module service workflow.
    def test_create_and_filter_location(self):
        response = self.client.post("/locations", data='{"owner_id":5,"label":"Home","latitude":36.7,"longitude":3.1}', content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(self.client.get("/locations?owner_id=5").json()), 1)
