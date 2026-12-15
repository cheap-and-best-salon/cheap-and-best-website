"""Loads services, categories and reviews from Supabase for every page.

* Read only: this file never writes to the database.
* Cached for 5 minutes, so most visits do not touch the database at all.
* If Supabase cannot be reached, the last good copy is used, and if the site has
  just started, the bundled fallback_content.json (the original content) is used.
"""
import html
import json
import logging
import re
from pathlib import Path

from django.core.cache import cache
from django.utils.safestring import mark_safe

from .icons import icon_svg
from .models import Review, Service, ServiceCategory

log = logging.getLogger(__name__)

CACHE_KEY = "cb_site_content_v1"
CACHE_SECONDS = 300          # 5 minutes
RETRY_SECONDS = 60           # after a database error, try again in 1 minute
FALLBACK_FILE = Path(__file__).with_name("fallback_content.json")
_last_good = None


# ----------------------------------------------------------------------
# 1. Read raw rows (plain dicts, easy to cache)
# ----------------------------------------------------------------------
CAT_FIELDS = ["id", "slug", "name_en", "name_ta", "heading_en", "heading_ta", "desc_en", "desc_ta",
              "image_url", "image_alt", "image_position", "sort_order"]
SVC_FIELDS = ["id", "slug", "name_en", "name_ta", "desc_en", "desc_ta", "icon",
              "image_url", "image_alt", "image_position", "in_ticker", "ticker_order", "sort_order"]
REV_FIELDS = ["id", "page", "customer_name", "text_en", "text_ta", "tag_en", "tag_ta", "rating", "sort_order"]


def _from_database():
    cats = list(ServiceCategory.objects.filter(is_active=True).order_by("sort_order", "id").values(*CAT_FIELDS))
    svcs = []
    for row in (Service.objects.filter(is_active=True, category__is_active=True)
                .order_by("category__sort_order", "sort_order", "id")
                .values(*SVC_FIELDS, "category__slug")):
        row["cat"] = row.pop("category__slug")
        svcs.append(row)
    revs = list(Review.objects.filter(is_active=True).order_by("sort_order", "id").values(*REV_FIELDS))
    return {"categories": cats, "services": svcs, "reviews": revs}


def _from_fallback_file():
    return json.loads(FALLBACK_FILE.read_text(encoding="utf-8"))


def get_raw_content():
    global _last_good
    raw = cache.get(CACHE_KEY)
    if raw is not None:
        return raw
    try:
        raw = _from_database()
        _last_good = raw
        cache.set(CACHE_KEY, raw, CACHE_SECONDS)
    except Exception:                      # database down, wrong password, network ...
        log.exception("Could not load website content from Supabase; using the saved copy.")
        raw = _last_good or _from_fallback_file()
        cache.set(CACHE_KEY, raw, RETRY_SECONDS)
    return raw


# ----------------------------------------------------------------------
# 2. Turn rows into what the templates need
# ----------------------------------------------------------------------
def _esc(text):
    return html.escape(text or "", quote=True)


def _heading_html(text):
    """Escape everything, then allow only <em>...</em> (the pink italic word)."""
    safe = _esc(text)
    return re.sub(r"&lt;(/?)em&gt;", r"<\1em>", safe)


def _js(value):
    """JSON that is safe to place inside a <script> block."""
    text = json.dumps(value, ensure_ascii=False)
    text = text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return mark_safe(text.replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))


def build_context(raw):
    en, ta = {}, {}
    by_cat = {}
    for s in raw["services"]:
        by_cat.setdefault(s["cat"], []).append(s)

    categories, services = [], []
    for c in raw["categories"]:
        items = by_cat.get(c["slug"], [])
        if not items:                       # a category with no visible services is not shown
            continue
        heading_en = c["heading_en"] or c["name_en"]
        heading_ta = c["heading_ta"] or c["name_ta"] or heading_en
        cat = {
            "slug": c["slug"], "name_en": c["name_en"], "desc_en": c["desc_en"],
            "heading_html": mark_safe(_heading_html(heading_en)),
            "image_url": c["image_url"], "image_alt": c["image_alt"], "image_position": c["image_position"] or "center",
            "count": len(items),
            "count_key": "n_service" if len(items) == 1 else "n_services",
            "count_word": "service" if len(items) == 1 else "services",
            "services": [],
        }
        en["cat_" + c["slug"]] = _esc(c["name_en"]);         ta["cat_" + c["slug"]] = _esc(c["name_ta"] or c["name_en"])
        en["cat_" + c["slug"] + "_d"] = _esc(c["desc_en"]);  ta["cat_" + c["slug"] + "_d"] = _esc(c["desc_ta"] or c["desc_en"])
        en["cath_" + c["slug"]] = _heading_html(heading_en); ta["cath_" + c["slug"]] = _heading_html(heading_ta)
        for j, s in enumerate(items):
            sv = {
                "slug": s["slug"], "cat_slug": c["slug"], "cat_heading_html": cat["heading_html"],
                "name_en": s["name_en"], "desc_en": s["desc_en"], "icon_svg": icon_svg(s["icon"]),
                "image_url": s["image_url"], "image_alt": s["image_alt"], "image_position": s["image_position"] or "center",
                "delay": ("%.2f" % ((j % 3) * .07)).rstrip("0").rstrip(".") or "0",
            }
            en["s_" + s["slug"]] = _esc(s["name_en"]); ta["s_" + s["slug"]] = _esc(s["name_ta"] or s["name_en"])
            en["d_" + s["slug"]] = _esc(s["desc_en"]); ta["d_" + s["slug"]] = _esc(s["desc_ta"] or s["desc_en"])
            cat["services"].append(sv)
            services.append(sv)
        categories.append(cat)

    reviews = {"home": [], "bridal": []}
    for r in raw["reviews"]:
        if r["page"] not in reviews:
            continue
        k, t = "rv_%s" % r["id"], "rvt_%s" % r["id"]
        en[k] = _esc(r["text_en"]); ta[k] = _esc(r["text_ta"] or r["text_en"])
        en[t] = _esc(r["tag_en"]);  ta[t] = _esc(r["tag_ta"] or r["tag_en"])
        name = (r["customer_name"] or "").strip()
        initials = "".join(w[:1] for w in name.split(" ")).replace(".", "", 1)
        reviews[r["page"]].append({"n": _esc(name), "i": _esc(initials), "svc": t, "k": k,
                                   "r": max(1, min(5, int(r.get("rating") or 5)))})

    shown = {s["slug"] for s in services}
    tick_rows = sorted((s for s in raw["services"] if s.get("in_ticker") and s["slug"] in shown),
                       key=lambda s: s.get("ticker_order") or 0)        # stable: keeps page order for ties
    ticker = ["s_" + s["slug"] for s in tick_rows]
    if not ticker:
        ticker = ["s_" + s["slug"] for s in services[:12]]

    return {
        "categories": categories,
        "services": services,
        "active_slugs": {s["slug"] for s in services},
        "svc_count": len(services),
        "cat_count": len(categories),
        "ticker": _js(ticker),
        "reviews_home": _js(reviews["home"]),
        "reviews_bridal": _js(reviews["bridal"]),
        "i18n_en": _js(en),
        "i18n_ta": _js(ta),
    }


def site_context():
    return build_context(get_raw_content())