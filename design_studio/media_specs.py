"""Central Media & Image Format Standards for Design Studio and all Baukasten kits.

Single Source of Truth for image categories, orientations, aspect ratios, pixel
dimensions, card tier mappings, and WebP encoding parameters.
"""
from __future__ import annotations

WEBP_QUALITY = 82
WEBP_METHOD = 6
MAX_UPLOAD_BYTES = 20 * 1024 * 1024  # 20 MB raw upload limit before processing
ALLOWED_INPUT_FORMATS = ("JPEG", "MPO", "PNG", "WEBP", "GIF", "HEIF", "AVIF", "BMP", "TIFF")
ALLOWED_INPUT_EXTENSIONS = ("jpg", "jpeg", "mpo", "png", "webp", "gif", "heic", "heif", "hif", "avif", "bmp", "tif", "tiff")
ALLOWED_ACCEPT_ATTR = (
    "image/jpeg,image/png,image/webp,image/gif,image/heic,image/heif,image/avif,image/bmp,image/tiff,"
    ".jpg,.jpeg,.mpo,.png,.webp,.gif,.heic,.heif,.hif,.avif,.bmp,.tif,.tiff"
)
ALLOWED_FORMATS_LABEL = "JPG, PNG, WebP, HEIC/HEIF/HIF, AVIF, GIF, BMP, TIFF"

ORIENTATIONS = (
    ("landscape", "Landscape (Querformat)"),
    ("portrait", "Portrait (Hochformat)"),
    ("square", "Quadratisch (1:1)"),
)
ORIENTATION_KEYS = tuple(k for k, _ in ORIENTATIONS)

CARD_SIZE_TO_TIER: dict[str, str] = {
    "xs": "sm",
    "s": "sm",
    "sm": "sm",
    "m": "md",
    "md": "md",
    "l": "md",
    "lg": "lg",
    "xl": "lg",
    "full": "lg",
}

CARD_DISPLAY_SIZES: list[dict] = [
    {"key": "xs", "label": "XS", "tier": "sm", "width": 400, "desc": "Kompakte Listen & Mini-Karten"},
    {"key": "s", "label": "S", "tier": "sm", "width": 400, "desc": "Kleine Kacheln & 4-spaltige Grids"},
    {"key": "m", "label": "M", "tier": "md", "width": 800, "desc": "Standard-News & Termin-Cards (3-spaltig)"},
    {"key": "l", "label": "L", "tier": "md", "width": 800, "desc": "Große 2-spaltige Cards & Karussells"},
    {"key": "xl", "label": "XL", "tier": "lg", "width": 1200, "desc": "Feature-Cards & Vollbreiten-Teaser"},
]

CARD_TIER_ORDER = ("sm", "md", "lg")

