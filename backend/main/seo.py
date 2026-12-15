"""Search engine (SEO) details for the Cheap & Best website.

Everything Google reads but customers don't see:
  * page titles and descriptions
  * the link preview for WhatsApp / Instagram / Facebook
  * business details in Google's format (schema.org BeautySalon)

To change a page's Google title or description, edit PAGES below.
"""
import json
import os

from django.templatetags.static import static
from django.utils.safestring import mark_safe

# The salon's real web address. Every page tells Google this is the main copy,
# even when the site is opened from the onrender.com address.
SITE_URL = os.environ.get("SITE_URL", "https://cheapandbestwomensalon.in").rstrip("/")

BUSINESS_NAME = "Cheap & Best Affordable Women Salon"
SHORT_NAME = "Cheap & Best"
PHONE = "+918056264979"
INSTAGRAM = "https://www.instagram.com/cheap_and_best_tuty/"

# Paste the salon's Google Maps listing link here when you have it
# (Google Maps > the salon > Share > Copy link). Leave "" until then.
GOOGLE_MAPS_URL = ""
MAPS_SEARCH_URL = ("https://www.google.com/maps/search/?api=1&query="
                   "Cheap%20%26%20Best%20Women%20Salon%2C%20V.V.D%20Main%20Rd%2C%20Toovipuram%2C%20Thoothukudi%20628008")

ADDRESS = {
    "@type": "PostalAddress",
    "streetAddress": "Anna Nagar 12, 18/4, V.V.D Main Road, Toovipuram, Near 4th Gate",
    "addressLocality": "Thoothukudi",
    "addressRegion": "Tamil Nadu",
    "postalCode": "628008",
    "addressCountry": "IN",
}

# Google shows about 60 characters of a title and 155 of a description.
PAGES = {
    "home": {
        "path": "/",
        "title": "Cheap & Best | Women's Salon & Beauty Parlour in Thoothukudi",
        "description": ("Affordable ladies beauty salon in Thoothukudi (Tuticorin). Haircuts, hair colour, "
                        "keratin, facials, waxing and bridal make-up. Open daily 10 AM to 9 PM. Book on WhatsApp."),
        "crumb": None,
    },
    "services": {
        "path": "/services/",
        "title": "Salon Services in Thoothukudi | Hair, Skin & Bridal | Cheap & Best",
        "description": ("All {count} beauty services at Cheap & Best women's salon, Thoothukudi: haircuts, "
                        "hair colour, keratin, smoothening, hair spa, facials, waxing, manicure and pedicure."),
        "crumb": "Services",
    },
    "bridal": {
        "path": "/bridal/",
        "title": "Bridal Make-up in Thoothukudi | Cheap & Best Women's Salon",
        "description": ("Bridal make-up, pre-wedding bridal care and family make-up at Cheap & Best, Thoothukudi. "
                        "Brides from Tuticorin and Tirunelveli welcome. Enquire on WhatsApp."),
        "crumb": "Bridal",
    },
    "about": {
        "path": "/about/",
        "title": "About Us | Cheap & Best, Women-Only Salon in Thoothukudi",
        "description": ("Cheap & Best is a women-only beauty salon in Toovipuram, Thoothukudi: premium hair, "
                        "skin and bridal care at prices every woman can afford. Clean, safe and friendly."),
        "crumb": "About Us",
    },
    "contact": {
        "path": "/contact/",
        "title": "Contact & Directions | Cheap & Best Ladies Salon, Thoothukudi",
        "description": ("Visit Cheap & Best near 4th Gate, V.V.D Main Road, Toovipuram, Thoothukudi 628008. "
                        "Call or WhatsApp +91 80562 64979. Open every day 10 AM to 9 PM."),
        "crumb": "Contact",
    },
}

OG_IMAGE_W, OG_IMAGE_H = 1200, 630


def _salon_schema(ctx):
    """schema.org BeautySalon: the business card Google reads."""
    catalog = []
    for cat in ctx.get("categories", []):
        catalog.append({
            "@type": "OfferCatalog",
            "name": cat["name_en"],
            "itemListElement": [
                {"@type": "Offer", "itemOffered": {"@type": "Service", "name": s["name_en"]}}
                for s in cat["services"]
            ],
        })
    for p in ctx.get("packages", []):
        catalog.append({
            "@type": "Offer",
            "itemOffered": {"@type": "Service", "name": p["title_en"], "description": p["desc_en"]},
        })

    same_as = [INSTAGRAM] + ([GOOGLE_MAPS_URL] if GOOGLE_MAPS_URL else [])
    data = {
        "@type": "BeautySalon",
        "@id": SITE_URL + "/#salon",
        "name": BUSINESS_NAME,
        "alternateName": [SHORT_NAME, "Cheap and Best Women's Salon", "Cheap & Best Ladies Beauty Parlour"],
        "description": ("Affordable women-only beauty salon and ladies beauty parlour in Thoothukudi (Tuticorin), "
                        "Tamil Nadu: hair, skin and bridal make-up."),
        "url": SITE_URL + "/",
        "logo": SITE_URL + static("main/icons/icon-512.png"),
        "image": SITE_URL + static("main/og-cover.jpg"),
        "telephone": PHONE,
        "priceRange": "₹",
        "currenciesAccepted": "INR",
        "address": ADDRESS,
        "hasMap": GOOGLE_MAPS_URL or MAPS_SEARCH_URL,
        "areaServed": [
            {"@type": "City", "name": "Thoothukudi"},
            {"@type": "City", "name": "Tuticorin"},
            {"@type": "City", "name": "Tirunelveli"},
        ],
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "opens": "10:00",
            "closes": "21:00",
        }],
        "sameAs": same_as,
        "knowsLanguage": ["en", "ta"],
    }
    if catalog:
        data["hasOfferCatalog"] = {"@type": "OfferCatalog", "name": "Beauty services", "itemListElement": catalog}
    return data


def _breadcrumb(page):
    crumb = PAGES[page]["crumb"]
    if not crumb:
        return None
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE_URL + "/"},
            {"@type": "ListItem", "position": 2, "name": crumb, "item": SITE_URL + PAGES[page]["path"]},
        ],
    }


def seo_context(page, ctx):
    """Values used by templates/seo_head.html for one page."""
    info = PAGES[page]
    description = info["description"].format(count=ctx.get("svc_count", ""))
    url = SITE_URL + info["path"]
    graph = [
        {"@type": "WebSite", "@id": SITE_URL + "/#website", "url": SITE_URL + "/",
         "name": SHORT_NAME, "inLanguage": ["en-IN", "ta-IN"]},
        _salon_schema(ctx),
    ]
    crumbs = _breadcrumb(page)
    if crumbs:
        graph.append(crumbs)
    schema = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    schema = schema.replace("<", "\\u003c")          # safe inside <script>
    return {
        "seo_title": info["title"],
        "seo_description": description,
        "seo_url": url,
        "seo_image": SITE_URL + static("main/og-cover.jpg"),
        "seo_image_w": OG_IMAGE_W,
        "seo_image_h": OG_IMAGE_H,
        "seo_schema": mark_safe(schema),
    }
