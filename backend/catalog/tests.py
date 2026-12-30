from django.contrib.auth import get_user_model
from django.urls import reverse
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.test import APITestCase
from .models import UserProfile, Genre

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