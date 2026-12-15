"""Sends visitors (and Google) from the extra addresses to the one real address.

  cheap-and-best-website.onrender.com/...  ->  https://cheapandbestwomensalon.in/...
  www.cheapandbestwomensalon.in/...        ->  https://cheapandbestwomensalon.in/...

It only works once CANONICAL_HOST is set on Render (Environment), so nothing
changes before the domain is live, and your laptop (127.0.0.1) is never redirected.
"""
from django.conf import settings
from django.http import HttpResponsePermanentRedirect


class CanonicalHostMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        self.target = (getattr(settings, "CANONICAL_HOST", "") or "").strip().lower()

    def __call__(self, request):
        if self.target:
            host = request.get_host().split(":")[0].lower()
            if host != self.target and (host.endswith(".onrender.com") or host == "www." + self.target):
                return HttpResponsePermanentRedirect("https://%s%s" % (self.target, request.get_full_path()))
        return self.get_response(request)
