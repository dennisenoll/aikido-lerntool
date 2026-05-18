"""Inline-SVG-Diagramme für Begriffseinträge.

Prinzip: Top-Down-Sicht auf die Matte, zwei Figuren (nage blau, uke grau) mit
Oberkörper-Kreis und zwei Füßen. Angriffe/Richtungen werden durch Pfeile ergänzt,
Drehungen durch Kreisbögen. Alles reines SVG, lokal gerendert, keine Assets.

Zuordnung: DIAGRAMS mapping: term_id -> svg-string.
"""
from __future__ import annotations

VB = "0 0 240 160"

NAGE_COLOR = "#26568f"
NAGE_SOFT = "#c7d5e8"
UKE_COLOR = "#6b4a20"
UKE_SOFT = "#e0d5c2"
ACCENT = "#912020"
ARROW = "#444"
INACTIVE = "#b8b3aa"
BG = "#faf8f5"


def _svg(body: str, viewbox: str = VB, title: str = "") -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
            f'class="diagram" role="img" aria-label="{title}">'
            f'<title>{title}</title>{body}</svg>')


def _label(x: float, y: float, text: str, size: int = 11,
           anchor: str = "middle", color: str = "#333", weight: str = "500") -> str:
    return (f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}" '
            f'fill="{color}" font-weight="{weight}" '
            f'font-family="system-ui, sans-serif">{text}</text>')


def _arrow_marker(id_: str, color: str = ARROW) -> str:
    return (f'<defs><marker id="{id_}" viewBox="0 0 10 10" refX="8" refY="5" '
            f'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{color}"/></marker></defs>')


def _figure_top(cx: float, cy: float, facing: str = "down",
                front_foot: str | None = None,
                body_color: str = NAGE_COLOR, body_fill: str = NAGE_SOFT,
                marked_side: str | None = None, label: str = "") -> str:
    """Figur von oben: Oberkörper-Ellipse + zwei Füße.

    facing: 'up' | 'down' | 'left' | 'right' — wohin die Figur schaut.
    front_foot: 'right' | 'left' | None — welcher Fuß vorn ist (in Hanmi).
    marked_side: 'right' | 'left' | None — rot markieren (z. B. migi/hidari).
    """
    # Oberkörper: Ellipse mit leichter Blickrichtung-Mark (kleiner Kreis als "Nase")
    body = (f'<ellipse cx="{cx}" cy="{cy}" rx="15" ry="13" '
            f'fill="{body_fill}" stroke="{body_color}" stroke-width="1.5"/>')
    # Blickrichtung-Indikator
    nose_offsets = {"up": (0, -13), "down": (0, 13), "left": (-15, 0), "right": (15, 0)}
    nx, ny = nose_offsets.get(facing, (0, -13))
    nose = f'<circle cx="{cx+nx}" cy="{cy+ny}" r="2.5" fill="{body_color}"/>'

    # Füße
    # Für facing=down (Figur schaut nach unten zum Gegner) sind Füße seitlich
    # und vorderer Fuß weiter unten.
    foot_layout = {
        "down": {"l": (-9, 6), "r": (9, 6), "lf": (-9, 14), "rf": (9, 14)},
        "up":   {"l": (9, -6), "r": (-9, -6), "lf": (9, -14), "rf": (-9, -14)},
        "right": {"l": (-6, -9), "r": (-6, 9), "lf": (6, -9), "rf": (6, 9)},
        "left":  {"l": (6, 9), "r": (6, -9), "lf": (-6, 9), "rf": (-6, -9)},
    }[facing if facing in ("up", "down", "left", "right") else "down"]

    if front_foot == "right":
        lx, ly = foot_layout["l"]
        rx, ry = foot_layout["rf"]
    elif front_foot == "left":
        lx, ly = foot_layout["lf"]
        rx, ry = foot_layout["r"]
    else:
        lx, ly = foot_layout["l"]
        rx, ry = foot_layout["r"]

    def foot(x, y, color):
        return f'<circle cx="{cx+x}" cy="{cy+y}" r="4.5" fill="{color}"/>'

    left_color = ACCENT if marked_side == "left" else "#333"
    right_color = ACCENT if marked_side == "right" else "#333"
    feet = foot(lx, ly, left_color) + foot(rx, ry, right_color)

    lbl = _label(cx, cy + 32, label, size=10, color=body_color) if label else ""
    return body + nose + feet + lbl


def _arrow(x1: float, y1: float, x2: float, y2: float,
           color: str = ARROW, dashed: bool = False, width: float = 1.6,
           marker_id: str = "a") -> str:
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
            f'stroke="{color}" stroke-width="{width}"{dash} '
            f'marker-end="url(#{marker_id})"/>')


