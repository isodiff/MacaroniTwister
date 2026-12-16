# MusicMatch - aplikacja do katalogowania i rekomendowania piosenek

## 1. Cel projektu
**MusicMatch** to aplikacja webowa w architekturze klient-serwer umożliwiająca użytkownikom przeglądanie katalogu utworów muzycznych, ocenianie ich, pisanie recenzji, tworzenie własnych playlist oraz korzystanie z inteligentnego systemu rekomendacji i analizy trendów muzycznych (Data Science).

---
## 2. Użytkownicy i ich potrzeby
| Rola                      | Potrzeby i uprawnienia                                                                                                                                                                                                                              |
| :------------------------ | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Gość (niezalogowany)**  | Przeglądanie katalogu utworów, albumów i wykonawców, wyszukiwanie i filtrowanie, podgląd rankingów i ogólnych statystyk, rejestracja/logowanie.                                                                                                     |
| **Zalogowany użytkownik** | Ocenianie utworów (1-5 gwiazdek), dodawanie recenzji i komentarzy, zarządzanie własnymi playlistami (w tym "Ulubione" i "Do przesłuchania później"), obserwowanie wykonawców, personalizacja profilu, otrzymywanie spersonalizowanych rekomendacji. |
| **Administrator**         | Pełne zarządzanie katalogiem (CRUD utworów, albumów, wykonawców i gatunków), moderacja recenzji, aktualizacja danych z MusicBrainz API.                                                                                                             |

---
## 3. Zakres funkcjonalności

### Podstawowe
- Rejestracja i logowanie użytkowników (API + tokeny/sesje)
- Katalog utworów (tytuł, wykonawca, album, rok wydania, gatunek, czas trwania, tempo/BPM, język, opis/tekst, linki, okładka)
- Pełny CRUD utworów, albumów i wykonawców (administrator)
- Wyszukiwanie i filtrowanie według tytułu, wykonawcy, albumu, gatunku oraz roku wydania
- Ocenianie utworów w skali gwiazdkowej (1-5)
- Tworzenie i zarządzanie własnymi playlistami, listą "Ulubione" oraz "Do przesłuchania później"
- Rankingi najpopularniejszych i najwyżej ocenianych utworów oraz albumów
- Wyświetlanie linków do piosenek (np. YouTube / Spotify / MusicBrainz)

### Rozszerzone
- Dodawanie recenzji i komentarzy do utworów lub całych albumów
- Tworzenie listy ulubionych utworów i obserwowanych wykonawców
- Personalizowany profil użytkownika (awatar, bio, własne statystyki)
- Automatyczne dodawanie utworów do ulubionych, gdy użytkownik da ocenę $\ge 4$
- Integracja z zewnętrznym API (MusicBrainz + Cover Art Archive) do uzupełniania metadanych i okładek
- Dashboard analityczny z wykresami (Chart.js): najpopularniejsze gatunki, topowi artyści, trendy w ocenach
- Kompletna dokumentacja API (Swagger UI / OpenAPI pod `/api/docs/`)

### Element Data Science
- **System rekomendacji** - rekomendacje na podstawie cech utworów (gatunek, tempo, język, długość, wykonawca) oraz historii ocen użytkownika
- **Klasteryzacja utworów** - grupowanie cech muzycznych (K-Means) z wizualizacją na dashboardzie
- **Analiza trendów i preferencji** - analiza zmian ocen i popularności gatunków w czasie

---
## 4. Architektura i technologie (Jednolity backend Django)
- **Backend i API:** Django + Django REST Framework + Swagger UI, jeden spójny serwis podzielony na aplikacje `catalog` (katalog, użytkownicy, oceny, recenzje, playlisty) oraz `analytics` (Data Science: `pandas`, `NumPy`, `scikit-learn`)
- **Baza danych:** SQLite z Django ORM
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript (`fetch()`), Chart.js
- **Zewnętrzne API:** MusicBrainz API + Cover Art Archive
---
## 5. Podział obowiązków w zespole (4 paczki)
- **Kacper Arendt** - architektura Django, autoryzacja i uprawnienia, CRUD API katalogu, dokumentacja OpenAPI/Swagger
- **Bogdan Cimoch** - projekt i implementacja bazy danych (ERD, modele Django ORM, migracje), logika biznesowa (oceny, recenzje, playlisty, obserwowanie, rankingi)
- **Szymon Jakubecki** - aplikacja Django `analytics`: endpointy analityczne i moduł Data Science (rekomendacje, podobieństwa, klasteryzacja K-Means, analiza trendów)
- **Michał Gryc** - frontend (HTML/CSS/Bootstrap/JS `fetch()`), wykresy Chart.js, integracja z MusicBrainz API i zasilanie bazy danych (`seed_music`)
---
## 6. Schemat bazy danych

# Schemat bazy danych - MusicMatch (Etap 1)

**Silnik bazy danych:** SQLite (`backend/db.sqlite3`) obsługiwana w całości przez Django ORM (współdzielona przez aplikacje `catalog` i `analytics`).

