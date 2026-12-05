"""Code map: Authentication service: account registration, login, profiles, roles, and Django Admin. File: middleware.py."""
import os
from django.http import JsonResponse


# Class InternalOnlyMiddleware: InternalOnlyMiddleware groups related data or behavior for this service.
class InternalOnlyMiddleware:
    """Protect internal APIs while allowing Django Admin and static files."""

    # Function __init__: __init__ handles part of this module service workflow.
    def __init__(self, get_response):
        self.get_response = get_response
        self.expected = os.getenv(
            "INTERNAL_SERVICE_TOKEN",
            "dev-internal-service-token"
        )

    # Function __call__: __call__ handles part of this module service workflow.
    def __call__(self, request):
        path = request.path

        # Public infrastructure and Django Admin paths
        allowed_paths = (
            "/health",
            "/health/",
        )

        if (
            path in allowed_paths
            or path == "/admin"
            or path.startswith("/admin/")
            or path.startswith("/static/")
        ):
            return self.get_response(request)

        # Require internal authentication for other endpoints
        supplied = request.headers.get("X-Internal-Token", "")

        if not self.expected or supplied != self.expected:
            return JsonResponse(
                {"detail": "Internal service authentication required"},
                status=403
            )

        return self.get_response(request)