def _arc(cx: float, cy: float, r: float, start_deg: float, end_deg: float,
         color: str = ARROW, dashed: bool = False, width: float = 1.6,
         marker_id: str = "a") -> str:
    import math
    sx = cx + r * math.cos(math.radians(start_deg))
    sy = cy + r * math.sin(math.radians(start_deg))
    ex = cx + r * math.cos(math.radians(end_deg))
    ey = cy + r * math.sin(math.radians(end_deg))
    large = 1 if abs(end_deg - start_deg) > 180 else 0
    sweep = 1 if end_deg > start_deg else 0
    dash = ' stroke-dasharray="4 3"' if dashed else ""
    return (f'<path d="M {sx} {sy} A {r} {r} 0 {large} {sweep} {ex} {ey}" '
            f'fill="none" stroke="{color}" stroke-width="{width}"{dash} '
            f'marker-end="url(#{marker_id})"/>')


def _caption(text: str, y: float = 150) -> str:
    return _label(120, y, text, size=11, color="#555", weight="400")


# ───────────────── Diagramme ─────────────────

def d_migi() -> str:
    body = (_arrow_marker("a") +
            _figure_top(120, 70, facing="down", marked_side="right", label="migi") +
            _label(120, 28, "migi = rechts", size=13, color=ACCENT, weight="600") +
            _caption("Die rechte Körperseite ist markiert."))
    return _svg(body, title="migi — rechts")


def d_hidari() -> str:
    body = (_arrow_marker("a") +
            _figure_top(120, 70, facing="down", marked_side="left", label="hidari") +
            _label(120, 28, "hidari = links", size=13, color=ACCENT, weight="600") +
            _caption("Die linke Körperseite ist markiert."))
    return _svg(body, title="hidari — links")


def d_hanmi() -> str:
    body = (_arrow_marker("a") +
            _figure_top(120, 70, facing="down", front_foot="right",
                        marked_side="right", label="migi-hanmi") +
            _label(120, 28, "hanmi = seitliche Arbeitsstellung", size=12, color="#333", weight="600") +
            _caption("Ein Fuß vorn, ein Fuß hinten."))
    return _svg(body, title="hanmi — Arbeitsstellung")


def d_ai_hanmi() -> str:
    # Beide schauen sich an; beide rechten Fuß vorn
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", front_foot="right",
                        marked_side="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", front_foot="right",
                        marked_side="right", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            _label(120, 28, "ai-hanmi — beide dieselbe Seite vorn", size=12,
                   color="#333", weight="600") +
            _caption("Rot markiert: jeweils der vordere (= gleiche) Fuß."))
    return _svg(body, title="ai-hanmi — gleiche Seite vorn")


def d_gyaku_hanmi() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", front_foot="right",
                        marked_side="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", front_foot="left",
                        marked_side="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            _label(120, 28, "gyaku-hanmi — entgegengesetzte Seite vorn", size=12,
                   color="#333", weight="600") +
            _caption("Rot markiert: nages rechter und ukes linker Fuß."))
    return _svg(body, title="gyaku-hanmi — entgegengesetzte Seite vorn")


def d_mae() -> str:
    body = (_arrow_marker("a") +
            _figure_top(80, 80, facing="right", front_foot="right",
                        body_color=NAGE_COLOR, body_fill=NAGE_SOFT) +
            _arrow(100, 80, 200, 80, color=ACCENT, width=2) +
            _label(120, 28, "mae = vorn / nach vorn", size=13, color=ACCENT, weight="600") +
            _caption("Bewegung oder Ausrichtung nach vorn."))
    return _svg(body, title="mae — vorn")


def d_ushiro() -> str:
    body = (_arrow_marker("a") +
            _figure_top(160, 80, facing="right", front_foot="right",
                        body_color=NAGE_COLOR, body_fill=NAGE_SOFT) +
            _arrow(140, 80, 40, 80, color=ACCENT, width=2) +
            _label(120, 28, "ushiro = hinten / von hinten", size=13, color=ACCENT, weight="600") +
            _caption("Angriff oder Bewegung rückwärts."))
    return _svg(body, title="ushiro — hinten")


def d_omote() -> str:
    body = (_arrow_marker("a") +
            # uke in der Mitte, schaut nach oben
            _figure_top(120, 95, facing="up", front_foot="right",
                        body_color=UKE_COLOR, body_fill=UKE_SOFT, label="uke") +
            # nage tritt VOR uke — gebogener Pfeil von links
            _arc(120, 95, 55, 190, 340, color=NAGE_COLOR, width=2) +
            _label(60, 55, "nage", size=10, color=NAGE_COLOR) +
            _label(120, 28, "omote — auf ukes Vorderseite", size=12,
                   color="#333", weight="600") +
            _caption("nage bewegt sich vor uke hinein."))
    return _svg(body, title="omote — vorn")


