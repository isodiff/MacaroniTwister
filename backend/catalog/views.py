from django.shortcuts import render
from drf_spectacular.utils import extend_schema
from rest_framework import generics
from rest_framework.permissions import AllowAny
from .serializers import RegisterSerializer
from drf_spectacular.utils import OpenApiResponse
from drf_spectacular.types import OpenApiTypes

# Create your views here.

@extend_schema( #do dokumentacji
    tags=["auth"], #wskazuje w jakiej grupie ma byc
    responses={
        201: RegisterSerializer,
        400: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Nieprawidłowe dane użytkownika przy rejestracji. Zajęty login, słabe hasło lub brakujące pola"
        )
    })
class RegisterView(generics.CreateAPIView):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    authentication_classes = []