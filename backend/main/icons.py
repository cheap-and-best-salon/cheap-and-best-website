"""Line icons used for services (same drawings as the original site)."""
from django.utils.html import format_html
from django.utils.safestring import mark_safe

IC = {
 'scissors':'<circle cx="6" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M8.1 8.1L20 20M8.1 15.9L20 4"/>',
 'layers':'<path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/>',
 'comb':'<rect x="3" y="4" width="18" height="4.5" rx="1.6"/><path d="M5.5 8.5V19M9 8.5V19M12.5 8.5V19M16 8.5V19M19.5 8.5V15"/>',
 'wind':'<path d="M3 8h11a3 3 0 1 0-3-3"/><path d="M3 12h15a3 3 0 1 1-3 3"/><path d="M3 16h7"/>',
 'drop':'<path d="M12 3s6 6.5 6 11a6 6 0 0 1-12 0c0-4.5 6-11 6-11z"/><path d="M9.5 14.5a2.5 2.5 0 0 0 2.5 2.5"/>',
 'bottle':'<path d="M10 2h4M11 2v3M13 2v3"/><path d="M8 8a3 3 0 0 1 3-3h2a3 3 0 0 1 3 3v12a2 2 0 0 1-2 2h-4a2 2 0 0 1-2-2z"/><path d="M8 12h8"/>',
 'brush':'<path d="M14.5 3.5l6 6-8 8-6-6z"/><path d="M6.5 11.5L4 14a2.5 2.5 0 0 0 0 3.5l2.5 2.5a2.5 2.5 0 0 0 3.5 0l2.5-2.5"/>',
 'strands':'<path d="M7 3c-2 6 2 12 0 18M12 3c-2 6 2 12 0 18M17 3c-2 6 2 12 0 18"/>',
 'sparkle':'<path d="M12 3l1.8 5.2L19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8z"/><path d="M19 16l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/>',
 'waves':'<path d="M3 8c3-3 6 3 9 0s6 3 9 0"/><path d="M3 16c3-3 6 3 9 0s6 3 9 0"/>',
 'lines':'<path d="M6 3v18M10 3v18M14 3v18M18 3v18"/>',
 'leaf':'<path d="M5 19c0-8 6-14 15-14 0 9-6 15-14 15"/><path d="M5 19l8-8"/>',
 'scalp':'<path d="M5 12a7 7 0 0 1 14 0v2H5z"/><path d="M9 18h6M12 14v7"/><path d="M9 9h.01M12 7.5h.01M15 9h.01"/>',
 'face':'<circle cx="12" cy="12" r="9"/><path d="M8.5 14.5a4.5 4.5 0 0 0 7 0M9 9.5h.01M15 9.5h.01"/>',
 'heart':'<path d="M12 21s-7-4.5-9.3-9A5.3 5.3 0 0 1 12 6.6 5.3 5.3 0 0 1 21.3 12C19 16.5 12 21 12 21z"/>',
 'shield':'<path d="M12 3l8 3v6c0 4.5-3.4 8.2-8 9-4.6-.8-8-4.5-8-9V6z"/><path d="M12 9v6M9 12h6"/>',
 'sun':'<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>',
 'eye':'<path d="M2 13s4-6 10-6 10 6 10 6-4 6-10 6-10-6-10-6z"/><circle cx="12" cy="13" r="2.6"/><path d="M5 6c4-2.5 10-2.5 14 0"/>',
 'strip':'<rect x="3" y="8" width="18" height="8" rx="2"/><path d="M8 8v8"/><path d="M12 11h5M12 13.5h3"/>',
 'lotus':'<path d="M12 20c-4 0-8-3-9-7 3 0 6 1 9 4 3-3 6-4 9-4-1 4-5 7-9 7z"/><path d="M12 17c-2-3-2-7 0-11 2 4 2 8 0 11z"/>',
 'hand':'<path d="M7 11V5a1.5 1.5 0 0 1 3 0v5M10 10V3.5a1.5 1.5 0 0 1 3 0V10M13 10V5a1.5 1.5 0 0 1 3 0v6"/><path d="M16 9a1.5 1.5 0 0 1 3 0v4a8 8 0 0 1-8 8h-1a7 7 0 0 1-6-3.5L2.5 14a1.6 1.6 0 0 1 2.7-1.7L7 14"/>',
 'foot':'<path d="M8.5 22c-2 0-3.5-2-3.5-5 0-4 1.5-6 1.5-9S7.5 3 9.5 3s3 2 3 4-1 4-1 7 2 4 2 6-1.8 2-5 2z"/><circle cx="16" cy="5" r="1.3"/><circle cx="18.5" cy="8" r="1.1"/><circle cx="19.5" cy="11.5" r="1"/>',
 'lipstick':'<path d="M8 22h8v-8H8z"/><path d="M9.5 14V8.5L14.5 5v9"/>',
 'kid':'<circle cx="12" cy="13.5" r="7"/><path d="M9.4 16c1.5 1.3 3.7 1.3 5.2 0"/><path d="M9.5 12.2h.01M14.5 12.2h.01"/><path d="M11.5 6.6c-.6-2.2 1.3-3.8 3.3-2.9"/>',
 'ext':'<path d="M5 4h14"/><path d="M8 4v6c0 4.5-2 6.5-2 10"/><path d="M12 4v7c0 4.5-1 6.5-1 9"/><path d="M16 4v6c0 4.5 2 6.5 2 10"/>',
}

# extra icons used by bridal packages
IC.setdefault("crown", '<path d="M3 8l4.5 4L12 5l4.5 7L21 8l-2 11H5z"/><path d="M5 19h14"/>')
IC.setdefault("people", '<circle cx="9" cy="8" r="3.2"/><path d="M3 20c0-3.3 2.7-5.6 6-5.6s6 2.3 6 5.6"/><circle cx="17" cy="9" r="2.6"/><path d="M15.5 14.6c3 .1 5.5 2.1 5.5 5.4"/>')
IC.setdefault("ring", '<circle cx="12" cy="15" r="6"/><path d="M9 4h6l-1.5 4h-3z"/>')


def icon_svg(name):
    """Return the inline SVG for an icon name; unknown names fall back to 'sparkle'."""
    body = IC.get(name) or IC.get("sparkle", "")
    return mark_safe(
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
        'stroke-linecap="round" stroke-linejoin="round">%s</svg>' % body
    )
