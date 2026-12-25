import json

from django.utils.translation import gettext_lazy as _

STATES = [
    {"index": 1, "n": _("OK / Ampel Grün (Success)"), "h": 142, "t": _("✓ Stabil"), "side": 1},
    {"index": 2, "n": _("Positiv / Info (Info)"), "h": 185, "t": _("ℹ Info"), "side": 1},
    {"index": 3, "n": _("Mittel / Achtung (Warning)"), "h": 43, "t": _("⚠ Achtung"), "side": 2},
    {"index": 4, "n": _("Warnung"), "h": 26, "t": _("⚡ Warnung"), "side": 2},
    {"index": 5, "n": _("Schlecht / Negativ (Danger)"), "h": 4, "t": _("✕ Fehler"), "side": 2},
    {"index": 6, "n": _("Gefahr / Kritisch"), "h": 338, "t": _("🛑 Gefahr"), "side": 2},
    {"index": 7, "n": _("Neutral / Inaktiv (Secondary)"), "h": None, "t": _("• Inaktiv"), "side": 0},
    {"index": 8, "n": _("Fokus / Highlight"), "h": 272, "t": _("★ Fokus"), "side": 1},
]

MOODS = {
    "modern":    {"s": 70, "l": 50, "bg": "#f4f6f9", "dark": False, "shift": 0.06, "surface": "tinted", "svg": "topography", "font": "sans"},
    "dualtone":  {"s": 78, "l": 52, "bg": "#f4f6f9", "dark": False, "shift": 0.00, "dual": True, "surface": "tinted", "svg": "curves", "font": "sans"},
    "serioes":   {"s": 42, "l": 45, "bg": "#f1f5f9", "dark": False, "shift": 0.10, "surface": "glass", "svg": "grid", "font": "serif"},
    "dunkel":    {"s": 65, "l": 52, "bg": "#0f172a", "dark": True,  "shift": 0.08, "surface": "glass", "svg": "grid", "font": "tech"},
    "brutalism": {"s": 92, "l": 56, "bg": "#050505", "dark": True,  "shift": 0.00, "brutal": True, "surface": "brutal", "svg": "brutal_grid", "font": "mono"},
    "wellness":  {"s": 36, "l": 74, "bg": "#f6f7f4", "dark": False, "shift": 0.18, "surface": "tinted", "svg": "topography", "font": "rounded"},
    "ecofuture": {"s": 88, "l": 52, "bg": "#141d18", "dark": True,  "shift": 0.05, "eco": True, "surface": "tinted", "svg": "curves", "font": "tech"},
    "moody":     {"s": 58, "l": 36, "bg": "#16131c", "dark": True,  "shift": 0.12, "surface": "tinted", "svg": "aura", "font": "tech"},
    "fancy":     {"s": 65, "l": 68, "bg": "#f8f5fc", "dark": False, "shift": 0.12, "surface": "tinted", "svg": "aura", "font": "rounded"},
    "vintage":   {"s": 48, "l": 54, "bg": "#f5f0e6", "dark": False, "shift": 0.25, "warm": True, "surface": "tinted", "svg": "aura", "font": "serif"},
    "knallbunt": {"s": 95, "l": 52, "bg": "#f4f6f9", "dark": False, "shift": 0.02, "surface": "solid", "svg": "curves", "font": "rounded"},
    "neon":      {"s": 100,"l": 55, "bg": "#090a0f", "dark": True,  "shift": 0.00, "glow": True, "surface": "tinted", "svg": "curves", "font": "tech"},
    "duester":   {"s": 35, "l": 38, "bg": "#111317", "dark": True,  "shift": 0.15, "surface": "glass", "svg": "aura", "font": "tech"},
    "earth":     {"s": 32, "l": 48, "bg": "#ede6dc", "dark": False, "shift": 0.15, "earth": True, "surface": "tinted", "svg": "topography", "font": "serif"},
    "monochrom": {"s": 55, "l": 50, "bg": "#f4f6f9", "dark": False, "shift": 0.88, "surface": "glass", "svg": "grid", "font": "sans"},
    "grayscale": {"s": 0,  "l": 50, "bg": "#efefef", "dark": False, "shift": 0.00, "surface": "glass", "svg": "grid", "font": "sans"},
    "liquid_light":    {"s": 68, "l": 48, "bg": "#e7ecf0", "dark": False, "shift": 0.06, "surface": "liquid", "svg": "topography", "font": "sans", "scale": "normal"},
    "liquid_dark":     {"s": 72, "l": 52, "bg": "#0b0d11", "dark": True,  "shift": 0.06, "surface": "liquid", "svg": "grid", "font": "tech", "scale": "normal"},
    "cockpit_compact": {"s": 70, "l": 50, "bg": "#0f172a", "dark": True,  "shift": 0.08, "surface": "liquid", "svg": "grid", "font": "tech", "scale": "compact"},
    "editorial_air":   {"s": 50, "l": 52, "bg": "#f8fafc", "dark": False, "shift": 0.12, "surface": "tinted", "svg": "aura", "font": "serif", "scale": "comfortable"},
}

CARD_SURFACES = ("auto", "solid", "flat", "glass", "tinted", "liquid", "brutal")
KPI_CARD_SIZES = ("pill", "compact", "normal", "large")
KPI_COLUMNS = ("auto", "3", "4", "5", "6")
KPI_STYLES = ("auto", "accent_left", "minimal", "filled")
PRODUCT_CARD_STYLES = ("auto", "accent_top", "accent_left", "tinted", "glass_aura", "border_glow", "minimal")
PRODUCT_CARD_SIZES = ("compact", "normal", "large")
PRODUCT_CARD_COLUMNS = ("auto", "2", "3", "4")
BG_SVG_MODES = ("auto", "topography", "grid", "curves", "aura", "brutal_grid", "none")
MENU_LAYOUTS = ("top", "sidebar")
MENU_STYLES = ("auto", "glass", "gradient")
FONT_FAMILIES = ("auto", "sans", "rounded", "serif", "tech", "mono")
FONT_SCALES = ("auto", "compact", "normal", "comfortable")

