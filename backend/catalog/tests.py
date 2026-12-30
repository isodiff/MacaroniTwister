from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from .models import UserProfile, Genre, Artist, Album, Track

User = get_user_model()

class RegisterTests(APITestCase):
    def setUp(self):
        self.url = reverse("catalog:register") #mo : name z urls.py
        self.data = { #przykladowe dane logowania
            "username": "Kacper",
            "email": "kacper123@example.com",
            "password": "MocneHaslo1!"
        }

    def test_register_success(self):
        response = self.client.post(self.url, self.data) #zapytanie wysyła client (wbudowana przeglądarka w APITestCase)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED) #sprawdza czy zwraca 201
        user = User.objects.get(username="Kacper")
        self.assertTrue(UserProfile.objects.filter(user=user).exists()) #w nawiasie jest to co sprawdza (czy istnieje UserProfile tego użytkownika)
        self.assertNotIn("password", response.data) #sprawdza czy nie zwraca hasła w odpowiedzi
        self.assertTrue(user.check_password(self.data["password"])) #sprawdza czy podane hasło pasuje do hasha hasła w bazie

    def test_register_missing_login(self):
        del self.data["username"]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data) #sprawdza czy w odpowiedzi jest błąd usuniętego pola

    def test_register_weak_password(self):
        self.data["password"] = "123"
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", response.data)
        self.assertEqual(User.objects.count(), 0) #sprawdza czy liczba użytkowników w bazie jest pusta (bo skoro rejestracja się nie udała to jest pusta, bo baza jest na początku pusta)

    def test_register_username_taken(self):#zajęty login
        User.objects.create_user(username="Kacper", password="JakiesHaslo2&") #create_user a nie create bo create_user hashuje hasło a potem sprawdzane są hashe
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("username", response.data)
        self.assertEqual(User.objects.count(), 1) #tu jeden bo jest już utworzony jeden uzytkownik i nie da sie dodac drugiego o tej samej nazwie


class LoginTests(APITestCase):
    def setUp(self):
        self.url = reverse("catalog:login")
        self.password = "MocneHaslo2!"
        self.user = User.objects.create_user(username="Kacper2", password=self.password) #create_user a nie create bo create_user hashuje hasło a potem sprawdzane są hashe
        self.data = {
            "username": "Kacper2",
            "password": self.password
        }

    def test_login_wrong_password(self): #dobry login, złe hasło
        self.data["password"] = "ZleHaslo"
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn("token", response.data) #przy złym logowaniu nie tworzy tokenu temu sprawdzamy czy w odp nie ma tokenu

    def test_login_success(self):
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        token = Token.objects.get(user=self.user)
        self.assertEqual(response.data["token"], token.key)

    def test_login_unknown_user(self):
        self.data["username"] = "NieMaGo"
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertNotIn("token", response.data)

    def test_login_twice_same_token(self): #dwa takie same tokeny, poprawne dane logowania
        first = self.client.post(self.url, self.data)
        second = self.client.post(self.url, self.data)

        self.assertEqual(first.status_code, status.HTTP_200_OK)
        self.assertEqual(second.status_code, status.HTTP_200_OK)
        self.assertEqual(first.data["token"], second.data["token"])
        self.assertEqual(Token.objects.count(), 1) #jeden użytkownik zalogował się dwukrodnie i dostał ten sam token, więc jest jeden w bazie

    def test_login_missing_password(self):
        del self.data["password"]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertNotIn("token", response.data)
        self.assertIn("password", response.data)