### Diagram bazy danych

```mermaid
erDiagram
    AUTH_USER ||--|| USER_PROFILE : "ma profil"
    AUTH_USER ||--o{ RATING : "wystawia"
    AUTH_USER ||--o{ REVIEW : "pisze"
    AUTH_USER ||--o{ PLAYLIST : "tworzy"
    AUTH_USER ||--o{ FOLLOWED_ARTIST : "obserwuje"

    GENRE ||--o{ TRACK : "klasyfikuje"
    ARTIST ||--o{ ALBUM : "wydaje"
    ARTIST ||--o{ TRACK : "wykonuje"
    ARTIST ||--o{ FOLLOWED_ARTIST : "jest obserwowany"

    ALBUM ||--o{ TRACK : "zawiera"
    ALBUM ||--o{ REVIEW : "otrzymuje"

    TRACK ||--o{ RATING : "otrzymuje"
    TRACK ||--o{ REVIEW : "otrzymuje"
    TRACK ||--o{ PLAYLIST_TRACK : "nalezy do"
    PLAYLIST ||--o{ PLAYLIST_TRACK : "zawiera"

    USER_PROFILE {
        int id PK
        int user_id FK "UNIQUE"
        string bio
        string avatar_url
        string favorite_genres
        datetime created_at
    }

    GENRE {
        int id PK
        string name "UNIQUE"
        string description
    }

    ARTIST {
        int id PK
        string name "UNIQUE"
        string country
        string bio
        string image_url
        string musicbrainz_id "NULLABLE"
    }

    ALBUM {
        int id PK
        string title
        int artist_id FK
        int release_year
        string cover_url
        string musicbrainz_id "NULLABLE"
    }

    TRACK {
        int id PK
        string title
        int artist_id FK
        int album_id FK "NULLABLE"
        int genre_id FK
        int release_year
        int duration_sec
        float tempo_bpm "NULLABLE (Data Science)"
        string language "np. pl, en"
        text lyrics_or_description
        string external_url "link YouTube/Spotify/MB"
        string preview_url "opcjonalny audio preview"
        string musicbrainz_id "NULLABLE"
        datetime created_at
    }

    RATING {
        int id PK
        int user_id FK
        int track_id FK
        int score "1..5"
        datetime created_at
        datetime updated_at
    }

    REVIEW {
        int id PK
        int user_id FK
        int track_id FK "NULLABLE"
        int album_id FK "NULLABLE"
        text content
        datetime created_at
        datetime updated_at
    }

    PLAYLIST {
        int id PK
        int user_id FK
        string name
        string playlist_type "custom | favorites | listen_later"
        text description
        bool is_public
        datetime created_at
    }

    PLAYLIST_TRACK {
        int id PK
        int playlist_id FK
        int track_id FK
        int position
        datetime added_at
    }

    FOLLOWED_ARTIST {
        int id PK
        int user_id FK
        int artist_id FK
        datetime created_at
    }
```

### Kluczowe ograniczenia i reguły integralności
- **`RATING`**: unikalna para `(user_id, track_id)` - użytkownik może mieć jedną aktywną ocenę (1–5) na dany utwór (może ją aktualizować).
- **`PLAYLIST_TRACK`**: unikalna para `(playlist_id, track_id)` - ten sam utwór nie duplikuje się w obrębie jednej playlisty.
- **`FOLLOWED_ARTIST`**: unikalna para `(user_id, artist_id)`.
- **`PLAYLIST`**: dla każdego użytkownika automatycznie utrzymywane są specjalne playlisty systemowe typu `favorites` ("Ulubione") oraz `listen_later` ("Do przesłuchania później").
- Wystawienie lub aktualizacja oceny `score >= 4` automatycznie dodaje utwór do playlisty `favorites` danego użytkownika.
- **`REVIEW`**: ograniczenie `CHECK` - recenzja dotyczy albo `track_id`, albo `album_id` (dokładnie jedno z pól jest ustawione).
- **Cechy pod Data Science (`TRACK`)**: `genre_id`, `tempo_bpm`, `language`, `duration_sec`, `release_year`, `artist_id` + historia ocen `RATING` stanowią zbiór wejściowy dla silnika rekomendacji i klasteryzacji K-Means w aplikacji Django `analytics`.