UI_TOKEN_GROUPS = [
    {
        "key": "buttons",
        "label": _("Buttons"),
        "icon": "bi-hand-index-thumb",
        "tokens": [
            {"key": "btn_primary_style", "label": _("Primär-Button Stil"), "type": "enum", "choices": [("gradient", _("Verlauf (Gradient)")), ("solid", _("Einfarbig (Fixiert)"))]},
            {"key": "btn_primary_bg", "label": _("Primär-Button Hintergrund"), "type": "color"},
            {"key": "btn_primary_text", "label": _("Primär-Button Text"), "type": "color"},
            {"key": "btn_primary_hover_bg", "label": _("Primär-Button Hover"), "type": "color"},
            {"key": "btn_secondary_text", "label": _("Sekundär-Button Text"), "type": "color"},
            {"key": "btn_secondary_border", "label": _("Sekundär-Button Rahmen"), "type": "color"},
            {"key": "btn_disabled_bg", "label": _("Deaktiviert (Passiv) Hintergrund"), "type": "color"},
            {"key": "btn_disabled_text", "label": _("Deaktiviert (Passiv) Text"), "type": "color"},
        ],
    },
    {
        "key": "links",
        "label": _("Links & Footer"),
        "icon": "bi-link-45deg",
        "tokens": [
            {"key": "link_color", "label": _("Link-Farbe (Normal)"), "type": "color"},
            {"key": "link_hover_color", "label": _("Link-Farbe (Hover / Aktiv)"), "type": "color"},
            {"key": "link_underline", "label": _("Unterstreichung"), "type": "enum", "choices": [("hover", _("Bei Hover")), ("always", _("Immer unterstrichen")), ("none", _("Nie"))]},
        ],
    },
    {
        "key": "typography",
        "label": _("Schrift & Text"),
        "icon": "bi-fonts",
        "tokens": [
            {"key": "heading_color", "label": _("Überschriften"), "type": "color"},
            {"key": "text_color", "label": _("Fließtext"), "type": "color"},
            {"key": "muted_text_color", "label": _("Sekundär- / Hilfetext"), "type": "color"},
        ],
    },
    {
        "key": "controls",
        "label": _("Schalter & Slider"),
        "icon": "bi-toggles",
        "tokens": [
            {"key": "control_active_bg", "label": _("Aktiv (An / Regler)"), "type": "color"},
            {"key": "control_passive_bg", "label": _("Passiv (Aus / Spur)"), "type": "color"},
            {"key": "control_passive_border", "label": _("Passiv-Rahmen"), "type": "color"},
        ],
    },
    {
        "key": "inputs",
        "label": _("Eingabefelder"),
        "icon": "bi-input-cursor-text",
        "tokens": [
            {"key": "input_bg", "label": _("Feld-Hintergrund (Normal)"), "type": "color"},
            {"key": "input_border", "label": _("Feld-Rahmen (Passiv)"), "type": "color"},
            {"key": "input_focus_color", "label": _("Fokus-Akzent (Aktiv)"), "type": "color"},
            {"key": "input_disabled_bg", "label": _("Deaktiviert (Passiv) Fläche"), "type": "color"},
        ],
    },
    {
        "key": "tabs",
        "label": _("Tabs & Reiter"),
        "icon": "bi-folder2-open",
        "tokens": [
            {"key": "tab_active_bg", "label": _("Aktiver Reiter Hintergrund"), "type": "color"},
            {"key": "tab_active_text", "label": _("Aktiver Reiter Text"), "type": "color"},
            {"key": "tab_active_accent", "label": _("Aktiver Reiter Akzentlinie"), "type": "color"},
            {"key": "tab_passive_bg", "label": _("Passiver Reiter Hintergrund"), "type": "color"},
            {"key": "tab_passive_text", "label": _("Passiver Reiter Text"), "type": "color"},
            {"key": "tab_passive_border", "label": _("Reiter-Rahmen"), "type": "color"},
            {"key": "tab_hover_bg", "label": _("Reiter Hover Hintergrund"), "type": "color"},
            {"key": "tab_hover_text", "label": _("Reiter Hover Text"), "type": "color"},
        ],
    },
    {
        "key": "surfaces",
        "label": _("Flächen & Tabellen"),
        "icon": "bi-layers",
        "tokens": [
            {"key": "page_bg", "label": _("Seiten-Hintergrund"), "type": "color"},
            {"key": "card_bg", "label": _("Karten-Hintergrund"), "type": "color"},
            {"key": "card_border", "label": _("Karten- & Tabellen-Rahmen"), "type": "color"},
            {"key": "table_header_bg", "label": _("Tabellenkopf Hintergrund"), "type": "color"},
            {"key": "table_header_text", "label": _("Tabellenkopf Text"), "type": "color"},
        ],
    },
    {
        "key": "filters_menus",
        "label": _("Filterleisten & Untermenüs"),
        "icon": "bi-funnel",
        "tokens": [
            {"key": "dropdown_bg", "label": _("Untermenü Hintergrund"), "type": "color"},
            {"key": "dropdown_text", "label": _("Untermenü Text"), "type": "color"},
            {"key": "dropdown_border", "label": _("Untermenü Rahmen"), "type": "color"},
            {"key": "dropdown_hover_bg", "label": _("Untermenü Hover / Aktiv"), "type": "color"},
            {"key": "filter_pill_bg", "label": _("Filter-Pill / Auswahl Hintergrund"), "type": "color"},
            {"key": "filter_pill_border", "label": _("Filter-Pill / Auswahl Rahmen"), "type": "color"},
        ],
    },
]

UI_TOKEN_SPECS = {
    tok["key"]: tok
    for grp in UI_TOKEN_GROUPS
    for tok in grp["tokens"]
}

