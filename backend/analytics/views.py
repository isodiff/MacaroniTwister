from drf_spectacular.utils import extend_schema
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import AnalyticsHealthSerializer
from .services import is_database_ready


class AnalyticsHealthView(APIView):
    """Endpoint kontrolny potwierdzający gotowość modułu analitycznego w Django."""

    permission_classes = [AllowAny]

    @extend_schema(responses=AnalyticsHealthSerializer, tags=["Analytics"])
    def get(self, request):
        payload = {
            "status": "ok",
            "module": "musicmatch-django-analytics",
            "database_ready": is_database_ready(),
        }
        serializer = AnalyticsHealthSerializer(payload)
        return Response(serializer.data)
