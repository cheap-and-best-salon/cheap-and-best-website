"""Loads services, categories, reviews and bridal packages from Supabase.

* Read only: this file never writes to the database.
* Instant: every page visit reads the latest content, so anything saved in the
  admin dashboard shows on the website straight away.
* If Supabase cannot be reached, the last good copy is used (and, right after the
  site starts, the bundled fallback_content.json). While Supabase is down the site
  waits 30 seconds between retries, so pages stay fast.
"""
import html
import json
import logging
import re
import time
from pathlib import Path

from django.utils.safestring import mark_safe

from .icons import icon_svg
from .models import BridalPackage, Review, Service, ServiceCategory

log = logging.getLogger(__name__)

RETRY_SECONDS = 30
FALLBACK_FILE = Path(__file__).with_name("fallback_content.json")
_last_good = None
_down_until = 0.0


def _alt(saved, name, kind):
    """Photo description for Google and screen readers. The dashboard saves just the
    name, so add what it is and where: "Hair Spa at Cheap & Best women's salon, Thoothukudi"."""
    saved = (saved or "").strip()
    if saved and saved.lower() != (name or "").strip().lower():
        return saved
    if kind == "category":
        return "%s services at Cheap & Best women's salon, Thoothukudi" % name
    return "%s at Cheap & Best women's salon, Thoothukudi" % name


# ----------------------------------------------------------------------
# 1. Read raw rows (plain dicts)
# ----------------------------------------------------------------------
CAT_FIELDS = ["id", "slug", "name_en", "name_ta", "heading_en", "heading_ta", "desc_en", "desc_ta",
              "image_url", "image_alt", "image_position", "sort_order"]
SVC_FIELDS = ["id", "slug", "name_en", "name_ta", "desc_en", "desc_ta", "icon",
              "image_url", "image_alt", "image_position", "in_ticker", "ticker_order", "sort_order"]
REV_FIELDS = ["id", "page", "customer_name", "text_en", "text_ta", "tag_en", "tag_ta", "rating", "sort_order"]
PKG_FIELDS = ["id", "slug", "tag_en", "tag_ta", "title_en", "title_ta", "desc_en", "desc_ta",
              "points_en", "points_ta", "wa_en", "wa_ta", "icon", "is_featured", "sort_order"]


def _from_database():
    cats = list(ServiceCategory.objects.filter(is_active=True).order_by("sort_order", "id").values(*CAT_FIELDS))
    svcs = []
    for row in (Service.objects.filter(is_active=True, category__is_active=True)
                .order_by("category__sort_order", "sort_order", "id")
                .values(*SVC_FIELDS, "category__slug")):
        row["cat"] = row.pop("category__slug")
        svcs.append(row)
    revs = list(Review.objects.filter(is_active=True).order_by("sort_order", "id").values(*REV_FIELDS))
    pkgs = list(BridalPackage.objects.filter(is_active=True).order_by("sort_order", "id").values(*PKG_FIELDS))
    return {"categories": cats, "services": svcs, "reviews": revs, "packages": pkgs}


def _from_fallback_file():
    return json.loads(FALLBACK_FILE.read_text(encoding="utf-8"))


def get_raw_content():
    global _last_good, _down_until
    if time.monotonic() >= _down_until:
        try:
            raw = _from_database()
            _last_good = raw
            return raw
        except Exception:                  # database down, wrong password, network ...
            log.exception("Could not load website content from Supabase; using the saved copy.")
            _down_until = time.monotonic() + RETRY_SECONDS
    return _last_good or _from_fallback_file()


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
            "image_url": c["image_url"], "image_alt": _alt(c["image_alt"], c["name_en"], "category"), "image_position": c["image_position"] or "center",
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
                "image_url": s["image_url"], "image_alt": _alt(s["image_alt"], s["name_en"], "service"), "image_position": s["image_position"] or "center",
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

    packages = []
    for n, p in enumerate(raw.get("packages", [])):
        k = p["slug"]
        title_en, title_ta = p["title_en"], p["title_ta"] or p["title_en"]
        en[k + "_tag"] = _esc(p["tag_en"]);   ta[k + "_tag"] = _esc(p["tag_ta"] or p["tag_en"])
        en[k + "_t"] = _esc(title_en);        ta[k + "_t"] = _esc(title_ta)
        en[k + "_d"] = _esc(p["desc_en"]);    ta[k + "_d"] = _esc(p["desc_ta"] or p["desc_en"])
        pts_en = [x.strip() for x in (p["points_en"] or "").splitlines() if x.strip()]
        pts_ta = [x.strip() for x in (p["points_ta"] or "").splitlines() if x.strip()]
        points = []
        for i, txt in enumerate(pts_en, 1):
            key = "%s_l%d" % (k, i)
            en[key] = _esc(txt); ta[key] = _esc(pts_ta[i - 1] if i <= len(pts_ta) else txt)
            points.append({"key": key, "text": txt})
        # WhatsApp messages are plain text (not HTML)
        en["wa_" + k] = p["wa_en"] or "Hello Cheap & Best! I'd like to enquire about %s." % title_en
        ta["wa_" + k] = p["wa_ta"] or "வணக்கம் சீப் & பெஸ்ட்! %s பற்றி விசாரிக்க விரும்புகிறேன்." % title_ta
        packages.append({
            "slug": k, "tag_en": p["tag_en"], "title_en": title_en, "desc_en": p["desc_en"], "points": points,
            "icon_svg": icon_svg(p["icon"] or "crown"), "featured": bool(p["is_featured"]),
            "delay": ("%.2f" % (n * .1)).rstrip("0").rstrip(".") or "0",
        })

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
        "packages": packages,
        "pk_count": len(packages),
        "pk_grid_class": "n%d" % min(len(packages), 3),
        "i18n_en": _js(en),
        "i18n_ta": _js(ta),
    }


def site_context():
    return build_context(get_raw_content())