APP_PRESETS = {
    "finanz_serioes": {
        "label": _("Finanz-Seriös"),
        "c1": "#1E3A8A",
        "c2": "#0F766E",
        "mood": "serioes",
        "bg_mode": "light",
        "card_surface": "glass",
        "bg_svg_mode": "grid",
        "font_scale": "normal",
    },
    "modern_glass": {
        "label": _("Modern Glass"),
        "c1": "#3B82F6",
        "c2": "#10B981",
        "mood": "modern",
        "bg_mode": "auto",
        "card_surface": "tinted",
        "bg_svg_mode": "topography",
        "font_scale": "normal",
    },
    "neon_dark": {
        "label": _("Neon Dark"),
        "c1": "#06B6D4",
        "c2": "#EC4899",
        "mood": "neon",
        "bg_mode": "dark",
        "card_surface": "tinted",
        "bg_svg_mode": "curves",
        "font_scale": "normal",
    },
    "eco_future": {
        "label": _("Eco Future"),
        "c1": "#10B981",
        "c2": "#84CC16",
        "mood": "ecofuture",
        "bg_mode": "dark",
        "card_surface": "tinted",
        "bg_svg_mode": "curves",
        "font_scale": "normal",
    },
    "brutal_contrast": {
        "label": _("Polished Brutalism"),
        "c1": "#F59E0B",
        "c2": "#EF4444",
        "mood": "brutalism",
        "bg_mode": "dark",
        "card_surface": "brutal",
        "bg_svg_mode": "brutal_grid",
        "font_scale": "normal",
    },
    "liquid_emerald": {
        "label": _("Liquid Glass · Finanz"),
        "c1": "#43A36B",
        "c2": "#9D7A96",
        "mood": "liquid_light",
        "bg_mode": "light",
        "card_surface": "liquid",
        "bg_svg_mode": "topography",
        "font_scale": "normal",
        "glass_alpha": 36,
        "glass_blur": 14,
        "bg_strength": 75,
    },
    "liquid_smoked": {
        "label": _("Liquid Glass · Rauchglas"),
        "c1": "#43A36B",
        "c2": "#3B82F6",
        "mood": "liquid_dark",
        "bg_mode": "dark",
        "card_surface": "liquid",
        "bg_svg_mode": "grid",
        "font_scale": "normal",
        "glass_alpha": 32,
        "glass_blur": 14,
        "bg_strength": 75,
    },
    "cockpit_kompakt": {
        "label": _("Cockpit · Kompakt"),
        "c1": "#0EA5E9",
        "c2": "#6366F1",
        "mood": "cockpit_compact",
        "bg_mode": "dark",
        "card_surface": "liquid",
        "bg_svg_mode": "grid",
        "font_scale": "compact",
        "ui_zoom": 95,
        "glass_alpha": 38,
        "glass_blur": 12,
        "bg_strength": 60,
    },
    "lounge_grosszuegig": {
        "label": _("Lounge · Großzügig"),
        "c1": "#8B5CF6",
        "c2": "#EC4899",
        "mood": "editorial_air",
        "bg_mode": "light",
        "card_surface": "liquid",
        "bg_svg_mode": "aura",
        "font_scale": "comfortable",
        "ui_zoom": 100,
        "glass_alpha": 44,
        "glass_blur": 18,
        "bg_strength": 60,
    },
    "werkstatt_pro": {
        "label": _("Werkstatt · Kompakt"),
        "c1": "#F97316",
        "c2": "#EAB308",
        "mood": "dunkel",
        "bg_mode": "dark",
        "card_surface": "glass",
        "bg_svg_mode": "grid",
        "font_scale": "compact",
        "ui_zoom": 100,
    },
    "nordic_calm": {
        "label": _("Nordic · Großzügig"),
        "c1": "#0D9488",
        "c2": "#38BDF8",
        "mood": "wellness",
        "bg_mode": "light",
        "card_surface": "tinted",
        "bg_svg_mode": "topography",
        "font_scale": "comfortable",
        "ui_zoom": 100,
    },
    "gedenken_erinnerung": {
        "label": _("Gedenken & Erinnerung"),
        "c1": "#4F6354",
        "c2": "#8C7254",
        "mood": "earth",
        "bg_mode": "light",
        "card_surface": "solid",
        "bg_svg_mode": "none",
        "font_family": "serif",
        "font_scale": "comfortable",
        "contrast_mode": "strict",
        "ui_zoom": 100,
        "bg_strength": 25,
    },
}

DEFAULT_SETTINGS = {
    "c1": "#6610f2",
    "c2": "#0d6efd",
    "c3": "#ec4899",
    "gradient_use_c3": False,
    "gradient_type": "linear",
    "gradient_space": "oklch",
    "gradient_hue_mode": "shorter",
    "gradient_angle": 135,
    "gradient_radial_shape": "circle at center",
    "gradient_mid_pos": 50,
    "mood": "modern",
    "bg_mode": "auto",
    "day_bg_mode": "light",
    "bg_custom": "#ffffff",
    "sync_cards_and_charts": True,
    "state_overrides": {},
    "card_surface": "auto",
    "contrast_mode": "balanced",
    "bg_svg_mode": "auto",
    "kpi_sparklines": True,
    "kpi_progress_bars": True,
    "kpi_watermarks": True,
    "kpi_spotlight": True,
    "kpi_click_navigation": True,
    "kpi_card_size": "compact",
    "kpi_columns": "auto",
    "kpi_style": "auto",
    "product_card_style": "auto",
    "product_card_size": "normal",
    "product_card_columns": "auto",
    "product_card_glow": True,
    "product_card_hover_lift": True,
    "product_card_price_highlight": False,
    "product_card_show_cat_pill": True,
    "product_card_show_mood_badges": True,
    "kpi_url_overrides": {},
    "dashboard_layouts": {},
    "dashboard_role_layouts": {},
    "menu_layout": "top",
    "menu_style": "auto",
    "menu_overflow_mode": "auto_more",
    "menu_sticky_mode": "smart",
    "menu_user_style": "split",
    "font_family": "auto",
    "font_scale": "normal",
    "ui_zoom": 100,
    "glass_alpha": 32,
    "glass_blur": 14,
    "bg_strength": 65,
    "menu_config": [],
    "brand_title": "",
    "brand_icon": "",
    "default_genre": "",
    "genre_photos_enabled": False,
    "table_header_color": "",
    "ui_tokens": {"light": {}, "dark": {}},
    "media_webp_quality": 82,
    "media_keep_aspect": False,
    "allow_user_design": False,
    "user_custom_design": False,
}


def _clean_hex(val):
    if not isinstance(val, str):
        return ""
    s = val.strip()
    if not s.startswith("#"):
        return ""
    body = s[1:]
    if len(body) == 3 and all(c in "0123456789abcdefABCDEF" for c in body):
        body = "".join(c * 2 for c in body)
    if len(body) == 6 and all(c in "0123456789abcdefABCDEF" for c in body):
        return f"#{body.upper()}"
    return ""


def normalize_ui_tokens(raw):
    clean = {"light": {}, "dark": {}}
    if not isinstance(raw, dict):
        return clean
    has_mode_keys = any(k in raw for k in ("light", "dark"))
    sources = (
        (("light", raw.get("light")), ("dark", raw.get("dark")))
        if has_mode_keys
        else (("light", raw), ("dark", raw))
    )
    for mode, bucket in sources:
        if not isinstance(bucket, dict):
            continue
        for key, val in bucket.items():
            spec = UI_TOKEN_SPECS.get(key)
            if not spec or val is None:
                continue
            if spec["type"] == "color":
                hx = _clean_hex(str(val))
                if hx:
                    clean[mode][key] = hx
            elif spec["type"] == "enum":
                allowed = {c[0] for c in spec["choices"]}
                sval = str(val).strip()
                if sval in allowed:
                    clean[mode][key] = sval
    return clean


