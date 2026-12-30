# serializer będzie sprawdzał przychodzący JSON i zamieniał go na obiekt w bazie, a potem z powrotem na JSON (będzie sprawdzał rejestrację nowego użytkownika)

from rest_framework import serializers
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import transaction 
from .models import UserProfile, Genre, Artist, Album, Track

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    class Meta:
        model = User
        fields = ["id", "username", "email", "password"]

    @transaction.atomic
    def create(self, validate_data):
        user = User.objects.create_user(**validate_data)
        UserProfile.objects.create(user=user)
        return user

class LoginSerializer(serializers.Serializer): #tu zwykły Serializer a nie Model bo nic nie tworzymy tylko sprawdzamy (Model odrzucałby każde istniejące konto)
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)

class ProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source="user.username", read_only=True)
    email = serializers.EmailField(source="user.email", read_only=True)

    class Meta:
        model = UserProfile
        fields = ["username", "email", "bio", "avatar_url", "favorite_genres", "created_at"]

class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ["id", "name", "description"]

class ArtistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artist
        fields = ["id", "name", "bio", "country", "image_url"]

class AlbumSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source="artist.name", read_only=True)
    class Meta:
        model = Album
        fields = ["id", "title", "artist", "artist_name", "release_year", "cover_url"]

class TrackSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source="artist.name", read_only=True)
    album_title = serializers.CharField(source="album.title", read_only=True, allow_null=True)
    genre_name = serializers.CharField(source="genre.name", read_only=True)

    class Meta:
        model = Track
        fields = ["id", "title", "artist", "artist_name", "album_title", "genre_name", "featured_artists", "album", "genre", "release_year", "duration_sec", "tempo_bpm", "lanuage", "lyrics", "song_url", "created_at"]