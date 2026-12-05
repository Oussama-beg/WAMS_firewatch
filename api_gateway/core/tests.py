"""Code map: API Gateway: public HTTP entry point that forwards requests to the domain microservices. File: tests.py."""
from unittest.mock import patch

from django.test import TestCase, Client

from .views import ApiError, inside_area


# Class GatewayErrorHandlingTests: GatewayErrorHandlingTests groups related data or behavior for this service.
class GatewayErrorHandlingTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client()

    # Function test_health_endpoint: test_health_endpoint handles part of this module service workflow.
    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)

    @patch("core.views.call", side_effect=ApiError(400, "Invalid username or password"))
    # Function test_login_returns_downstream_client_error_instead_of_500: test_login_returns_downstream_client_error_instead_of_500 handles part of this module service workflow.
    def test_login_returns_downstream_client_error_instead_of_500(self, mocked_call):
        response = self.client.post("/api/auth/login/", data='{"username":"x","password":"bad"}', content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.json()["detail"], "Invalid username or password")

    # Function test_settings_without_token_returns_401_not_500: test_settings_without_token_returns_401_not_500 handles part of this module service workflow.
    def test_settings_without_token_returns_401_not_500(self):
        response = self.client.get("/api/auth/settings/")
        self.assertEqual(response.status_code, 401)

    @patch("core.views.call", side_effect=RuntimeError("auth-service unavailable"))
    # Function test_unavailable_service_returns_502: test_unavailable_service_returns_502 handles part of this module service workflow.
    def test_unavailable_service_returns_502(self, mocked_call):
        response = self.client.post("/api/auth/login/", data='{}', content_type="application/json")
        self.assertEqual(response.status_code, 502)


    @patch("core.views.call")
    def test_account_monitoring_uses_internal_auth_route_and_returns_json(self, mocked_call):
        def downstream(base, method, path, **kwargs):
            if path == "/auth/me":
                return {"id": 1, "role": "admin", "is_admin": True}
            if path == "/internal/admin/users":
                return [{"id": 2, "username": "sample-user"}]
            if path == "/reports":
                return []
            raise AssertionError(f"Unexpected downstream route: {path}")

        mocked_call.side_effect = downstream
        response = self.client.get(
            "/api/admin/users/",
            HTTP_AUTHORIZATION="Bearer test-token",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()[0]["username"], "sample-user")
        self.assertIn(
            "/internal/admin/users",
            [call_args.args[2] for call_args in mocked_call.call_args_list],
        )

    # Function test_point_inside_alert_polygon: test_point_inside_alert_polygon handles part of this module service workflow.
    def test_point_inside_alert_polygon(self):
        polygon = [{"coordinates": [[2, 36], [4, 36], [4, 38], [2, 38], [2, 36]]}]
        self.assertTrue(inside_area((3, 37), polygon))
        self.assertFalse(inside_area((5, 37), polygon))