def _relative_luminance(hex_str):
    hx = _clean_hex(hex_str) or "#000000"
    r = int(hx[1:3], 16) / 255.0
    g = int(hx[3:5], 16) / 255.0
    b = int(hx[5:7], 16) / 255.0

    def _lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(hex1, hex2):
    l1 = _relative_luminance(hex1)
    l2 = _relative_luminance(hex2)
    hi, lo = (l1, l2) if l1 >= l2 else (l2, l1)
    return round((hi + 0.05) / (lo + 0.05), 2)


def ensure_min_contrast(fg_hex, bg_hex, is_dark=False, min_ratio=4.5):
    fg = _clean_hex(fg_hex) or ("#60A5FA" if is_dark else "#1D4ED8")
    bg = _clean_hex(bg_hex) or ("#0F172A" if is_dark else "#F4F6F9")
    if contrast_ratio(fg, bg) >= min_ratio:
        return fg
    hsl = hex_to_hsl(fg)
    l = hsl["l"]
    step = 4 if is_dark else -4
    for _ in range(20):
        l = max(12, min(92, l + step))
        cand = hsl_to_hex(hsl["h"], hsl["s"], l)
        if contrast_ratio(cand, bg) >= min_ratio:
            return cand
        if l in (12, 92):
            break
    return hsl_to_hex(hsl["h"], hsl["s"], l)


def hex_to_hsl(hex_str):
    if not hex_str or not isinstance(hex_str, str):
        return {"h": 217, "s": 91, "l": 60}
    clean = hex_str.strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(c * 2 for c in clean)
    if len(clean) != 6:
        return {"h": 217, "s": 91, "l": 60}
    try:
        r = int(clean[0:2], 16) / 255.0
        g = int(clean[2:4], 16) / 255.0
        b = int(clean[4:6], 16) / 255.0
    except ValueError:
        return {"h": 217, "s": 91, "l": 60}

    mx = max(r, g, b)
    mn = min(r, g, b)
    l = (mx + mn) / 2.0
    if mx == mn:
        h = s = 0.0
    else:
        d = mx - mn
        s = d / (2.0 - mx - mn) if l > 0.5 else d / (mx + mn)
        if mx == r:
            h = (g - b) / d + (6.0 if g < b else 0.0)
        elif mx == g:
            h = (b - r) / d + 2.0
        else:
            h = (r - g) / d + 4.0
        h *= 60.0
    return {"h": round(h) % 360, "s": round(s * 100), "l": round(l * 100)}


def hsl_to_hex(h, s, l):
    h = h % 360
    s = max(0, min(100, s))
    l = max(0, min(100, l))
    l_norm = l / 100.0
    a = (s * min(l_norm, 1.0 - l_norm)) / 100.0

    def f(n):
        k = (n + h / 30.0) % 12.0
        color = l_norm - a * max(min(k - 3.0, 9.0 - k, 1.0), -1.0)
        return f"{round(255 * color):02x}"

    return f"#{f(0)}{f(8)}{f(4)}".upper()


CONTRAST_MODES = ("balanced", "strict", "prefer_white")


def get_contrast_text(hex_str, mode="balanced"):
    if not hex_str or not isinstance(hex_str, str):
        return "#ffffff"
    clean = hex_str.strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(c * 2 for c in clean)
    if len(clean) != 6:
        return "#ffffff"
    try:
        r = int(clean[0:2], 16) / 255.0
        g = int(clean[2:4], 16) / 255.0
        b = int(clean[4:6], 16) / 255.0
    except ValueError:
        return "#ffffff"

    def _lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

    l_bg = 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)
    l_dark = 0.0221738  # relative luminance of #1e293b
    c_white = (1.0 + 0.05) / (l_bg + 0.05)
    c_dark = (max(l_bg, l_dark) + 0.05) / (min(l_bg, l_dark) + 0.05)
    if mode == "strict":
        return "#ffffff" if c_white >= c_dark else "#1e293b"
    if mode == "prefer_white":
        return "#ffffff" if c_white >= 1.9 else "#1e293b"
    return "#ffffff" if c_white >= 2.4 else "#1e293b"


VALID_GRADIENT_TYPES = ("linear", "radial", "conic")
VALID_GRADIENT_SPACES = ("oklch", "oklab", "srgb")
VALID_GRADIENT_HUE_MODES = ("shorter", "longer")
VALID_GRADIENT_RADIAL_SHAPES = (
    "circle at center",
    "ellipse at center",
    "circle at top left",
    "circle at top right",
    "circle at bottom left",
    "circle at bottom right",
)


def _clamp_grad_int(val, lo, hi, default):
    try:
        return max(lo, min(hi, int(val)))
    except (TypeError, ValueError):
        return default


def build_gradient_css(data: dict) -> str:
    c1 = (_clean_hex(data.get("c1")) or "#6610f2").lower()
    c2 = (_clean_hex(data.get("c2")) or "#0d6efd").lower()
    use_c3 = bool(data.get("gradient_use_c3", False))
    c3 = (_clean_hex(data.get("c3")) or "#ec4899").lower()
    gtype = data.get("gradient_type") if data.get("gradient_type") in VALID_GRADIENT_TYPES else "linear"
    space = data.get("gradient_space") if data.get("gradient_space") in VALID_GRADIENT_SPACES else "oklch"
    hue_mode = data.get("gradient_hue_mode") if data.get("gradient_hue_mode") in VALID_GRADIENT_HUE_MODES else "shorter"
    angle = _clamp_grad_int(data.get("gradient_angle"), 0, 360, 135)
    shape = (
        data.get("gradient_radial_shape")
        if data.get("gradient_radial_shape") in VALID_GRADIENT_RADIAL_SHAPES
        else "circle at center"
    )
    mid_pos = _clamp_grad_int(data.get("gradient_mid_pos"), 10, 90, 50)

    if gtype == "radial":
        direction = shape
    elif gtype == "conic":
        direction = f"from {angle}deg"
    else:
        direction = f"{angle}deg"

    if space == "srgb":
        space_part = ""
    elif space == "oklch" and hue_mode == "longer":
        space_part = " in oklch longer hue"
    else:
        space_part = f" in {space}"

    if use_c3:
        stops = f"{c1} 0%, {c3} {mid_pos}%, {c2} 100%"
    else:
        stops = f"{c1} 0%, {c2} 100%"
    return f"{gtype}-gradient({direction}{space_part}, {stops})"


