from django.db import models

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

