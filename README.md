# PAWP-Projekt

# Autorzy
- Michał Gryc
- Bogdan Cimoch (isodiff)
- Kacper Arendt
- Szymon Jakubecki (Kedial)

# Temat: MusicMatch – aplikacja do katalogowania i rekomendowania piosenek

## Cel projektu
Aplikacja umożliwiająca użytkownikom przeglądanie biblioteki utworów muzycznych, ocenianie ich, tworzenie własnych playlist oraz korzystanie z systemu rekomendacji dopasowującego piosenki na podstawie ocen użytkownika i preferowanych gatunków.

## Podstawowe funkcjonalności
- Rejestracja i logowanie użytkowników
- Katalog utworów muzycznych zawierający podstawowe informacje (tytuł, wykonawca, album, rok wydania, gatunek, czas trwania, (ewentualnie tekst lub opis))
- Dodawanie, edycja i usuwanie utworów, albumów oraz wykonawców (np. przez administratora)
- Dodawanie piosenek do ulubionych/playlist przez użytkowników
- Wyszukiwanie i filtrowanie piosenek według tytułu, wykonawcy, albumu, gatunku oraz roku wydania
- Ocenianie utworów przez użytkowników (np. w skali gwiazdkowej)
- Tworzenie i zarządzanie własnymi playlistami oraz listami utworów zapisanych do przesłuchania później
- Wyświetlanie najpopularniejszych i najwyżej ocenianych piosenek oraz albumów.
- Wyświetlenie linków do piosenek

## Rozszerzone funkcjonalności
- Dodawanie recenzji i komentarzy tekstowych do utworów lub całych albumów.
- Tworzenie listy ulubionych utworów i obserwowanych wykonawców.
- Wyświetlanie statystyk dotyczących ocen i preferencji muzycznych użytkowników.
_- jak się uda: Integracja z zewnętrznym API dostarczającym metadane muzyczne lub okładki albumów (np. Spotify Web API, Last.fm API lub MusicBrainz)._
- Dashboard prezentujący najpopularniejsze gatunki muzyczne, topowych artystów oraz trendy w ocenach.
- _(ewentualnie) webowy player_
- automatyczne dodawanie do playlisty ulubionych po daniu oceny $\ge 4$
- wyświetlanie okładek albumów i wykonawców oraz uzupełnianie brakujących danych (MusicBrainz)
- Customizacja profilu użytkownika (statystyki, profilowe, itp.)


## Przykładowy element Data Science
- System rekomendacji piosenek na podstawie ocen użytkownika oraz podobieństwa gatunków i wykonawców (uwzględnia gatunek, tempo, język, oceny, długość, wykonawca).
- Grupowanie utworów (klasteryzacja) na podstawie ich cech muzycznych (np. tempo,  gatunek).
- Analiza preferencji muzycznych użytkowników i identyfikowanie trendów oraz najpopularniejszych gatunków w czasie.


# Podział obowiązków (wstępnie)
- Michał Gryc - HTML/CSS, pobieranie bazy danych z zewnętrznego API (pomoc z bazą danych)
- Bogdan Cimoch - tworzenie bazy danych
- Kacper Arendt - wstępnie struktura Django
- Szymon Jakubecki - wstępnie struktura FastAPI