def normalize_settings(raw):
    data = dict(DEFAULT_SETTINGS)
    if isinstance(raw, dict):
        for k in data:
            if k in raw and raw[k] is not None:
                data[k] = raw[k]

    if data["mood"] not in MOODS:
        data["mood"] = "modern"
    if data["bg_mode"] not in ("auto", "light", "dark", "custom"):
        data["bg_mode"] = "auto"
    if data["day_bg_mode"] not in ("auto", "light", "custom"):
        data["day_bg_mode"] = "light"
    if data["card_surface"] not in CARD_SURFACES:
        data["card_surface"] = "auto"
    if data.get("contrast_mode") not in CONTRAST_MODES:
        data["contrast_mode"] = "balanced"
    if data["bg_svg_mode"] not in BG_SVG_MODES:
        data["bg_svg_mode"] = "auto"
    if data["menu_layout"] not in MENU_LAYOUTS:
        data["menu_layout"] = "top"
    if data["menu_style"] not in MENU_STYLES:
        data["menu_style"] = "auto"
    if data["font_family"] not in FONT_FAMILIES:
        data["font_family"] = "auto"
    if data["font_scale"] not in FONT_SCALES:
        data["font_scale"] = "normal"
    if data.get("kpi_card_size") not in KPI_CARD_SIZES:
        data["kpi_card_size"] = "compact"
    if str(data.get("kpi_columns") or "auto") not in KPI_COLUMNS:
        data["kpi_columns"] = "auto"
    else:
        data["kpi_columns"] = str(data.get("kpi_columns") or "auto")
    if data.get("kpi_style") not in KPI_STYLES:
        data["kpi_style"] = "auto"
    if data.get("product_card_style") not in PRODUCT_CARD_STYLES:
        data["product_card_style"] = "auto"
    if data.get("product_card_size") not in PRODUCT_CARD_SIZES:
        data["product_card_size"] = "normal"
    if str(data.get("product_card_columns") or "auto") not in PRODUCT_CARD_COLUMNS:
        data["product_card_columns"] = "auto"
    else:
        data["product_card_columns"] = str(data.get("product_card_columns") or "auto")
    for _pk, _pd in (
        ("product_card_glow", True),
        ("product_card_hover_lift", True),
        ("product_card_price_highlight", False),
        ("product_card_show_cat_pill", True),
        ("product_card_show_mood_badges", True),
    ):
        data[_pk] = bool(data.get(_pk, _pd))
    if not isinstance(data.get("dashboard_layouts"), dict):
        data["dashboard_layouts"] = {}
    if not isinstance(data.get("dashboard_role_layouts"), dict):
        data["dashboard_role_layouts"] = {}
    from .genres import is_valid_genre
    if not is_valid_genre(data.get("default_genre", "")):
        data["default_genre"] = ""
    data["genre_photos_enabled"] = bool(data.get("genre_photos_enabled", False))
    th_col = str(data.get("table_header_color") or "").strip()
    if th_col.startswith("#") and len(th_col) in (4, 7):
        data["table_header_color"] = th_col.upper()
    else:
        data["table_header_color"] = ""

    def _clamp_int(val, lo, hi, default):
        try:
            return max(lo, min(hi, int(val)))
        except (TypeError, ValueError):
            return default

    data["ui_zoom"] = _clamp_int(data.get("ui_zoom"), 10, 100, 100)
    data["glass_alpha"] = _clamp_int(data.get("glass_alpha"), 10, 85, 32)
    data["glass_blur"] = _clamp_int(data.get("glass_blur"), 2, 28, 14)
    data["bg_strength"] = _clamp_int(data.get("bg_strength"), 20, 100, 65)
    data["glass_alpha_css"] = f"{data['glass_alpha'] / 100:.2f}"
    data["bg_strength_css"] = f"{data['bg_strength'] / 100:.2f}"
    if not isinstance(data["menu_config"], list):
        data["menu_config"] = []
    if data.get("menu_overflow_mode") not in ("wrap", "auto_more", "single"):
        data["menu_overflow_mode"] = "auto_more"
    if data.get("menu_sticky_mode") not in ("smart", "always", "off"):
        data["menu_sticky_mode"] = "smart"
    if data.get("menu_user_style") not in ("split", "avatar", "full"):
        data["menu_user_style"] = "split"
    data["brand_title"] = str(data.get("brand_title") or "").strip()[:60]
    raw_brand_icon = str(data.get("brand_icon") or "").strip()
    if raw_brand_icon == "none":
        data["brand_icon"] = "none"
    elif raw_brand_icon.startswith("bi-"):
        data["brand_icon"] = raw_brand_icon[:60]
    else:
        data["brand_icon"] = ""
    data["table_header_color"] = str(data.get("table_header_color") or "").strip()[:16]
    data["ui_tokens"] = normalize_ui_tokens(data.get("ui_tokens"))
    try:
        mq = int(data.get("media_webp_quality", 82))
    except (TypeError, ValueError):
        mq = 82
    data["media_webp_quality"] = mq if mq in (75, 82, 90) else 82
    data["media_keep_aspect"] = bool(data.get("media_keep_aspect", False))
    data["allow_user_design"] = bool(data.get("allow_user_design", False))
    data["user_custom_design"] = bool(data.get("user_custom_design", False))
    if not isinstance(data["state_overrides"], dict):
        data["state_overrides"] = {}
    raw_kpi_ov = data.get("kpi_url_overrides")
    clean_kpi_ov = {}
    if isinstance(raw_kpi_ov, dict):
        for k, v in raw_kpi_ov.items():
            ks = str(k or "").strip()[:120]
            vs = str(v or "").strip()[:300]
            if ks and vs:
                clean_kpi_ov[ks] = vs
    data["kpi_url_overrides"] = clean_kpi_ov
    data["kpi_url_overrides_json"] = json.dumps(clean_kpi_ov, ensure_ascii=False) if clean_kpi_ov else ""
    data["kpi_url_overrides_text"] = "\n".join(f"{k} = {v}" for k, v in clean_kpi_ov.items())

    m = MOODS[data["mood"]]
    data["resolved_card_surface"] = m.get("surface", "tinted") if data["card_surface"] == "auto" else data["card_surface"]
    data["resolved_bg_svg"] = m.get("svg", "topography") if data["bg_svg_mode"] == "auto" else data["bg_svg_mode"]
    data["resolved_menu_style"] = (
        ("brutal" if data["resolved_card_surface"] == "brutal" else "gradient")
        if data["menu_style"] == "auto"
        else data["menu_style"]
    )
    data["resolved_font_family"] = m.get("font", "sans") if data["font_family"] == "auto" else data["font_family"]
    data["resolved_font_scale"] = m.get("scale", "normal") if data["font_scale"] == "auto" else data["font_scale"]
    for bkey in ("sync_cards_and_charts", "kpi_sparklines", "kpi_progress_bars", "kpi_watermarks", "kpi_spotlight", "kpi_click_navigation", "gradient_use_c3"):
        data[bkey] = bool(data[bkey])
    data["c3"] = _clean_hex(data.get("c3")) or "#ec4899"
    if data.get("gradient_type") not in VALID_GRADIENT_TYPES:
        data["gradient_type"] = "linear"
    if data.get("gradient_space") not in VALID_GRADIENT_SPACES:
        data["gradient_space"] = "oklch"
    if data.get("gradient_hue_mode") not in VALID_GRADIENT_HUE_MODES:
        data["gradient_hue_mode"] = "shorter"
    data["gradient_angle"] = _clamp_int(data.get("gradient_angle"), 0, 360, 135)
    if data.get("gradient_radial_shape") not in VALID_GRADIENT_RADIAL_SHAPES:
        data["gradient_radial_shape"] = "circle at center"
    data["gradient_mid_pos"] = _clamp_int(data.get("gradient_mid_pos"), 10, 90, 50)
    data["gradient_css"] = build_gradient_css(data)
    return data