def d_ura() -> str:
    body = (_arrow_marker("a") +
            _figure_top(120, 65, facing="down", front_foot="right",
                        body_color=UKE_COLOR, body_fill=UKE_SOFT, label="uke") +
            _arc(120, 65, 55, 190, 340, color=NAGE_COLOR, width=2) +
            _label(60, 100, "nage", size=10, color=NAGE_COLOR) +
            _label(120, 28, "ura — auf ukes Rückseite", size=12,
                   color="#333", weight="600") +
            _caption("nage dreht auf die Rückseite von uke."))
    return _svg(body, title="ura — hinten")


def d_irimi() -> str:
    body = (_arrow_marker("a") +
            # uke oben greift an, nage unten tritt ein
            _figure_top(70, 50, facing="right", front_foot="right",
                        body_color=UKE_COLOR, body_fill=UKE_SOFT, label="uke") +
            _figure_top(180, 110, facing="left", front_foot="left",
                        body_color=NAGE_COLOR, body_fill=NAGE_SOFT, label="nage") +
            # Eintrittspfeil nage → neben uke (gerade, kurz, entschlossen)
            _arrow(165, 100, 95, 55, color=NAGE_COLOR, width=2.2) +
            _label(120, 28, "irimi — entschlossen eintreten", size=12,
                   color="#333", weight="600") +
            _caption("Nage geht in die offene Seite des Angreifers hinein."))
    return _svg(body, title="irimi — eintreten")


def d_tenkan() -> str:
    # Figur am linken Drittel, hinterer Fuß als Drehpunkt, Kreisbogen nach hinten
    body = (_arrow_marker("a") +
            _figure_top(90, 80, facing="right", front_foot="right",
                        body_color=NAGE_COLOR, body_fill=NAGE_SOFT) +
            # Drehpunkt markieren (hinterer Fuß)
            f'<circle cx="81" cy="86" r="3" fill="{ACCENT}"/>' +
            # Kreisbogen als Drehspur, ausgehend vom vorderen Fuß
            _arc(81, 86, 30, -5, 180, color=ACCENT, dashed=True, width=2) +
            # zweite (End-) Position angedeutet
            _figure_top(81, 125, facing="right", front_foot="left",
                        body_color=INACTIVE, body_fill="#eee") +
            _label(120, 28, "tenkan — Drehung um die eigene Achse", size=12,
                   color="#333", weight="600") +
            _caption("Hinterer Fuß = Drehpunkt (rot). Linie wird verlassen."))
    return _svg(body, title="tenkan — drehen")


def d_tai_sabaki() -> str:
    # Kombination: Ausgangsstellung + Endstellung + Pfeil
    body = (_arrow_marker("a") +
            _figure_top(70, 85, facing="right", front_foot="right",
                        body_color=INACTIVE, body_fill="#eee", label="vorher") +
            _figure_top(175, 85, facing="right", front_foot="left",
                        body_color=NAGE_COLOR, body_fill=NAGE_SOFT, label="nachher") +
            _arrow(92, 85, 152, 85, color=ACCENT, dashed=True, width=1.8) +
            _label(120, 28, "tai-sabaki — Körperbewegung gesamt", size=12,
                   color="#333", weight="600") +
            _caption("Oberbegriff für Positions- und Richtungswechsel."))
    return _svg(body, title="tai-sabaki")


def d_shomen_uchi() -> str:
    # Seitenansicht: uke, Arm geht senkrecht von oben runter
    body = (_arrow_marker("a") +
            # Kopf
            f'<circle cx="80" cy="45" r="12" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            # Körper (Oval längs)
            f'<ellipse cx="80" cy="90" rx="14" ry="28" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            # Arm hochgehoben (Schulter zu Hand)
            f'<line x1="80" y1="70" x2="80" y2="25" stroke="{UKE_COLOR}" stroke-width="3"/>' +
            # Handfläche
            f'<circle cx="80" cy="22" r="5" fill="{UKE_COLOR}"/>' +
            # Schlag-Pfeil senkrecht nach unten
            _arrow(150, 30, 150, 110, color=ACCENT, width=3) +
            _label(180, 70, "Schlag", size=11, color=ACCENT, anchor="middle") +
            _label(120, 28, "shomen-uchi — gerader Schlag von oben", size=12,
                   color="#333", weight="600") +
            _caption("Senkrecht zur Stirn/Mittellinie."))
    return _svg(body, title="shomen-uchi")


