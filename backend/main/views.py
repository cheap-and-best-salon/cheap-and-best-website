from django.shortcuts import render

from .content import site_context


def _page(request, template):
    return render(request, template, site_context())


def home(request):
    return _page(request, "index.html")


def services(request):
    return _page(request, "services.html")


def bridal(request):
    return _page(request, "bridal.html")


def about(request):
    return _page(request, "about.html")


def contact(request):
    return _page(request, "contact.html")