def _compute_single_state(st_h, st_side, idx, base1, base2, mood_key, m, is_dark, contrast_mode="balanced"):
    hue = base1["h"] if st_h is None else round(st_h + (base1["h"] - st_h) * m["shift"])
    s = (0 if m["s"] == 0 else 12) if st_h is None else m["s"]
    l = m["l"]

    if m.get("dual"):
        if st_side == 1:
            hue = base1["h"]
            l = 46 if idx == 0 else (56 if idx == 1 else 38)
        elif st_side == 2:
            hue = base2["h"]
            l = min(68, 38 + (max(0, idx - 2) * 7))
        else:
            hue = round((base1["h"] + base2["h"]) / 2)
            s = 14
            l = 50

    if m.get("warm") and st_h is not None:
        hue = round(hue * 0.85 + 35 * 0.15)
    if m.get("earth"):
        hue = 32 if st_h is None else round(hue * 0.35 + 28 * 0.65)
        l = min(68, 35 + ((idx % 8) * 4))
    if m.get("eco") and st_h is not None:
        if st_h in (142, 185):
            s = 48
            l = 44
        else:
            s = 98
            l = 56
    if mood_key in ("monochrom", "grayscale"):
        l = min(76, 24 + ((idx % 8) * 7))
    elif not m.get("dual") and st_h is not None and 35 <= st_h <= 55 and not is_dark and mood_key != "wellness":
        l = max(48, l)

    hex_val = hsl_to_hex(hue, s, l)
    alpha = 0.24 if is_dark else 0.15
    bg = f"hsla({hue % 360}, {s}%, {l}%, {alpha})"
    txt = hsl_to_hex(hue, s, min(86, l + 24)) if is_dark else hsl_to_hex(hue, s, max(22, l - 26))
    card_text = get_contrast_text(hex_val, mode=contrast_mode)
    return {
        "hue": hue % 360,
        "s": s,
        "l": l,
        "hex": hex_val,
        "bg": bg,
        "txt": txt,
        "card_text": card_text,
    }


def _hex_to_rgb_csv(hex_color, fallback="13, 110, 253"):
    h = str(hex_color or "").strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        return fallback
    try:
        return f"{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}"
    except ValueError:
        return fallback


