from django.shortcuts import render

from .content import site_context
from .seo import seo_context


def _page(request, template, page):
    ctx = site_context()
    ctx.update(seo_context(page, ctx))
    return render(request, template, ctx)


def home(request):
    return _page(request, "index.html", "home")


def services(request):
    return _page(request, "services.html", "services")


def bridal(request):
    return _page(request, "bridal.html", "bridal")


def about(request):
    return _page(request, "about.html", "about")


def contact(request):
    return _page(request, "contact.html", "contact")
