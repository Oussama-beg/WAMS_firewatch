"""Code map: Geolocation service: coordinates, distance calculations, saved alert areas, and nearby matching. File: middleware.py."""
import os
from django.http import JsonResponse

# Class InternalOnlyMiddleware: InternalOnlyMiddleware groups related data or behavior for this service.
class InternalOnlyMiddleware:
    """Allow backend APIs only from trusted callers on the private Docker network."""
    # Function __init__: __init__ handles part of this module service workflow.
    def __init__(self, get_response):
        self.get_response = get_response
        self.expected = os.getenv("INTERNAL_SERVICE_TOKEN", "dev-internal-service-token")

    # Function __call__: __call__ handles part of this module service workflow.
    def __call__(self, request):
        if request.path in ("/health", "/health/"):
            return self.get_response(request)
        supplied = request.headers.get("X-Internal-Token", "")
        if not self.expected or supplied != self.expected:
            return JsonResponse({"detail": "Internal service authentication required"}, status=403)
        return self.get_response(request)