def compute_theme_palette(
    c1="#6610f2",
    c2="#0d6efd",
    mood_key="modern",
    bg_mode="auto",
    bg_custom="#e2e8f0",
    state_overrides=None,
    table_header_color="",
    ui_tokens=None,
    contrast_mode="balanced",
):
    if contrast_mode not in CONTRAST_MODES:
        contrast_mode = "balanced"
    if mood_key not in MOODS:
        mood_key = "modern"
    m = MOODS[mood_key]
    overrides = state_overrides if isinstance(state_overrides, dict) else {}
    norm_ui_tokens = normalize_ui_tokens(ui_tokens)

    page_bg = m["bg"]
    is_dark = bool(m["dark"])
    if bg_mode == "light":
        page_bg = "#f4f6f9"
        is_dark = False
    elif bg_mode == "dark":
        page_bg = "#0f172a"
        is_dark = True
    elif bg_mode == "custom" and bg_custom:
        page_bg = bg_custom
        is_dark = hex_to_hsl(page_bg)["l"] < 50

    active_mode = "dark" if is_dark else "light"
    mode_pins = dict(norm_ui_tokens.get(active_mode) or {})
    if mode_pins.get("page_bg"):
        page_bg = mode_pins["page_bg"]

    base1 = hex_to_hsl(c1)
    base2 = hex_to_hsl(c2)

    computed_states = []
    states_by_index = {}
    for idx, st in enumerate(STATES):
        ov_raw = overrides.get(str(st["index"])) or overrides.get(st["index"])
        ov_bg = None
        ov_txt = None
        if isinstance(ov_raw, str):
            ov_bg = ov_raw
        elif isinstance(ov_raw, dict):
            ov_bg = ov_raw.get("bg")
            ov_txt = ov_raw.get("text")

        if isinstance(ov_bg, str) and ov_bg.strip().startswith("#") and len(ov_bg.strip()) in (4, 7):
            clean_ov = ov_bg.strip().upper()
            ov_hsl = hex_to_hsl(clean_ov)
            alpha = 0.24 if is_dark else 0.15
            res = {
                "hue": ov_hsl["h"],
                "s": ov_hsl["s"],
                "l": ov_hsl["l"],
                "hex": clean_ov,
                "bg": f"hsla({ov_hsl['h']}, {ov_hsl['s']}%, {ov_hsl['l']}%, {alpha})",
                "txt": hsl_to_hex(ov_hsl["h"], ov_hsl["s"], min(86, ov_hsl["l"] + 24)) if is_dark else hsl_to_hex(ov_hsl["h"], ov_hsl["s"], max(22, ov_hsl["l"] - 26)),
                "card_text": get_contrast_text(clean_ov, mode=contrast_mode),
            }
        else:
            res = _compute_single_state(st["h"], st["side"], idx, base1, base2, mood_key, m, is_dark, contrast_mode=contrast_mode)

        if isinstance(ov_txt, str) and ov_txt.strip().startswith("#") and len(ov_txt.strip()) in (4, 7):
            res["card_text"] = ov_txt.strip().upper()

        entry = {
            "index": st["index"],
            "name": str(st["n"]),
            "tag": str(st["t"]),
            **res,
        }
        computed_states.append(entry)
        states_by_index[st["index"]] = entry

    primary_hex = "#555555" if mood_key == "grayscale" else c1
    grad_start = "#333333" if mood_key == "grayscale" else c1
    grad_end = "#888888" if mood_key == "grayscale" else c2
    primary_hsl = hex_to_hsl(primary_hex)
    if is_dark:
        raw_accent_fg = hsl_to_hex(
            primary_hsl["h"],
            0 if mood_key == "grayscale" else max(35, primary_hsl["s"]),
            max(66, primary_hsl["l"]),
        )
    else:
        raw_accent_fg = hsl_to_hex(
            primary_hsl["h"],
            primary_hsl["s"],
            min(44, primary_hsl["l"]),
        )
    accent_fg_hex = ensure_min_contrast(raw_accent_fg, page_bg, is_dark=is_dark, min_ratio=4.5)
    btn_primary_text = get_contrast_text(primary_hex, mode=contrast_mode)

    text_color = "#f8fafc" if is_dark else "#1e293b"
    sidebar_bg = hsl_to_hex(base1["h"], min(25, m["s"]), 12 if is_dark else 96)
    clean_th = str(table_header_color or "").strip()
    if clean_th.startswith("#") and len(clean_th) in (4, 7):
        table_header_bg = clean_th.upper()
    else:
        table_header_bg = grad_start
    table_header_text = get_contrast_text(table_header_bg, mode=contrast_mode)
    table_body_bg = hsl_to_hex(base1["h"], min(18, m["s"]), 11 if is_dark else 99) if bg_mode != "custom" else page_bg
    table_body_text = text_color
    table_border = "#334155" if is_dark else "#dee2e6"

    # Resolve Layer 2 (pinned ui_tokens) over Layer 1 (auto defaults)
    resolved_btn_bg = mode_pins.get("btn_primary_bg") or primary_hex
    auto_btn_hover_hsl = hex_to_hsl(resolved_btn_bg)
    auto_btn_hover_bg = hsl_to_hex(
        auto_btn_hover_hsl["h"],
        auto_btn_hover_hsl["s"],
        min(82, auto_btn_hover_hsl["l"] + 8) if is_dark else max(18, auto_btn_hover_hsl["l"] - 8),
    )
    if "btn_primary_style" in mode_pins:
        resolved_btn_style = mode_pins["btn_primary_style"]
    elif "btn_primary_bg" in mode_pins:
        resolved_btn_style = "solid"
    else:
        resolved_btn_style = "gradient"
    resolved_btn_text = mode_pins.get("btn_primary_text") or get_contrast_text(resolved_btn_bg, mode=contrast_mode)
    resolved_btn_hover_bg = mode_pins.get("btn_primary_hover_bg") or auto_btn_hover_bg
    resolved_text_color = mode_pins.get("text_color") or text_color
    resolved_heading_color = mode_pins.get("heading_color") or resolved_text_color
    resolved_muted_color = mode_pins.get("muted_text_color") or ("#94A3B8" if is_dark else "#475569")
    resolved_link_color = mode_pins.get("link_color") or accent_fg_hex
    link_hsl = hex_to_hsl(resolved_link_color)
    auto_link_hover = hsl_to_hex(
        link_hsl["h"],
        link_hsl["s"],
        min(90, link_hsl["l"] + 10) if is_dark else max(14, link_hsl["l"] - 10),
    )
    resolved_link_hover = mode_pins.get("link_hover_color") or auto_link_hover
    resolved_link_underline = mode_pins.get("link_underline") or "hover"
    resolved_card_bg = mode_pins.get("card_bg") or page_bg
    resolved_card_border = mode_pins.get("card_border") or table_border
    resolved_th_bg = mode_pins.get("table_header_bg") or table_header_bg
    resolved_th_text = mode_pins.get("table_header_text") or get_contrast_text(resolved_th_bg, mode=contrast_mode)
    auto_input_bg = page_bg if (not is_dark and (m.get("earth") or m.get("warm") or bg_mode == "custom")) else table_body_bg
    resolved_input_bg = mode_pins.get("input_bg") or auto_input_bg
    resolved_input_border = mode_pins.get("input_border") or resolved_card_border
    resolved_input_focus = mode_pins.get("input_focus_color") or primary_hex
    resolved_input_disabled_bg = mode_pins.get("input_disabled_bg") or ("#0F172A" if is_dark else "#E9ECEF")
    resolved_ctrl_active = mode_pins.get("control_active_bg") or primary_hex
    resolved_ctrl_passive_bg = mode_pins.get("control_passive_bg") or ("#334155" if is_dark else "#CBD5E1")
    resolved_ctrl_passive_border = mode_pins.get("control_passive_border") or ("#475569" if is_dark else "#94A3B8")
    resolved_btn_sec_text = mode_pins.get("btn_secondary_text") or resolved_text_color
    resolved_btn_sec_border = mode_pins.get("btn_secondary_border") or ("#64748B" if is_dark else "#94A3B8")
    resolved_btn_dis_bg = mode_pins.get("btn_disabled_bg") or ("#1E293B" if is_dark else "#E2E8F0")
    resolved_btn_dis_text = mode_pins.get("btn_disabled_text") or ("#94A3B8" if is_dark else "#64748B")

    resolved_tab_active_bg = mode_pins.get("tab_active_bg") or resolved_card_bg
    resolved_tab_active_accent = mode_pins.get("tab_active_accent") or primary_hex
    resolved_tab_active_text = mode_pins.get("tab_active_text") or (
        get_contrast_text(resolved_tab_active_bg)
        if "tab_active_bg" in mode_pins and contrast_ratio(accent_fg_hex, resolved_tab_active_bg) < 4.5
        else ensure_min_contrast(accent_fg_hex, resolved_tab_active_bg, is_dark=is_dark, min_ratio=4.5)
    )
    resolved_tab_passive_bg = mode_pins.get("tab_passive_bg") or ("#1E293B" if is_dark else "#E8EEF5")
    resolved_tab_passive_text = mode_pins.get("tab_passive_text") or resolved_muted_color
    resolved_tab_passive_border = mode_pins.get("tab_passive_border") or resolved_card_border
    resolved_tab_hover_bg = mode_pins.get("tab_hover_bg") or ("#293548" if is_dark else "#DCE6F2")
    resolved_tab_hover_text = mode_pins.get("tab_hover_text") or resolved_link_color

    resolved_dropdown_bg = mode_pins.get("dropdown_bg") or ("#132238" if is_dark else "#F4F8FC")
    resolved_dropdown_text = mode_pins.get("dropdown_text") or resolved_text_color
    resolved_dropdown_border = mode_pins.get("dropdown_border") or resolved_card_border
    resolved_dropdown_hover_bg = mode_pins.get("dropdown_hover_bg") or ("#1F3556" if is_dark else "#DCE8F7")
    resolved_filter_pill_bg = mode_pins.get("filter_pill_bg") or ("#16263E" if is_dark else "#EEF4FB")
    resolved_filter_pill_border = mode_pins.get("filter_pill_border") or resolved_card_border

    resolved_ui_tokens = {
        "btn_primary_style": resolved_btn_style,
        "btn_primary_bg": resolved_btn_bg,
        "btn_primary_text": resolved_btn_text,
        "btn_primary_hover_bg": resolved_btn_hover_bg,
        "btn_secondary_text": resolved_btn_sec_text,
        "btn_secondary_border": resolved_btn_sec_border,
        "btn_disabled_bg": resolved_btn_dis_bg,
        "btn_disabled_text": resolved_btn_dis_text,
        "link_color": resolved_link_color,
        "link_hover_color": resolved_link_hover,
        "link_underline": resolved_link_underline,
        "heading_color": resolved_heading_color,
        "text_color": resolved_text_color,
        "muted_text_color": resolved_muted_color,
        "control_active_bg": resolved_ctrl_active,
        "control_passive_bg": resolved_ctrl_passive_bg,
        "control_passive_border": resolved_ctrl_passive_border,
        "input_bg": resolved_input_bg,
        "input_border": resolved_input_border,
        "input_focus_color": resolved_input_focus,
        "input_disabled_bg": resolved_input_disabled_bg,
        "tab_active_bg": resolved_tab_active_bg,
        "tab_active_text": resolved_tab_active_text,
        "tab_active_accent": resolved_tab_active_accent,
        "tab_passive_bg": resolved_tab_passive_bg,
        "tab_passive_text": resolved_tab_passive_text,
        "tab_passive_border": resolved_tab_passive_border,
        "tab_hover_bg": resolved_tab_hover_bg,
        "tab_hover_text": resolved_tab_hover_text,
        "page_bg": page_bg,
        "card_bg": resolved_card_bg,
        "card_border": resolved_card_border,
        "table_header_bg": resolved_th_bg,
        "table_header_text": resolved_th_text,
        "dropdown_bg": resolved_dropdown_bg,
        "dropdown_text": resolved_dropdown_text,
        "dropdown_border": resolved_dropdown_border,
        "dropdown_hover_bg": resolved_dropdown_hover_bg,
        "filter_pill_bg": resolved_filter_pill_bg,
        "filter_pill_border": resolved_filter_pill_border,
    }
    text_color = resolved_text_color
    table_body_text = resolved_text_color
    table_header_bg = resolved_th_bg
    table_header_text = resolved_th_text
    table_border = resolved_card_border
    btn_primary_text = resolved_btn_text

    bootstrap_roles = [
        ("primary", primary_hex, get_contrast_text(primary_hex, mode=contrast_mode)),
        ("secondary", states_by_index[7]["hex"], states_by_index[7]["card_text"]),
        ("success", states_by_index[1]["hex"], states_by_index[1]["card_text"]),
        ("info", states_by_index[2]["hex"], states_by_index[2]["card_text"]),
        ("warning", states_by_index[3]["hex"], states_by_index[3]["card_text"]),
        ("danger", states_by_index[5]["hex"], states_by_index[5]["card_text"]),
    ]
    bootstrap_vars = [
        {"role": role, "hex": hx, "rgb": _hex_to_rgb_csv(hx), "contrast": c_txt}
        for role, hx, c_txt in bootstrap_roles
    ]

    return {
        "c1": grad_start,
        "c2": grad_end,
        "mood": mood_key,
        "bg_mode": bg_mode,
        "bg_custom": bg_custom,
        "is_dark": is_dark,
        "brutal": bool(m.get("brutal", False)),
        "glow": bool(m.get("glow", False) or m.get("eco", False)),
        "primary_color": primary_hex,
        "accent_fg_color": accent_fg_hex,
        "btn_primary_text_color": btn_primary_text,
        "background_color": page_bg,
        "text_color": text_color,
        "sidebar_bg_color": sidebar_bg,
        "table_header_bg_color": table_header_bg,
        "table_header_text_color": table_header_text,
        "table_body_bg_color": table_body_bg,
        "table_body_text_color": table_body_text,
        "table_border_color": table_border,
        "states": computed_states,
        "states_by_index": states_by_index,
        "bootstrap_vars": bootstrap_vars,
        "active_mode": active_mode,
        "ui_tokens": resolved_ui_tokens,
        "pinned_ui_tokens": sorted(mode_pins.keys()),
        "has_pinned_page_bg": "page_bg" in mode_pins,
        "has_pinned_tab_bg": "tab_active_bg" in mode_pins,
    }