---
## 7. Lista endpointów API
- **Adres bazowy:** `http://127.0.0.1:8000/api/`
- **Dokumentacja Swagger UI (OpenAPI):** `http://127.0.0.1:8000/api/docs/`
- **Schemat OpenAPI JSON:** `http://127.0.0.1:8000/api/schema/`
### System i dokumentacja:
| Metoda | Endpoint                 | Opis                                                            | Kody HTTP |
| :----- | :----------------------- | :-------------------------------------------------------------- | :-------- |
| `GET`  | `/api/health/`           | Status działania backendu Django i zarejestrowanych modułów     | `200`     |
| `GET`  | `/api/analytics/health/` | Status modułu analitycznego `analytics` i gotowości bazy SQLite | `200`     |
| `GET`  | `/api/docs/`             | Dokumentacja Swagger UI (OpenAPI) dla całego API                | `200`     |
### Autoryzacja i profil użytkownika
| Metoda | Endpoint | Opis | Kody HTTP |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register/` | Rejestracja nowego użytkownika | `201`, `400` |
| `POST` | `/api/auth/login/` | Logowanie i zwrot tokenu autoryzacyjnego | `200`, `400`, `401` |
| `POST` | `/api/auth/logout/` | Wylogowanie (unieważnienie tokenu) | `204`, `401` |
| `GET` / `PATCH` | `/api/profile/` | Pobranie i edycja profilu (bio, awatar, statystyki) | `200`, `400`, `401` |
### Katalog muzyczny (CRUD + wyszukiwanie i filtrowanie)
| Metoda | Endpoint | Opis | Kody HTTP |
| :--- | :--- | :--- | :--- |
| `GET` / `POST` | `/api/genres/` | Lista gatunków / dodanie gatunku (admin) | `200`, `201`, `400`, `403` |
| `GET` / `POST` | `/api/artists/` | Lista wykonawców (`?search=`, `?country=`) / dodanie (admin) | `200`, `201`, `400`, `403` |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/artists/{id}/` | Szczegóły, edycja i usunięcie wykonawcy | `200`, `204`, `403`, `404` |
| `POST` / `DELETE` | `/api/artists/{id}/follow/` | Obserwowanie / przestanie obserwowania wykonawcy | `200`, `201`, `204`, `401` |
| `GET` / `POST` | `/api/albums/` | Lista albumów (`?search=`, `?artist=`, `?year=`) / dodanie (admin) | `200`, `201`, `400`, `403` |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/albums/{id}/` | Szczegóły, edycja i usunięcie albumu | `200`, `204`, `403`, `404` |
| `GET` / `POST` | `/api/tracks/` | Lista utworów (`?search=`, `?genre=`, `?artist=`, `?album=`, `?year=`, `?ordering=`) / dodanie (admin) | `200`, `201`, `400`, `403` |
| `GET` / `PUT` / `PATCH` / `DELETE` | `/api/tracks/{id}/` | Szczegóły, edycja i usunięcie utworu | `200`, `204`, `403`, `404` |
| `POST` | `/api/tracks/{id}/enrich-musicbrainz/` | Uzupełnienie metadanych i okładki przez MusicBrainz API (admin) | `200`, `403`, `404`, `502` |

### Oceny, recenzje, playlisty i rankingi
| Metoda                     | Endpoint                      | Opis                                                                                       | Kody HTTP                         |
| :------------------------- | :---------------------------- | :----------------------------------------------------------------------------------------- | :-------------------------------- |
| `POST`                     | `/api/tracks/{id}/rate/`      | Wystawienie/aktualizacja oceny (1–5); ocena ≥ 4 automatycznie dodaje utwór do "Ulubionych" | `200`, `201`, `400`, `401`        |
| `GET` / `POST`             | `/api/reviews/`               | Lista recenzji (`?track=`, `?album=`) / dodanie nowej recenzji                             | `200`, `201`, `400`, `401`        |
| `DELETE`                   | `/api/reviews/{id}/`          | Usunięcie własnej recenzji (lub przez admina)                                              | `204`, `403`, `404`               |
| `GET` / `POST`             | `/api/playlists/`             | Lista playlist użytkownika / utworzenie własnej playlisty                                  | `200`, `201`, `400`, `401`        |
| `GET` / `PATCH` / `DELETE` | `/api/playlists/{id}/`        | Szczegóły, edycja i usunięcie playlisty                                                    | `200`, `204`, `403`, `404`        |
| `POST` / `DELETE`          | `/api/playlists/{id}/tracks/` | Dodanie lub usunięcie utworu z playlisty                                                   | `200`, `201`, `204`, `400`, `404` |
| `GET`                      | `/api/rankings/tracks/`       | Najpopularniejsze i najwyżej oceniane utwory                                               | `200`                             |
| `GET`                      | `/api/rankings/albums/`       | Najwyżej oceniane albumy                                                                   | `200`                             |

### Moduł analityczny i Data Science (aplikacja Django `analytics`)
| Metoda | Endpoint | Opis | Kody HTTP |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/recommendations/{user_id}/` | Spersonalizowane rekomendacje utworów (cechy muzyczne + historia ocen) wraz z wyjaśnieniem dopasowania | `200`, `404` |
| `GET` | `/api/recommendations/similar/{track_id}/` | Utwory najbardziej podobne do wybranego utworu (podobieństwo kosinusowe) | `200`, `404` |
| `GET` | `/api/analytics/clusters/` | Klasteryzacja utworów (K-Means po tempie, czasie trwania, roku i gatunku) | `200` |
| `GET` | `/api/analytics/trends/` | Trendy ocen i popularności gatunków muzycznych w czasie | `200` |
| `GET` | `/api/analytics/dashboard/` | Zbiorcze metryki dla dashboardu (top gatunki, top artyści, rozkład ocen) | `200` |
