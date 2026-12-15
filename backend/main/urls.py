from pathlib import Path

from django.http import FileResponse
from django.urls import path
from django.views.decorators.cache import cache_control
from django.views.generic import TemplateView

from . import views

FAVICON = Path(__file__).resolve().parent / "static" / "main" / "icons" / "favicon.ico"


@cache_control(max_age=60 * 60 * 24 * 7, public=True)
def favicon(request):
    # Google and browsers always look for /favicon.ico at the top of the site
    return FileResponse(open(FAVICON, "rb"), content_type="image/x-icon")


urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("bridal/", views.bridal, name="bridal"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    # For Google: these files live in backend/templates/ and backend/main/static/main/icons/
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain; charset=utf-8")),
    path("sitemap.xml", TemplateView.as_view(template_name="sitemap.xml", content_type="application/xml; charset=utf-8")),
    path("site.webmanifest", TemplateView.as_view(template_name="site.webmanifest", content_type="application/manifest+json")),
    path("favicon.ico", favicon, name="favicon"),
]
