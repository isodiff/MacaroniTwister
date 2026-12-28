"""
URL configuration for MusicMatch Django backend
"""

from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework.decorators import api_view
from rest_framework.response import Response

@extend_schema(responses=OpenApiTypes.OBJECT, tags=["System"])
@api_view(["GET"])
def health_check(request):
    """Podstawowy endpoint kontrolny potwierdzający działanie backendu Django."""
    return Response(
        {
            "status": "ok",
            "service": "musicmatch-django-backend",
            "modules": ["catalog", "analytics"],
        }
    )


urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health_check, name="health-check"),
    # Dokumentacja OpenAPI / Swagger UI (dla całego API MusicMatch)
    path("api/", include("analytics.urls")),
    path("api/", include("catalog.urls")),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
