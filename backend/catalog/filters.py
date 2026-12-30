import django_filters
from .models import Album, Track

class AlbumFilter(django_filters.FilterSet):
    year = django_filters.NumberFilter(field_name="release_year") #żeby ?year= wyszukiwało po polu release_year w bazie danych

    class Meta:
        model = Album
        fields = ["artist"]

class TrackFilter(django_filters.FilterSet):
    year = django_filters.NumberFilter(field_name="release_year") #żeby ?year= wyszukiwało po polu release_year w bazie danych

    class Meta:
        model = Track
        fields = ["artist", "album", "genre"]