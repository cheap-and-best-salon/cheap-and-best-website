"""Main website URLs. The admin dashboard is a separate project
(admin.cheapandbestwomensalon.in), so Django's built-in admin is not used here."""
from django.urls import include, path

urlpatterns = [
    path("", include("main.urls")),
]