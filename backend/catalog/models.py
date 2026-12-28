from django.db import models
from django.conf import settings

class Genre(models.Model):
    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Gatunek"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Opis gatunku"
    )
    class Meta:
        verbose_name = "Gatunek"
        verbose_name_plural = "Gatunki"
        ordering=["name"]
    def __str__(self):
        return self.name

class Artist(models.Model):
    name = models.CharField(
        max_length=150,
        unique=True,
        verbose_name="Wykonawca"
    )   
    bio = models.TextField(
        blank=True,
        verbose_name="Biografia Wykonawcy"
    )
    country = models.CharField(
        verbose_name="Kraj pochodzenia",
        blank=False
    )
    image_url = models.URLField(
        blank=True, verbose_name="Adres URL zdjęcia"
    )
    # TODO: na razie nie mamy pojecia jak to ogarnac senswnie
    # musicbrainz_id = model.IntegerField()
    class Meta:
        verbose_name = "Wykonawca"
        verbose_name_plural = "Wykonawcy"
        ordering=["name"]
    def __str__(self):
        return self.name

class Album(models.Model):
    title = models.CharField(
        verbose_name="Tytuł albumu",
        max_length=156,
        null=False,
        blank=False
    )
    artist = models.ForeignKey(
        Artist,
        on_delete=models.CASCADE,
        related_name="Album",
        verbose_name="Artysta",
        null=False,
        blank=False

    )
    release_year = models.PositiveSmallIntegerField(
        null=False,
        verbose_name="Rok wydania"
    )
    cover_url = models.URLField(blank=True, verbose_name="Adres URL okładki albumu")
    # TODO: na razie nie mamy pojecia jak to ogarnac senswnie
    # musicbrainz_id = model.IntegerField()
    class Meta:
        verbose_name = "Album"
        verbose_name_plural = "Albumina"
        ordering=["-release_year"]
    def __str__(self):
        return self.title
class Track(models.Model):
    title = models.CharField(
        verbose_name="Tytuł utworu",
        max_length=156,
        null=False,
        blank=False
    )
    artist = models.ForeignKey(
        Artist,
        on_delete=models.CASCADE,
        related_name="Utwor",
        verbose_name="Wykonawca"
    )
    featured_artists = models.ManyToManyField(
        Artist,
        blank=True,
        related_name="featured_on"
    )
    album = models.ForeignKey(
        Album,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="Utwor",
        verbose_name="Album"
    )#dokonczyc\
    genre = models.ForeignKey(
        Genre,
        on_delete=models.PROTECT,
        related_name="Utwor",
        verbose_name="Gatunek"
    )
    release_year = models.PositiveSmallIntegerField(
        null=False,
        verbose_name="Rok wydania"
    )
    duration_sec = models.PositiveSmallIntegerField(
        null=False,
        verbose_name="Długość utworu w sekundach",
    )
    tempo_bpm = models.FloatField(
        verbose_name="Tempo utworu podawane w uderzeniach na minutę",
        null=True, blank=True
    )
    lanuage = models.CharField(
        # ISO 639-1
        max_length=2,
        blank=True,
        verbose_name="Język utworu"
    )
    lyrics = models.TextField(blank=True, verbose_name="Tekst utowru")
    song_url = models.URLField(null=False, verbose_name="Adres URL prowadzący do danego utowru muzcznego (np. YouTube, Spotify, Soundcloud, Wikipedia)")
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data dodania")
    # musicbrainz_id = models.IntegerField() # GRYCU TO CHYBA BEDZIE STRING ZAMIST INTA
    class Meta:
        verbose_name = "Utwór"
        verbose_name_plural = "Utwory"
        ordering=["-created_at"]
    def __str__(self):
        return self.title

class UserProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="Profil",
        verbose_name="Użytkownik",
        null=False
    )
    bio = models.TextField(
        blank=True, verbose_name="O mnie"
    )
    avatar_url = models.URLField(blank=True, verbose_name="Adres URL zdjęcia profilowego")
    # TODO: jakis domyslny avatar ogarnac jak juz bedzie frontend
    favorite_genres = models.ManyToManyField(
        Genre,
        blank=True,
        related_name="Ulubione",
        verbose_name="Ulubione gatunki"

    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data utworzenia")
    class Meta:
        verbose_name = "Profil użytkownika"
        verbose_name_plural = "Profile użytkowników"
        ordering=["-created_at"]
    def __str__(self):
        return f"Profil: {self.user}"
class Rating(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="Ocena",
        verbose_name="Użytkownik"
    )
    track = models.ForeignKey(
        Track,
        on_delete=models.CASCADE,
        related_name="Ocena",
        verbose_name="Utwór",
        null=False
    )
    score = models.PositiveSmallIntegerField(
        null=False,
        verbose_name="Ocena (od 1 do 5)"
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data utworzenia")
    updated_at = models.DateTimeField(
        auto_now=True, verbose_name="Data aktualizacji"
    )
    class Meta:
        verbose_name = "Ocena"
        verbose_name_plural = "Oceny"
        ordering=["-updated_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "track"],
                name="unique_user_track_rating"
            ),
            models.CheckConstraint(
                condition=models.Q(score__gte=1) & models.Q(score__lte=5),
                name="rating_score_range_1_5"
            ),
        ]
    def __str__(self):
        return f"{self.user} – {self.track}: {self.score}/5"

class Review(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="Recenzja",
        verbose_name="Użytkownik"
    )
    track = models.ForeignKey(
        Track,
        on_delete=models.CASCADE,
        null=True, blank=True,
        related_name="Recenzja",
        verbose_name="Utwór"
    )
    album = models.ForeignKey(
        Album,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="Recenzja",
        verbose_name="Album"
    )
    content = models.TextField(
        blank=False, verbose_name="Treść recenzjii"
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data utworzenia")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="Data aktualizacji")
    class Meta:
        verbose_name = "Recenzja"
        verbose_name_plural = "Recenzje"
        ordering=["-created_at"]
        constraints = [
            models.CheckConstraint(
                condition=(
                    (models.Q(track__isnull=True) & models.Q(album__isnull=False))
                    | (models.Q(track__isnull=False) & models.Q(album__isnull=True))
                ),
                name="review_exactly_one_target"
            )
        ]
    def __str__(self):
        target = self.track if self.track_id is not None else self.album
        return f"Recenzja: {self.user} – {target}"

class Playlist(models.Model):
    class PlaylistType(models.TextChoices):
        CUSTOM = "custom", "Własna"
        FAVORITES = "favorites", "Ulubione"
        LISTEN_LATER = "listen_later", "Do odsłuchania później"
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="Playlista",
        verbose_name="Użytkownik"
    )
    name = models.CharField(
        verbose_name="Nazwa playlisy",
        max_length=150,
        null=False,
        blank=False
    )
    description = models.TextField(blank=True, verbose_name="Opis playlisty")
    playlist_type = models.CharField(
        max_length=20,
        choices=PlaylistType.choices,
        default=PlaylistType.CUSTOM,
        verbose_name="Typ playlisty"
    )#dokonczyc
    is_public = models.BooleanField(
        default=False, verbose_name="Czy publiczna"
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data utworzenia")
    # TODO: ogarnac czy kazdy moze miec tylko jedna ulubiona czy wiecej
    class Meta:
        verbose_name = "Playlista"
        verbose_name_plural = "Playlisty"
        ordering=["-created_at"]
    def __str__(self):
        return f"{self.name} ({self.user})"
class PlaylistTrack(models.Model):
    playlist = models.ForeignKey(
        Playlist,
        on_delete=models.CASCADE,
        related_name="UtworNaPlayliscie",
        verbose_name="Playlista"
    )
    track = models.ForeignKey(
        Track,
        on_delete=models.CASCADE,
        related_name="NaPlayliscie",
        verbose_name="Utwór"
    )
    position = models.PositiveIntegerField(null=False, verbose_name="Pozycja utworu na playliscie")
    # TODO: nie wiemy jak sie bedzie zmieniac kolejnosc jak ktos cos usunie
    added_at = models.DateTimeField(auto_now_add=True, verbose_name="Data dodania")
    class Meta:
        verbose_name = "Utwór na playliście"
        verbose_name_plural = "Utwory na playlistach"
        ordering=["position", "added_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["playlist", "track"],
                name="unique_track_per_playlist"
            )
        ]
    def __str__(self):
        return f"{self.playlist} – {self.position}. {self.track}"

class FollowedArtist(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="Obserwowani",
        verbose_name="Użytkownik"
    )
    artist = models.ForeignKey(
        Artist,
        on_delete=models.CASCADE,
        related_name="Obserwujacy",
        verbose_name="Wykonawca"
    )
    created_at = models.DateTimeField(auto_now_add=True, null=False, verbose_name="Data zaobserwowania")
    # dokonczyc
    class Meta:
        verbose_name = "Obserwowany wykonawca"
        verbose_name_plural = "Obserwowani wykonawcy"
        ordering=["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "artist"],
                name="unique_user_followed_artist"
            ),
        ]
    def __str__(self):
        return f"{self.user} obserwuje {self.artist}"