MEDIA_PRESETS: dict[str, dict] = {
    "page_bg": {
        "key": "page_bg",
        "label": "Seitenhintergrund",
        "icon": "bi-image-alt",
        "description": "Vollflächige Seiten- und Block-Hintergründe mit automatischem Mobile-Wechsel (< 768 px).",
        "art_direction": True,
        "fetch_priority": "auto",
        "orientations": {
            "landscape": {"width": 2560, "height": 1440, "ratio": "16:9", "label": "Landscape (16:9)"},
            "portrait": {"width": 1080, "height": 1920, "ratio": "9:16", "label": "Portrait (9:16)"},
            "square": {"width": 1440, "height": 1440, "ratio": "1:1", "label": "Quadratisch (1:1)"},
        },
    },
    "hero": {
        "key": "hero",
        "label": "Hero",
        "icon": "bi-window-desktop",
        "description": "Startseiten- und Bereichs-Kopfbilder (LCP-kritisch: fetchpriority=\"high\", Art Direction < 768 px).",
        "art_direction": True,
        "fetch_priority": "high",
        "orientations": {
            "landscape": {"width": 1920, "height": 1080, "ratio": "16:9", "label": "Landscape (16:9)"},
            "portrait": {"width": 1080, "height": 1350, "ratio": "4:5", "label": "Portrait (4:5)"},
            "square": {"width": 1200, "height": 1200, "ratio": "1:1", "label": "Quadratisch (1:1)"},
        },
    },
    "banner": {
        "key": "banner",
        "label": "Banner",
        "icon": "bi-aspect-ratio",
        "description": "Schmale Ankündigungs-, Aktions- und Trenn-Banner mit Mobile-Art-Direction (< 768 px).",
        "art_direction": True,
        "fetch_priority": "auto",
        "orientations": {
            "landscape": {"width": 1920, "height": 600, "ratio": "16:5", "label": "Landscape (16:5)"},
            "portrait": {"width": 800, "height": 1200, "ratio": "2:3", "label": "Portrait (2:3)"},
            "square": {"width": 1080, "height": 1080, "ratio": "1:1", "label": "Quadratisch (1:1)"},
        },
    },
    "cards": {
        "key": "cards",
        "label": "Cards (News & Termine)",
        "icon": "bi-grid-1x2",
        "description": "5 Darstellungsgrößen (XS–XL) abgebildet auf 3 automatisch erzeugte WebP-Stufen (sm/md/lg) für srcset.",
        "art_direction": False,
        "fetch_priority": "auto",
        "multi_tier": True,
        "tiers": {
            "sm": {
                "width": 400,
                "sizes": ["xs", "s"],
                "orientations": {
                    "landscape": {"width": 400, "height": 267, "ratio": "3:2", "label": "Landscape (3:2)"},
                    "portrait": {"width": 400, "height": 500, "ratio": "4:5", "label": "Portrait (4:5)"},
                    "square": {"width": 400, "height": 400, "ratio": "1:1", "label": "Quadratisch (1:1)"},
                },
            },
            "md": {
                "width": 800,
                "sizes": ["m", "l"],
                "orientations": {
                    "landscape": {"width": 800, "height": 533, "ratio": "3:2", "label": "Landscape (3:2)"},
                    "portrait": {"width": 800, "height": 1000, "ratio": "4:5", "label": "Portrait (4:5)"},
                    "square": {"width": 800, "height": 800, "ratio": "1:1", "label": "Quadratisch (1:1)"},
                },
            },
            "lg": {
                "width": 1200,
                "sizes": ["xl"],
                "orientations": {
                    "landscape": {"width": 1200, "height": 800, "ratio": "3:2", "label": "Landscape (3:2)"},
                    "portrait": {"width": 1200, "height": 1500, "ratio": "4:5", "label": "Portrait (4:5)"},
                    "square": {"width": 1200, "height": 1200, "ratio": "1:1", "label": "Quadratisch (1:1)"},
                },
            },
        },
        "orientations": {
            "landscape": {"width": 1200, "height": 800, "ratio": "3:2", "label": "Landscape (3:2)"},
            "portrait": {"width": 1200, "height": 1500, "ratio": "4:5", "label": "Portrait (4:5)"},
            "square": {"width": 1200, "height": 1200, "ratio": "1:1", "label": "Quadratisch (1:1)"},
        },
    },
    "gallery": {
        "key": "gallery",
        "label": "Bildergalerie",
        "icon": "bi-images",
        "description": "Einheitliches 600×600 Thumbnail (1:1) im Raster plus hochauflösende Lightbox-Großansicht.",
        "art_direction": False,
        "fetch_priority": "auto",
        "thumb": {"width": 600, "height": 600, "ratio": "1:1", "label": "Thumbnail (1:1)"},
        "orientations": {
            "landscape": {"width": 1920, "height": 1280, "ratio": "3:2", "label": "Lightbox Landscape (3:2)"},
            "portrait": {"width": 1280, "height": 1920, "ratio": "2:3", "label": "Lightbox Portrait (2:3)"},
            "square": {"width": 1600, "height": 1600, "ratio": "1:1", "label": "Lightbox Quadratisch (1:1)"},
        },
    },
    "profile": {
        "key": "profile",
        "label": "Benutzerprofil",
        "icon": "bi-person-bounding-box",
        "description": "Avatar (rund maskierbar), Profil-Cover und Team-/Autorenkarten.",
        "art_direction": False,
        "fetch_priority": "auto",
        "orientations": {
            "square": {"width": 512, "height": 512, "ratio": "1:1", "label": "Avatar (1:1, rund maskierbar)"},
            "landscape": {"width": 1500, "height": 500, "ratio": "3:1", "label": "Cover (3:1)"},
            "portrait": {"width": 600, "height": 800, "ratio": "3:4", "label": "Team-/Autorenkarte (3:4)"},
        },
    },
    "social": {
        "key": "social",
        "label": "Social Media",
        "icon": "bi-share",
        "description": "Open-Graph-Vorschaubilder, Story/Reel-Formate und quadratische Feed-Grafiken.",
        "art_direction": False,
        "fetch_priority": "auto",
        "orientations": {
            "landscape": {"width": 1200, "height": 630, "ratio": "1.91:1", "label": "Open Graph (1.91:1)"},
            "portrait": {"width": 1080, "height": 1920, "ratio": "9:16", "label": "Story / Reel (9:16)"},
            "square": {"width": 1080, "height": 1080, "ratio": "1:1", "label": "Feed (1:1)"},
        },
    },
}

