from django.shortcuts import render
from drf_spectacular.utils import extend_schema
from rest_framework import generics, status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.authtoken.models import Token
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import RegisterSerializer, LoginSerializer, ProfileSerializer, GenreSerializer, ArtistSerializer, AlbumSerializer, TrackSerializer
from drf_spectacular.utils import OpenApiResponse, extend_schema_view
from drf_spectacular.types import OpenApiTypes
from django.contrib.auth import authenticate
from .models import Track, UserProfile, Genre, Artist, Album
from .permissions import IsAdminOrReadOnly
from .filters import AlbumFilter, TrackFilter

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


@extend_schema(
    tags=["auth"],
    responses={
        200: OpenApiResponse(
            response=ProfileSerializer,
            description="Pokazanie lub edycja mojego profilu (przy poprawnym tokenie)"),
        400: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Niepoprawne dane"
        ),
        401: OpenApiResponse(
            response=OpenApiTypes.OBJECT,
            description="Brak tokenu lub zły token"
        )
})
class ProfileView(generics.RetrieveUpdateAPIView): #na razie tylko podgląd i edycja profilu (bez statystyk bo to ktoś inny robi)
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]
    http_method_names = ["get", "patch"]

    def get_object(self):
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile

@extend_schema_view(
    get=extend_schema(tags=["genres"]),
    post=extend_schema(tags=["genres"], responses={
        201: OpenApiResponse(
                response=GenreSerializer,
                description="Dodanie gatunku (tylko administrator)"
            ),
        400: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Brakująca lub zajęta nazwa"
            ),
        401: OpenApiResponse(
                response=OpenApiTypes.OBJECT,
                description="Brak tokenu"
            ),
        403: OpenApiResponse(
                    response=OpenApiTypes.OBJECT,
                    description="Brak dostępu jako zwykły użytkownik (dostęp tylko jako admin)"
                )
})
)
class GenreListView(generics.ListCreateAPIView):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [IsAdminOrReadOnly]

BAD_REQUEST_400 = OpenApiResponse(
    response=OpenApiTypes.OBJECT,
    description="Niepoprawne dane"
)
UNAUTHORIZED_401 = OpenApiResponse(
    response=OpenApiTypes.OBJECT,
    description="Brak poprawnego uwierzytelniania"
)
FORBIDDEN_403 = OpenApiResponse(
    response=OpenApiTypes.OBJECT,
    description="Brak dostępu (brak uprawnień)"
)
NOT_FOUND_404 = OpenApiResponse(
    response=OpenApiTypes.OBJECT,
    description="Nie znaleniono zasobu"
)

@extend_schema_view(
    get=extend_schema(tags=["artists"]),
    post=extend_schema(tags=["artists"], responses={201: ArtistSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403})
)
class ArtistListView(generics.ListCreateAPIView):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer
    permission_classes = [IsAdminOrReadOnly]
    search_fields = ["name"]
    filterset_fields = ["country"]


@extend_schema_view(
    get=extend_schema(tags=["artists"], responses={200: ArtistSerializer, 404: NOT_FOUND_404}),
    put=extend_schema(tags=["artists"], responses={200: ArtistSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    patch=extend_schema(tags=["artists"], responses={200: ArtistSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    delete=extend_schema(tags=["artists"], responses={204: OpenApiResponse(description="Usunięto artystę"), 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404})
    )
class ArtistDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Artist.objects.all()
    serializer_class = ArtistSerializer
    permission_classes = [IsAdminOrReadOnly]

@extend_schema_view(
    get=extend_schema(tags=["albums"]),
    post=extend_schema(tags=["albums"], responses={201: AlbumSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403})
)
class AlbumListView(generics.ListCreateAPIView):
    queryset = Album.objects.select_related("artist")
    serializer_class = AlbumSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = AlbumFilter
    search_fields = ["title"]

@extend_schema_view(
    get=extend_schema(tags=["albums"], responses={200: AlbumSerializer, 404: NOT_FOUND_404}),
    put=extend_schema(tags=["albums"], responses={200: AlbumSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    patch=extend_schema(tags=["albums"], responses={200: AlbumSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    delete=extend_schema(tags=["albums"], responses={204: OpenApiResponse(description="Usunięto album"), 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404})
    )
class AlbumDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Album.objects.select_related("artist")
    serializer_class = AlbumSerializer
    permission_classes = [IsAdminOrReadOnly]

@extend_schema_view(
    get=extend_schema(tags=["tracks"]),
    post=extend_schema(tags=["tracks"], responses={201: TrackSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403})
)
class TrackListView(generics.ListCreateAPIView):
    queryset = Track.objects.select_related("artist", "album", "genre").prefetch_related("featured_artists")
    serializer_class = TrackSerializer
    permission_classes = [IsAdminOrReadOnly]
    filterset_class = TrackFilter
    search_fields = ["title", "artist__name", "album__title"]
    ordering_fields = ["release_year", "duration_sec", "created_at", "title"]

@extend_schema_view(
    get=extend_schema(tags=["tracks"], responses={200: TrackSerializer, 404: NOT_FOUND_404}),
    put=extend_schema(tags=["tracks"], responses={200: TrackSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    patch=extend_schema(tags=["tracks"], responses={200: TrackSerializer, 400: BAD_REQUEST_400, 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404}),
    delete=extend_schema(tags=["tracks"], responses={204: OpenApiResponse(description="Usunięto utwór"), 401: UNAUTHORIZED_401, 403: FORBIDDEN_403, 404: NOT_FOUND_404})
    )
class TrackDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = Track.objects.select_related("artist", "album", "genre").prefetch_related("featured_artists")
    serializer_class = TrackSerializer
    permission_classes = [IsAdminOrReadOnly]