def serialize_export_payload(settings_dict):
    norm = normalize_settings(settings_dict)
    return {
        "version": 2,
        "c1": norm["c1"],
        "c2": norm["c2"],
        "c3": norm["c3"],
        "gradient_use_c3": norm["gradient_use_c3"],
        "gradient_type": norm["gradient_type"],
        "gradient_space": norm["gradient_space"],
        "gradient_hue_mode": norm["gradient_hue_mode"],
        "gradient_angle": norm["gradient_angle"],
        "gradient_radial_shape": norm["gradient_radial_shape"],
        "gradient_mid_pos": norm["gradient_mid_pos"],
        "mood": norm["mood"],
        "bg_mode": norm["bg_mode"],
        "day_bg_mode": norm["day_bg_mode"],
        "bg_custom": norm["bg_custom"],
        "sync_cards_and_charts": norm["sync_cards_and_charts"],
        "state_overrides": norm["state_overrides"],
        "ui_tokens": norm["ui_tokens"],
        "table_header_color": norm["table_header_color"],
        "card_surface": norm["card_surface"],
        "contrast_mode": norm["contrast_mode"],
        "bg_svg_mode": norm["bg_svg_mode"],
        "kpi_sparklines": norm["kpi_sparklines"],
        "kpi_progress_bars": norm["kpi_progress_bars"],
        "kpi_watermarks": norm["kpi_watermarks"],
        "kpi_spotlight": norm["kpi_spotlight"],
        "kpi_click_navigation": norm["kpi_click_navigation"],
        "kpi_url_overrides": norm["kpi_url_overrides"],
        "font_family": norm["font_family"],
        "font_scale": norm["font_scale"],
        "ui_zoom": norm["ui_zoom"],
        "glass_alpha": norm["glass_alpha"],
        "glass_blur": norm["glass_blur"],
        "bg_strength": norm["bg_strength"],
    }


def parse_import_payload(raw_dict):
    if not isinstance(raw_dict, dict):
        raise ValueError("Invalid theme JSON object.")
    return serialize_export_payload(raw_dict)
