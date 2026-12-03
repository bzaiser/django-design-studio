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

CARD_SURFACES = ("auto", "solid", "glass", "tinted", "liquid", "brutal")
BG_SVG_MODES = ("auto", "topography", "grid", "curves", "aura", "brutal_grid", "none")
MENU_LAYOUTS = ("top", "sidebar")
MENU_STYLES = ("auto", "glass", "gradient")
FONT_FAMILIES = ("auto", "sans", "rounded", "serif", "tech", "mono")
FONT_SCALES = ("auto", "compact", "normal", "comfortable")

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
}

DEFAULT_SETTINGS = {
    "c1": "#6610f2",
    "c2": "#0d6efd",
    "mood": "modern",
    "bg_mode": "auto",
    "day_bg_mode": "light",
    "bg_custom": "#ffffff",
    "sync_cards_and_charts": True,
    "state_overrides": {},
    "card_surface": "auto",
    "bg_svg_mode": "auto",
    "kpi_sparklines": True,
    "kpi_progress_bars": True,
    "kpi_watermarks": True,
    "kpi_spotlight": True,
    "kpi_click_navigation": True,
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
    "allow_user_design": False,
    "user_custom_design": False,
}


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


def get_contrast_text(hex_str):
    if not hex_str or not isinstance(hex_str, str):
        return "#ffffff"
    clean = hex_str.strip().lstrip("#")
    if len(clean) == 3:
        clean = "".join(c * 2 for c in clean)
    if len(clean) != 6:
        return "#ffffff"
    try:
        r = int(clean[0:2], 16)
        g = int(clean[2:4], 16)
        b = int(clean[4:6], 16)
    except ValueError:
        return "#ffffff"
    yiq = (r * 299 + g * 587 + b * 114) / 1000.0
    return "#1e293b" if yiq >= 175 else "#ffffff"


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
    data["allow_user_design"] = bool(data.get("allow_user_design", False))
    data["user_custom_design"] = bool(data.get("user_custom_design", False))
    if not isinstance(data["state_overrides"], dict):
        data["state_overrides"] = {}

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
    for bkey in ("sync_cards_and_charts", "kpi_sparklines", "kpi_progress_bars", "kpi_watermarks", "kpi_spotlight", "kpi_click_navigation"):
        data[bkey] = bool(data[bkey])
    return data


def _compute_single_state(st_h, st_side, idx, base1, base2, mood_key, m, is_dark):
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
    card_text = get_contrast_text(hex_val)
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


def compute_theme_palette(c1="#6610f2", c2="#0d6efd", mood_key="modern", bg_mode="auto", bg_custom="#e2e8f0", state_overrides=None, table_header_color=""):
    if mood_key not in MOODS:
        mood_key = "modern"
    m = MOODS[mood_key]
    overrides = state_overrides if isinstance(state_overrides, dict) else {}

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
                "card_text": get_contrast_text(clean_ov),
            }
        else:
            res = _compute_single_state(st["h"], st["side"], idx, base1, base2, mood_key, m, is_dark)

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
        accent_fg_hex = hsl_to_hex(
            primary_hsl["h"],
            0 if mood_key == "grayscale" else max(35, primary_hsl["s"]),
            max(66, primary_hsl["l"]),
        )
    else:
        accent_fg_hex = hsl_to_hex(
            primary_hsl["h"],
            primary_hsl["s"],
            min(44, primary_hsl["l"]),
        )
    btn_primary_text = get_contrast_text(primary_hex)

    text_color = "#f8fafc" if is_dark else "#1e293b"
    sidebar_bg = hsl_to_hex(base1["h"], min(25, m["s"]), 12 if is_dark else 96)
    clean_th = str(table_header_color or "").strip()
    if clean_th.startswith("#") and len(clean_th) in (4, 7):
        table_header_bg = clean_th.upper()
    else:
        table_header_bg = grad_start
    table_header_text = get_contrast_text(table_header_bg)
    table_body_bg = hsl_to_hex(base1["h"], min(18, m["s"]), 11 if is_dark else 99) if bg_mode != "custom" else page_bg
    table_body_text = text_color
    table_border = "#334155" if is_dark else "#dee2e6"

    bootstrap_roles = [
        ("primary", primary_hex, get_contrast_text(primary_hex)),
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
    }


def serialize_export_payload(settings_dict):
    norm = normalize_settings(settings_dict)
    return {
        "version": 1,
        "c1": norm["c1"],
        "c2": norm["c2"],
        "mood": norm["mood"],
        "bg_mode": norm["bg_mode"],
        "day_bg_mode": norm["day_bg_mode"],
        "bg_custom": norm["bg_custom"],
        "sync_cards_and_charts": norm["sync_cards_and_charts"],
        "state_overrides": norm["state_overrides"],
        "card_surface": norm["card_surface"],
        "bg_svg_mode": norm["bg_svg_mode"],
        "kpi_sparklines": norm["kpi_sparklines"],
        "kpi_progress_bars": norm["kpi_progress_bars"],
        "kpi_watermarks": norm["kpi_watermarks"],
        "kpi_spotlight": norm["kpi_spotlight"],
        "kpi_click_navigation": norm["kpi_click_navigation"],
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
