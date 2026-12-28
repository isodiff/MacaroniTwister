from django.urls import path
from . import views

app_name = "catalog"

urlpatterns = [
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path("auth/login/", views.LoginView.as_view(), name="login"),
    path("auth/logout/", views.LogoutView.as_view(), name="logout"),
    path("profile/", views.ProfileView.as_view(), name="profile"), #tu ktoś musi zrobić statystyki profilu
    path("genres/", views.GenreListView.as_view(), name="genres"),
    path("artists/", views.ArtistListView.as_view(), name="artists"),
    path("artists/<int:pk>/", views.ArtistDetailView.as_view(), name="artist-details"),
    # tu ktoś ma zrobić /api/artists/{id}/follow/
    path("albums/", views.AlbumListView.as_view(), name="albums"),
    path("albums/<int:pk>/", views.AlbumDetailView.as_view(), name="albums-details"),
]