MEDIA_CATEGORY_CHOICES = tuple((k, v["label"]) for k, v in MEDIA_PRESETS.items())


def normalize_category(category: str | None) -> str:
    key = (category or "cards").strip().lower()
    return key if key in MEDIA_PRESETS else "cards"


def normalize_orientation(orientation: str | None) -> str:
    key = (orientation or "landscape").strip().lower()
    return key if key in ORIENTATION_KEYS else "landscape"


def resolve_card_tier(size: str | None) -> str:
    return CARD_SIZE_TO_TIER.get((size or "m").strip().lower(), "md")


def get_preset_spec(category: str, orientation: str, tier: str | None = None) -> dict:
    """Return target spec dict {width, height, ratio, label} for (category, orientation, tier)."""
    cat = normalize_category(category)
    ori = normalize_orientation(orientation)
    preset = MEDIA_PRESETS[cat]
    if cat == "cards":
        t = resolve_card_tier(tier or "lg")
        return dict(preset["tiers"][t]["orientations"][ori])
    if cat == "gallery" and tier == "thumb":
        return dict(preset["thumb"])
    return dict(preset["orientations"][ori])


def get_presets_for_ui() -> list[dict]:
    """Return structured list of all presets for Designer-Kit live visualization & JS tokens."""
    items = []
    for cat_key, preset in MEDIA_PRESETS.items():
        ori_list = []
        for ori_key in ("landscape", "portrait", "square"):
            spec = preset["orientations"][ori_key]
            ori_list.append({
                "key": ori_key,
                "label": spec["label"],
                "width": spec["width"],
                "height": spec["height"],
                "ratio": spec["ratio"],
                "css_ratio": f"{spec['width']} / {spec['height']}",
            })
        entry = {
            "key": cat_key,
            "label": preset["label"],
            "icon": preset["icon"],
            "description": preset["description"],
            "art_direction": bool(preset.get("art_direction")),
            "fetch_priority": preset.get("fetch_priority", "auto"),
            "multi_tier": bool(preset.get("multi_tier")),
            "orientations": ori_list,
        }
        if "thumb" in preset:
            entry["thumb"] = dict(preset["thumb"])
        if "tiers" in preset:
            tier_rows = []
            for tkey in CARD_TIER_ORDER:
                tdata = preset["tiers"][tkey]
                tier_rows.append({
                    "key": tkey,
                    "width": tdata["width"],
                    "sizes": [s.upper() for s in tdata["sizes"]],
                    "landscape": tdata["orientations"]["landscape"],
                    "portrait": tdata["orientations"]["portrait"],
                    "square": tdata["orientations"]["square"],
                })
            entry["tiers"] = tier_rows
        items.append(entry)
    return items
