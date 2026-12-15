from django.urls import path
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("services/", views.services, name="services"),
    path("bridal/", views.bridal, name="bridal"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),

    # For Google: the files live in backend/templates/
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain; charset=utf-8")),
    path("sitemap.xml", TemplateView.as_view(template_name="sitemap.xml", content_type="application/xml; charset=utf-8")),
]