def d_yokomen_uchi() -> str:
    body = (_arrow_marker("a") +
            f'<circle cx="80" cy="45" r="12" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            f'<ellipse cx="80" cy="90" rx="14" ry="28" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            # Arm schräg angehoben
            f'<line x1="80" y1="70" x2="115" y2="28" stroke="{UKE_COLOR}" stroke-width="3"/>' +
            f'<circle cx="118" cy="25" r="5" fill="{UKE_COLOR}"/>' +
            # Diagonaler Schlagpfeil
            _arrow(155, 32, 100, 85, color=ACCENT, width=3) +
            _label(180, 50, "diagonal", size=11, color=ACCENT) +
            _label(120, 28, "yokomen-uchi — diagonaler Seitenschlag", size=12,
                   color="#333", weight="600") +
            _caption("Zu Schläfe / Hals."))
    return _svg(body, title="yokomen-uchi")


def d_tsuki() -> str:
    body = (_arrow_marker("a") +
            f'<circle cx="70" cy="45" r="12" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            f'<ellipse cx="70" cy="90" rx="14" ry="28" fill="{UKE_SOFT}" stroke="{UKE_COLOR}" stroke-width="1.5"/>' +
            # Arm gerade nach vorn
            f'<line x1="83" y1="85" x2="150" y2="85" stroke="{UKE_COLOR}" stroke-width="3"/>' +
            # Faust
            f'<circle cx="155" cy="85" r="5" fill="{UKE_COLOR}"/>' +
            # Stoßpfeil weiter nach vorn
            _arrow(162, 85, 215, 85, color=ACCENT, width=3) +
            _label(120, 28, "tsuki — gerader Stoß", size=12, color="#333", weight="600") +
            _caption("Gerade Linie zur Körpermitte (chudan)."))
    return _svg(body, title="tsuki")


def d_katate_dori() -> str:
    # Zwei Figuren gegenüber, eine Hand auf einer Hand
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            # nages rechte Hand
            f'<circle cx="95" cy="75" r="5" fill="{NAGE_COLOR}"/>' +
            # ukes rechte Hand greift
            f'<circle cx="145" cy="75" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="100" y1="75" x2="145" y2="75" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "katate-dori — ein Handgelenk gegriffen", size=12,
                   color="#333", weight="600") +
            _caption("1 Hand ukes greift 1 Hand nages."))
    return _svg(body, title="katate-dori")


def d_morote_dori() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            # nages rechte Hand
            f'<circle cx="95" cy="75" r="5" fill="{NAGE_COLOR}"/>' +
            # Zwei Hände ukes auf eine
            f'<circle cx="145" cy="71" r="5" fill="{UKE_COLOR}"/>' +
            f'<circle cx="145" cy="79" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="100" y1="73" x2="145" y2="71" stroke="{ACCENT}" stroke-width="2"/>' +
            f'<line x1="100" y1="77" x2="145" y2="79" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "morote-dori — zwei Hände auf ein Handgelenk", size=12,
                   color="#333", weight="600") +
            _caption("Beide Hände ukes greifen eine Hand nages."))
    return _svg(body, title="morote-dori")


def d_ryote_dori() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            # Zwei Hände nages
            f'<circle cx="95" cy="68" r="5" fill="{NAGE_COLOR}"/>' +
            f'<circle cx="95" cy="92" r="5" fill="{NAGE_COLOR}"/>' +
            # Zwei Hände ukes
            f'<circle cx="145" cy="68" r="5" fill="{UKE_COLOR}"/>' +
            f'<circle cx="145" cy="92" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="100" y1="68" x2="145" y2="68" stroke="{ACCENT}" stroke-width="2"/>' +
            f'<line x1="100" y1="92" x2="145" y2="92" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "ryote-dori — beide Handgelenke gegriffen", size=12,
                   color="#333", weight="600") +
            _caption("2 Hände ukes greifen 2 Hände nages."))
    return _svg(body, title="ryote-dori")


def d_kata_dori() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            # Schultergriff: Hand ukes auf Schulter nages
            f'<circle cx="85" cy="72" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="90" y1="72" x2="145" y2="78" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "kata-dori — Schultergriff", size=12, color="#333", weight="600") +
            _caption("Einhand-Griff auf nages Schulter."))
    return _svg(body, title="kata-dori")


def d_mune_dori() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke") +
            # Griff in Brusthöhe vor nage
            f'<circle cx="85" cy="80" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="90" y1="80" x2="145" y2="80" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "mune-dori — Brust/Revers-Griff", size=12, color="#333", weight="600") +
            _caption("Einhand-Griff an Brust/Revers."))
    return _svg(body, title="mune-dori")


