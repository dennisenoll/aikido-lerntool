"""Video-Einbettung (YouTube) + Suchlink-Generatoren.

Entwurfsentscheidungen:
- Privacy: Embeds über `youtube-nocookie.com` statt `youtube.com`.
- Kein Autoplay, kein zusätzliches Tracking, kein Preload.
- Video-Links sind OPTIONAL. Wenn nichts kuratiert ist, zeigt die App nur
  automatisch generierte Suchlinks (kein Video lädt).
- Halluzinierte Video-IDs sind explizit verboten — siehe docs/OPEN_QUESTIONS.md.
"""
from __future__ import annotations
import re
import urllib.parse
from typing import Any


_YT_ID_PATTERNS = [
    re.compile(r'[?&]v=([A-Za-z0-9_-]{11})'),
    re.compile(r'youtu\.be/([A-Za-z0-9_-]{11})'),
    re.compile(r'youtube\.com/embed/([A-Za-z0-9_-]{11})'),
    re.compile(r'youtube\.com/shorts/([A-Za-z0-9_-]{11})'),
]


def yt_embed_id(url: str | None) -> str | None:
    """Extrahiert die 11-stellige YouTube-Video-ID oder liefert None."""
    if not url:
        return None
    for p in _YT_ID_PATTERNS:
        m = p.search(url)
        if m:
            return m.group(1)
    return None


def yt_embed_url(url: str | None, *, start: int | None = None) -> str | None:
    """Liefert die privacy-freundliche nocookie-Embed-URL oder None."""
    vid = yt_embed_id(url)
    if not vid:
        return None
    qs = []
    if start:
        qs.append(f"start={int(start)}")
    # Minimale Parameter, nichts Aggressives
    qs.append("rel=0")
    qs.append("modestbranding=1")
    query = "&".join(qs)
    return f"https://www.youtube-nocookie.com/embed/{vid}?{query}"


def search_urls(term: str) -> list[dict[str, str]]:
    """Erzeugt eine Liste generischer Suchlinks für einen Begriff."""
    q = urllib.parse.quote_plus(f"aikido {term}")
    return [
        {"label": "YouTube-Suche",
         "url": f"https://www.youtube.com/results?search_query={q}",
         "hint": "allgemeine Video-Suche"},
        {"label": "Aikikai Hombu Dojo (YouTube)",
         "url": f"https://www.youtube.com/@aikikaifoundation/search?query={q}",
         "hint": "offizieller Aikikai-Kanal"},
        {"label": "Aikido Journal (Suche)",
         "url": f"https://aikidojournal.com/?s={urllib.parse.quote_plus(term)}",
         "hint": "Interviews, Artikel, Video-Archive"},
        {"label": "Aikido Journal DE (Suche)",
         "url": f"https://www.aikidojournal.de/?s={urllib.parse.quote_plus(term)}",
         "hint": "deutsch­sprachige Seite"},
    ]