class LogoutTests(APITestCase):
    def setUp(self):
        self.url = reverse("catalog:logout")
        self.password = "MocneHaslo3!"
        self.user = User.objects.create_user(username="Kacper3", password=self.password)
        self.token = Token.objects.create(user=self.user)

    def test_logout_success(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}") #wysyłanie tokenu
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Token.objects.count(), 0)

    def test_logout_without_token(self):
        response = self.client.post(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Token.objects.count(), 1)

    def test_logout_token_stops_working(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Token {self.token.key}")

        first = self.client.post(self.url) #udane wylogowanie (usuwa token z bazy)
        second = self.client.post(self.url) #używa tokenu, którego nie ma w bazie więc klops

        self.assertEqual(first.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(second.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Token.objects.count(), 0)


class ProfileTests(APITestCase):
    def setUp(self):
        self.url = reverse("catalog:profile")
        self.user = User.objects.create_user(username="Kacper_Profil", email="kacper.profil@example.com", password="MocneHasloP!")
        self.profile = UserProfile.objects.create(user=self.user, bio="Stare bio")
        self.client.force_authenticate(user=self.user) #pomija token i traktuje mnie jako tą konkretną osobę

    def test_profile_get(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("username", response.data)
        self.assertIn("bio", response.data)
        self.assertEqual(response.data["username"], self.user.username)
        self.assertEqual(response.data["bio"], self.profile.bio)

    def test_profile_guest(self):
        self.client.force_authenticate(user=None) #jako osoba niezalogowana
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_profile_update_bio(self):
        response = self.client.patch(self.url, {"bio": "Nowe bio"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.profile.refresh_from_db() #ponowne wczytanie profilu z bazy
        self.assertEqual("Nowe bio", self.profile.bio)

    def test_profile_favorite_genres(self):
        genre = Genre.objects.create(name="Rock")
        response = self.client.patch(self.url, {"favorite_genres": [genre.id]})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn(genre, self.profile.favorite_genres.all())

    def test_profile_unknown_genre(self):
        response = self.client.patch(self.url, {"favorite_genres": [999]})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("favorite_genres", response.data)

    def test_profile_username_read_only(self): #nie da się zmienić loginu
        response = self.client.patch(self.url, {"username": "admin"})

        self.assertEqual(response.status_code, status.HTTP_200_OK) #pola read only są pomijane bez błędu
        self.user.refresh_from_db()
        self.assertEqual("Kacper_Profil", self.user.username)


class GenreTests(APITestCase):
    def setUp(self):
        self.url = reverse("catalog:genres")
        self.user = User.objects.create_user(username="Bufon", password="AssdaffNi217h!")
        self.admin = User.objects.create_user(username="Admin", password="AssdaffNi217hafd!", is_staff=True)
        self.genre = Genre.objects.create(name="Rock", description="faebjhfds") #jest w bazie
        self.data = {"name": "Pop", "description": "Jakiś opis"} #dane dopiero do wysłania

    def test_genre_list_guest(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], self.genre.name)

    def test_genre_create_guest(self): #gość nie może dodać gatunku
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Genre.objects.count(), 1)

    def test_genre_create_user(self): #zwykłe konto też nie może
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Genre.objects.count(), 1)

    def test_genre_create_admin(self): #administrator może
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Genre.objects.filter(name="Pop").exists())

    def test_genre_name_taken(self):
        self.client.force_authenticate(user=self.admin)
        self.data["name"] = self.genre.name
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertEqual(Genre.objects.count(), 1)

    def test_genre_missing_name(self): #nazwa jest wymagana
        self.client.force_authenticate(user=self.admin)
        del self.data["name"]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("name", response.data)
        self.assertEqual(Genre.objects.count(), 1)

class ArtistTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Kacper_Artysci")
        self.admin = User.objects.create_user(username="Admin_Artysci", is_staff=True)
        self.artist = Artist.objects.create(name="Imagine Dragons", country="US") #dane w bazie
        self.other = Artist.objects.create(name="Bastille", country="UK") #dane w bazie
        self.url = reverse("catalog:artists")
        self.detail_url = reverse("catalog:artist-details", args=[self.artist.id])
        self.album = Album.objects.create(title="Evolve", artist=self.artist, release_year=2012)
        self.data = {"name": "AJR", "country": "US"} #dane dopiero do wysłania

    def test_artist_list_guest(self): #gość widzi obu wykonawców
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_artist_search(self):
        response = self.client.get(self.url, {"search": "ima"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Imagine Dragons")

    def test_artist_filter_country(self):
        response = self.client.get(self.url, {"country": "US"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["name"], "Imagine Dragons")

    def test_artist_create_guest(self):
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Artist.objects.count(), 2)

    def test_artist_create_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Artist.objects.count(), 2)

    def test_artist_create_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Artist.objects.filter(name="AJR", country="US").exists())

    def test_artist_missing_country(self):#kraj jest wymgany
        self.client.force_authenticate(user=self.admin)
        del self.data["country"]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("country", response.data)

    def test_artist_details(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["name"], self.artist.name)

    def test_artist_not_found(self):
        response = self.client.get(reverse("catalog:artist-details", args=[999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_artist_update_admin(self): #PATCH zmienia tylko wysłane pole
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(self.detail_url, {"bio": "Zespół rockowy"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.artist.refresh_from_db()
        self.assertEqual(self.artist.bio, "Zespół rockowy")
        self.assertEqual(self.artist.name, "Imagine Dragons")

    def test_artist_update_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.patch(self.detail_url, {"name": "Zmieniona"})

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.artist.refresh_from_db()
        self.assertEqual(self.artist.name, "Imagine Dragons")

    def test_artist_delete_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(Artist.objects.filter(id=self.artist.id).exists())
        self.assertTrue(Album.objects.filter(id=self.album.id).exists())

    def test_artist_delete_admin(self):#razem z wykonawcą znikają jego albumy
        Album.objects.create(title="Evolve", artist=self.artist, release_year=2017)
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Artist.objects.filter(id=self.artist.id).exists())
        self.assertEqual(Album.objects.count(), 0)


class AlbumTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Kacper_Albumy")
        self.admin = User.objects.create_user(username="Admin_Albumy", is_staff=True)
        self.artist = Artist.objects.create(name="Imagine Dragons", country="US")
        self.other_artist = Artist.objects.create(name="Bastille", country="UK")
        self.album = Album.objects.create(title="Night Visions", artist=self.artist, release_year=2012)
        self.other_album = Album.objects.create(title="Bad Blood", artist=self.other_artist, release_year=2013)
        self.url = reverse("catalog:albums")
        self.detail_url = reverse("catalog:albums-details", args=[self.album.id])
        self.data = {"title": "Evolve", "artist": self.artist.id, "release_year": 2017} 

    def test_album_list_guest(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_album_search(self):
        response = self.client.get(self.url, {"search": "night"})

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Night Visions")

    def test_album_filter_artist(self):
        response = self.client.get(self.url, {"artist": self.other_artist.id})

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Bad Blood")

    def test_album_filter_year(self): #filtr year z filters.py
        response = self.client.get(self.url, {"year": 2012})

        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "Night Visions")

    def test_album_create_guest(self):
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Album.objects.count(), 2)

    def test_album_create_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Album.objects.count(), 2)

    def test_album_create_admin(self):#odpowiedź zawiera też nazwe wykonawcy
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["artist_name"], "Imagine Dragons")
        self.assertTrue(Album.objects.filter(title="Evolve", artist=self.artist).exists())

    def test_album_unknown_artist(self): #nie ma wykonawcy o takim numerze
        self.client.force_authenticate(user=self.admin)
        self.data["artist"] = 999
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("artist", response.data)

    def test_album_details(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Night Visions")
        self.assertEqual(response.data["artist_name"], "Imagine Dragons")

    def test_album_not_found(self):
        response = self.client.get(reverse("catalog:albums-details", args=[999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_album_update_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(self.detail_url, {"release_year": 2015})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.album.refresh_from_db()
        self.assertEqual(self.album.release_year, 2015)

    def test_album_delete_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Album.objects.count(), 2)

    def test_album_delete_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Album.objects.filter(id=self.album.id).exists())

class TrackTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="Kacper_Utwory")
        self.admin = User.objects.create_user(username="Admin_Utwory", is_staff=True)
        self.rock = Genre.objects.create(name="Rock")
        self.pop = Genre.objects.create(name="Pop")
        self.artist = Artist.objects.create(name="Imagine Dragons", country="US")
        self.other_artist = Artist.objects.create(name="Bastille", country="UK")
        self.album = Album.objects.create(title="Night Visions", artist=self.artist, release_year=2012)
        self.track = Track.objects.create(
            title="Radioactive", artist=self.artist, album=self.album, genre=self.rock,
            release_year=2012, duration_sec=187, song_url="https://example.com/radioactive"
        )
        self.other_track = Track.objects.create( #utwór bez albumu
            title="Pompeii", artist=self.other_artist, genre=self.pop,
            release_year=2013, duration_sec=214, song_url="https://example.com/pompeii"
        )
        self.url = reverse("catalog:tracks")
        self.detail_url = reverse("catalog:tracks-details", args=[self.track.id])
        self.data = { #tylko wymagane pola
            "title": "Demons",
            "artist": self.artist.id,
            "genre": self.rock.id,
            "release_year": 2012,
            "duration_sec": 177,
            "song_url": "https://example.com/demons"
        }

    def test_track_list_guest(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)

    def test_track_search(self):
        for text in ["radioactive", "imagine", "night"]:
            with self.subTest(search=text):
                response = self.client.get(self.url, {"search": text})

                self.assertEqual(response.data["count"], 1)
                self.assertEqual(response.data["results"][0]["title"], "Radioactive")

    def test_track_filters(self): # kazdy filtr powinien znaleźć tylko Radioactive
        filters = {
            "artist": self.artist.id,
            "album": self.album.id,
            "genre": self.rock.id,
            "year": 2012
        }
        for name, value in filters.items():
            with self.subTest(filter=name):
                response = self.client.get(self.url, {name: value})

                self.assertEqual(response.data["count"], 1)
                self.assertEqual(response.data["results"][0]["title"], "Radioactive")

    def test_track_ordering(self):
        shortest = self.client.get(self.url, {"ordering": "duration_sec"})
        longest = self.client.get(self.url, {"ordering": "-duration_sec"})

        self.assertEqual(shortest.data["results"][0]["title"], "Radioactive")
        self.assertEqual(longest.data["results"][0]["title"], "Pompeii")

    def test_track_create_guest(self):
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(Track.objects.count(), 2)

    def test_track_create_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Track.objects.count(), 2)

    def test_track_create_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["artist_name"], "Imagine Dragons")
        self.assertEqual(response.data["genre_name"], "Rock")
        self.assertIsNone(response.data["album"])
        self.assertTrue(Track.objects.filter(title="Demons").exists())

    def test_track_create_featured_artists(self):
        self.client.force_authenticate(user=self.admin)
        self.data["featured_artists"] = [self.other_artist.id]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        track = Track.objects.get(title="Demons")
        self.assertIn(self.other_artist, track.featured_artists.all())

    def test_track_missing_song_url(self): # link do utworu jest wymagany
        self.client.force_authenticate(user=self.admin)
        del self.data["song_url"]
        response = self.client.post(self.url, self.data)

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("song_url", response.data)

    def test_track_details(self):
        response = self.client.get(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Radioactive")
        self.assertEqual(response.data["album_title"], "Night Visions")

    def test_track_not_found(self):
        response = self.client.get(reverse("catalog:tracks-details", args=[999]))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_track_update_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.patch(self.detail_url, {"title": "Radioactive (Live)"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.track.refresh_from_db()
        self.assertEqual(self.track.title, "Radioactive (Live)")

    def test_track_delete_user(self):
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)
        self.assertEqual(Track.objects.count(), 2)

    def test_track_delete_admin(self):
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(self.detail_url)

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Track.objects.filter(id=self.track.id).exists())

    def test_track_stays_after_album_delete(self): #usunięcie albumu nie usuwa utworu
        self.client.force_authenticate(user=self.admin)
        response = self.client.delete(reverse("catalog:albums-details", args=[self.album.id]))

        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.track.refresh_from_db()
        self.assertIsNone(self.track.album)