def d_ushiro_ryote_dori() -> str:
    # uke hinter nage, beide Hände gegriffen
    body = (_arrow_marker("a") +
            _figure_top(120, 60, facing="down", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke (hinten)") +
            _figure_top(120, 110, facing="down", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage") +
            # Kontaktlinien
            f'<circle cx="104" cy="103" r="5" fill="{NAGE_COLOR}"/>' +
            f'<circle cx="136" cy="103" r="5" fill="{NAGE_COLOR}"/>' +
            f'<circle cx="104" cy="80" r="5" fill="{UKE_COLOR}"/>' +
            f'<circle cx="136" cy="80" r="5" fill="{UKE_COLOR}"/>' +
            f'<line x1="104" y1="85" x2="104" y2="98" stroke="{ACCENT}" stroke-width="2"/>' +
            f'<line x1="136" y1="85" x2="136" y2="98" stroke="{ACCENT}" stroke-width="2"/>' +
            _label(120, 28, "ushiro-ryote-dori — beide Handgelenke von hinten", size=11,
                   color="#333", weight="600") +
            _caption("uke greift nage von hinten an beiden Handgelenken."))
    return _svg(body, title="ushiro-ryote-dori")


def d_uke_vs_nage() -> str:
    body = (_arrow_marker("a") +
            _figure_top(70, 80, facing="right", body_color=NAGE_COLOR, body_fill=NAGE_SOFT,
                        label="nage (Verteidiger)") +
            _figure_top(170, 80, facing="left", body_color=UKE_COLOR, body_fill=UKE_SOFT,
                        label="uke (Angreifer)") +
            _arrow(152, 80, 100, 80, color=ACCENT, width=2) +
            _label(120, 28, "uke greift an — nage antwortet", size=12, color="#333", weight="600"))
    return _svg(body, title="uke und nage")


DIAGRAMS = {
    # Rollen
    "uke": d_uke_vs_nage,
    "nage": d_uke_vs_nage,
    "tori": d_uke_vs_nage,
    # Richtungen
    "migi": d_migi,
    "hidari": d_hidari,
    "mae": d_mae,
    "ushiro": d_ushiro,
    # Stand / Beziehung
    "hanmi": d_hanmi,
    "ai-hanmi": d_ai_hanmi,
    "gyaku-hanmi": d_gyaku_hanmi,
    "ai-hanmi-katate-dori": d_ai_hanmi,
    "gyaku-hanmi-katate-dori": d_gyaku_hanmi,
    # Orientierung
    "omote": d_omote,
    "ura": d_ura,
    # Bewegung
    "irimi": d_irimi,
    "tenkan": d_tenkan,
    "tai-sabaki": d_tai_sabaki,
    "irimi-tenkan": d_tenkan,
    "tai-no-henko": d_tenkan,
    # Angriffe
    "shomen-uchi": d_shomen_uchi,
    "yokomen-uchi": d_yokomen_uchi,
    "tsuki": d_tsuki,
    # Griffe
    "katate-dori": d_katate_dori,
    "morote-dori": d_morote_dori,
    "ryote-dori": d_ryote_dori,
    "kata-dori": d_kata_dori,
    "mune-dori": d_mune_dori,
    "ushiro-ryote-dori": d_ushiro_ryote_dori,
}


def get(term_id: str) -> str | None:
    fn = DIAGRAMS.get(term_id)
    return fn() if fn else None


def has_diagram(term_id: str) -> bool:
    return term_id in DIAGRAMS


def available_ids() -> list[str]:
    return sorted(DIAGRAMS.keys())


# 3D-Szenen — synchron zu app/static/js/aikido3d.js (SCENES-Objekt).
# Wenn hier gelistet, zeigt term.html ein interaktives Canvas statt/neben SVG.
SCENE_IDS = frozenset([
    "uke", "nage", "tori",
    "migi", "hidari", "mae", "ushiro",
    "hanmi", "ai-hanmi", "gyaku-hanmi",
    "ai-hanmi-katate-dori", "gyaku-hanmi-katate-dori",
    "omote", "ura",
    "irimi", "tenkan", "tai-sabaki", "irimi-tenkan", "tai-no-henko",
    "shomen-uchi", "yokomen-uchi", "tsuki",
    "katate-dori", "morote-dori", "ryote-dori", "kata-dori", "mune-dori",
    "ushiro-ryote-dori",
])


def has_scene(term_id: str) -> bool:
    return term_id in SCENE_IDS
