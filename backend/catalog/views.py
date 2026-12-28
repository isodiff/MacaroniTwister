from django.shortcuts import render
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, LoginSerializer
from drf_spectacular.utils import OpenApiResponse
from drf_spectacular.types import OpenApiTypes
from django.contrib.auth import authenticate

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

@extend_schema(
    tags=["auth"],
    request=LoginSerializer,
    responses={
        200: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Poprawne logowanie"),
        400: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Niepoprawne dane logowania (brak loginu lub hasła)"
        ),
        401: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Niepoprawne dane logowania (niepoprawny login lub hasło) lub nieistniejące konto"
        )
})
class LoginView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = authenticate(request, **serializer.validated_data)
        if user is None:
            return Response(
                {"detail": "Nieprawidłowy login lub hasło"},
                status=status.HTTP_401_UNAUTHORIZED
            )
        token, created = Token.objects.get_or_create(user=user)
        return Response({"token": token.key})


@extend_schema(
    tags=["auth"],
    request=None,
    responses={
        204: OpenApiResponse(
            description="Poprawne wylogowanie"
        ),
        401: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Nieprawidłowy token (brak, złu lub wcześniej usunięty)"
            )
})
class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        Token.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)