"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: tests.py."""
import json
import os

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from rest_framework.authtoken.models import Token

from .models import RoleChangeLog

User = get_user_model()


# Class AuthenticationApiTests: AuthenticationApiTests groups related data or behavior for this service.
class AuthenticationApiTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.client = Client(HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))

    # Function test_health_endpoint: test_health_endpoint handles part of this module service workflow.
    def test_health_endpoint(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")

    # Function test_registration_always_creates_regular_user: test_registration_always_creates_regular_user handles part of this module service workflow.
    def test_registration_always_creates_regular_user(self):
        response = self.client.post(
            "/auth/register",
            data=json.dumps({"username": "reporter", "password": "A-strong-pass-123", "role": "admin"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["role"], "user")
        self.assertFalse(User.objects.get(username="reporter").is_staff)

    # Function test_registration_rejects_duplicate_username: test_registration_rejects_duplicate_username handles part of this module service workflow.
    def test_registration_rejects_duplicate_username(self):
        User.objects.create_user(username="reporter", password="A-strong-pass-123")
        response = self.client.post(
            "/auth/register",
            data=json.dumps({"username": "reporter", "password": "A-strong-pass-123"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)

    # Function test_login_returns_token: test_login_returns_token handles part of this module service workflow.
    def test_login_returns_token(self):
        User.objects.create_user(username="reporter", password="A-strong-pass-123")
        response = self.client.post(
            "/auth/login",
            data=json.dumps({"username": "reporter", "password": "A-strong-pass-123"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["token"])

    # Function test_settings_requires_authentication: test_settings_requires_authentication handles part of this module service workflow.
    def test_settings_requires_authentication(self):
        response = self.client.get("/auth/settings")
        self.assertEqual(response.status_code, 401)

    # Function test_settings_patch_uses_token_auth_not_browser_csrf: test_settings_patch_uses_token_auth_not_browser_csrf handles part of this module service workflow.
    def test_settings_patch_uses_token_auth_not_browser_csrf(self):
        user = User.objects.create_user("settings-user", password="Strong-pass-123")
        token = Token.objects.create(user=user)
        strict_client = Client(enforce_csrf_checks=True, HTTP_X_INTERNAL_TOKEN=os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token"))
        response = strict_client.patch("/auth/settings", data='{"phone_number":"+213555000000"}', content_type="application/json", HTTP_AUTHORIZATION=f"Token {token.key}")
        self.assertEqual(response.status_code, 200)

    # Function test_internal_users_requires_internal_token: test_internal_users_requires_internal_token handles part of this module service workflow.
    def test_internal_users_requires_internal_token(self):
        response = Client().get("/internal/users")
        self.assertEqual(response.status_code, 403)


    def test_internal_admin_users_returns_json_for_admin_token(self):
        admin = User.objects.create_user("monitor-admin", password="Strong-pass-123", role="admin")
        token = Token.objects.create(user=admin)
        response = self.client.get(
            "/internal/admin/users",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")
        self.assertEqual(response.json()[0]["username"], "monitor-admin")

    def test_internal_admin_users_rejects_regular_user(self):
        regular = User.objects.create_user("regular-monitor", password="Strong-pass-123")
        token = Token.objects.create(user=regular)
        response = self.client.get(
            "/internal/admin/users",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(response.status_code, 403)

    def test_authority_officer_can_list_and_moderate_regular_accounts(self):
        officer = User.objects.create_user("officer-monitor", password="Strong-pass-123", role="officer")
        target = User.objects.create_user("reporting-user", password="Strong-pass-123")
        token = Token.objects.create(user=officer)

        listing = self.client.get(
            "/internal/admin/users",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(listing.status_code, 200)
        self.assertIn("reporting-user", [row["username"] for row in listing.json()])

        suspended = self.client.patch(
            f"/internal/admin/users/{target.pk}",
            data=json.dumps({"action": "suspend", "hours": 48, "reason": "Repeated false reports"}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(suspended.status_code, 200)
        target.refresh_from_db()
        self.assertIsNotNone(target.suspended_until)
        self.assertEqual(target.suspension_reason, "Repeated false reports")

        banned = self.client.patch(
            f"/internal/admin/users/{target.pk}",
            data=json.dumps({"action": "ban", "reason": "Repeated abuse"}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(banned.status_code, 200)
        target.refresh_from_db()
        self.assertFalse(target.is_active)

    def test_authority_officer_cannot_moderate_administrator_account(self):
        officer = User.objects.create_user("officer-safe", password="Strong-pass-123", role="officer")
        admin = User.objects.create_user("protected-admin", password="Strong-pass-123", role="admin")
        token = Token.objects.create(user=officer)
        response = self.client.patch(
            f"/internal/admin/users/{admin.pk}",
            data=json.dumps({"action": "ban", "reason": "Test"}),
            content_type="application/json",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(response.status_code, 403)
        admin.refresh_from_db()
        self.assertTrue(admin.is_active)

    def test_authority_role_is_preserved_and_is_not_admin(self):
        authority = User.objects.create_user("authority-user", password="Strong-pass-123", role="authority")
        token = Token.objects.create(user=authority)
        response = self.client.get("/auth/me", HTTP_AUTHORIZATION=f"Bearer {token.key}")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["role"], "authority")
        self.assertTrue(response.json()["is_authority"])
        self.assertFalse(response.json()["is_admin"])

    def test_authority_cannot_access_admin_account_monitoring(self):
        authority = User.objects.create_user("authority-monitor", password="Strong-pass-123", role="authority")
        token = Token.objects.create(user=authority)
        response = self.client.get(
            "/internal/admin/users",
            HTTP_AUTHORIZATION=f"Bearer {token.key}",
        )
        self.assertEqual(response.status_code, 403)

    # Function test_superuser_defaults_to_admin_role: test_superuser_defaults_to_admin_role handles part of this module service workflow.
    def test_superuser_defaults_to_admin_role(self):
        admin_user = User.objects.create_superuser("root", "root@example.test", "Strong-pass-123")
        self.assertEqual(admin_user.role, "admin")
        self.assertTrue(admin_user.is_staff)
        self.assertTrue(admin_user.is_superuser)


# Class FireWatchAdminTests: FireWatchAdminTests groups related data or behavior for this service.
class FireWatchAdminTests(TestCase):
    # Function setUp: Prepare isolated test data before each test case.
    def setUp(self):
        self.admin_user = User.objects.create_superuser("admin", "admin@example.test", "Strong-pass-123")

    # Function test_admin_login_page_loads_custom_branding_and_css: test_admin_login_page_loads_custom_branding_and_css handles part of this module service workflow.
    def test_admin_login_page_loads_custom_branding_and_css(self):
        response = self.client.get("/admin/login/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "FireWatch")
        self.assertContains(response, "firewatch_admin.css")

    # Function test_role_change_is_audited: test_role_change_is_audited handles part of this module service workflow.
    def test_role_change_is_audited(self):
        target = User.objects.create_user("firefighter", password="Strong-pass-123")
        target.role = "authority"
        from django.contrib.admin.sites import site
        from django.test import RequestFactory
        from .admin import FireWatchUserAdmin

        request = RequestFactory().post("/admin/core/user/")
        request.user = self.admin_user
        model_admin = FireWatchUserAdmin(User, site)
        model_admin.save_model(request, target, form=None, change=True)
        self.assertTrue(RoleChangeLog.objects.filter(target_user_id=target.pk, old_role="user", new_role="authority").exists())
