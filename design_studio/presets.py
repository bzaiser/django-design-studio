"""Helpers for custom 1-Klick theme presets (DB + file-based starter presets)."""

from __future__ import annotations

import json
import re
from pathlib import Path

from django.conf import settings as django_settings
from django.utils.text import slugify

from .engine import APP_PRESETS, DEFAULT_SETTINGS, build_gradient_css, normalize_settings

# App-specific identity / menu keys that should NOT overwrite another app's navigation/brand
EXCLUDED_PRESET_KEYS = frozenset({
    "brand_title",
    "brand_icon",
    "menu_config",
    "kpi_url_overrides",
    "dashboard_layouts",
    "user_custom_design",
    "user_menu_layout",
    "user_night_bg",
    "allow_user_design",
})


def _safe_slug(value: str, fallback: str = "vorlage") -> str:
    raw = slugify(str(value or "").strip())
    raw = re.sub(r"[^a-z0-9_-]", "", raw)[:120]
    return raw or fallback


def get_starter_presets_dir(subdir: str = "themes") -> Path | None:
    """Return writable starter-django-nas/template/presets/<subdir> path if available (local dev or explicit setting)."""
    configured = str(getattr(django_settings, "STARTER_PRESETS_DIR", "") or "").strip()
    if configured:
        base = Path(configured)
        if base.exists() or base.parent.exists():
            return base / subdir
        return None
    if getattr(django_settings, "DEBUG", False):
        base_dir = getattr(django_settings, "BASE_DIR", None)
        if base_dir:
            candidate = Path(base_dir).resolve().parent / "starter-django-nas" / "template" / "presets"
            if candidate.parent.is_dir():
                return candidate / subdir
    return None


def get_app_presets_dir(subdir: str = "themes") -> Path | None:
    base_dir = getattr(django_settings, "BASE_DIR", None)
    if not base_dir:
        return None
    return Path(base_dir).resolve() / "presets" / subdir


def extract_preset_config(ts_dict: dict) -> dict:
    """Extract normalized visual design settings suitable for 1:1 preset storage."""
    norm = normalize_settings(ts_dict or {})
    return {k: v for k, v in norm.items() if k not in EXCLUDED_PRESET_KEYS}


def _load_file_presets() -> list[dict]:
    """Load JSON presets from BASE_DIR/presets/themes/*.json (and dev starter dir if present)."""
    results = []
    seen_slugs = set()
    dirs = []
    app_dir = get_app_presets_dir("themes")
    if app_dir and app_dir.is_dir():
        dirs.append((app_dir, False))
    starter_dir = get_starter_presets_dir("themes")
    if starter_dir and starter_dir.is_dir() and (not app_dir or starter_dir.resolve() != app_dir.resolve()):
        dirs.append((starter_dir, True))

    for directory, is_starter_dir in dirs:
        for fp in sorted(directory.glob("*.json")):
            try:
                raw = json.loads(fp.read_text(encoding="utf-8"))
                if not isinstance(raw, dict):
                    continue
                cfg = raw.get("config") if isinstance(raw.get("config"), dict) else raw.get("settings")
                if not isinstance(cfg, dict):
                    continue
                slug = _safe_slug(raw.get("slug") or fp.stem, fp.stem)
                if slug in seen_slugs:
                    continue
                seen_slugs.add(slug)
                norm = normalize_settings(cfg)
                results.append({
                    "key": f"file:{slug}",
                    "slug": slug,
                    "label": str(raw.get("name") or raw.get("label") or slug).strip(),
                    "description": str(raw.get("description") or "").strip(),
                    "source": "file",
                    "is_starter": is_starter_dir or True,
                    "deletable": is_starter_dir,
                    "file_path": str(fp),
                    "c1": norm.get("c1", "#6610f2"),
                    "c2": norm.get("c2", "#0d6efd"),
                    "gradient_css": norm.get("gradient_css") or build_gradient_css(norm),
                    "mood": norm.get("mood", "modern"),
                    "bg_mode": norm.get("bg_mode", "auto"),
                    "card_surface": norm.get("card_surface", "auto"),
                    "config": extract_preset_config(norm),
                })
            except Exception:
                continue
    return results


def list_all_theme_presets() -> dict:
    """Return structured presets: {'custom': [...], 'file': [...], 'builtin': [...], 'all': [...]}."""
    custom_list = []
    custom_slugs = set()
    try:
        from .models import CustomThemePreset
        for p in CustomThemePreset.objects.all():
            norm = normalize_settings(p.config_json or {})
            custom_slugs.add(p.slug)
            custom_list.append({
                "key": f"custom:{p.slug}",
                "slug": p.slug,
                "label": p.name,
                "description": p.description or "",
                "source": "custom",
                "deletable": True,
                "c1": norm.get("c1", "#6610f2"),
                "c2": norm.get("c2", "#0d6efd"),
                "gradient_css": norm.get("gradient_css") or build_gradient_css(norm),
                "mood": norm.get("mood", "modern"),
                "bg_mode": norm.get("bg_mode", "auto"),
                "card_surface": norm.get("card_surface", "auto"),
                "config": extract_preset_config(norm),
            })
    except Exception:
        pass

    file_list = [fp for fp in _load_file_presets() if fp["slug"] not in custom_slugs]
    builtin_list = [
        {
            "key": k,
            "slug": k,
            "source": "builtin",
            "deletable": False,
            "gradient_css": build_gradient_css({"c1": v["c1"], "c2": v["c2"], "gradient_use_c3": False}),
            **v,
        }
        for k, v in APP_PRESETS.items()
    ]
    return {
        "custom": custom_list,
        "file": file_list,
        "builtin": builtin_list,
        "all": custom_list + file_list + builtin_list,
    }


def resolve_theme_preset(preset_key: str) -> dict | None:
    """Resolve a preset by key ('custom:<slug>', 'file:<slug>', builtin key, or bare slug)."""
    key = str(preset_key or "").strip()
    if not key:
        return None
    grouped = list_all_theme_presets()
    for item in grouped["all"]:
        if item["key"] == key:
            return item
    # Fallback: match bare slug (useful for DEFAULT_THEME_PRESET in .env)
    for item in grouped["all"]:
        if item["slug"] == key:
            return item
    return None


def apply_theme_preset(
    prev_settings: dict,
    preset_key: str,
    *,
    reset_pinned_tokens: bool = False,
    is_admin: bool = True,
) -> tuple[dict | None, str | None]:
    """Apply builtin, custom, or file preset onto prev_settings.

    Lock behavior:
    - reset_pinned_tokens=False: keeps prev_settings' ui_tokens and state_overrides intact.
    - reset_pinned_tokens=True: applies preset's saved ui_tokens/state_overrides (or resets for builtin).
    """
    preset = resolve_theme_preset(preset_key)
    if not preset:
        return None, None

    prev = normalize_settings(prev_settings or {})
    source = preset["source"]

    if source == "builtin":
        p = APP_PRESETS[preset["key"]]
        if not is_admin:
            merged = {
                **prev,
                "c1": p["c1"],
                "c2": p["c2"],
                "gradient_use_c3": False,
                "gradient_type": "linear",
                "gradient_space": "oklch",
                "gradient_hue_mode": "shorter",
                "gradient_angle": 135,
                "gradient_radial_shape": "circle at center",
                "gradient_mid_pos": 50,
                "mood": p["mood"],
                "bg_mode": p["bg_mode"],
                "day_bg_mode": p["bg_mode"] if p["bg_mode"] != "dark" else prev.get("day_bg_mode", "light"),
                "card_surface": p["card_surface"],
                "bg_svg_mode": p["bg_svg_mode"],
                "user_custom_design": True,
            }
        else:
            merged = {
                **prev,
                "c1": p["c1"],
                "c2": p["c2"],
                "gradient_use_c3": False,
                "gradient_type": "linear",
                "gradient_space": "oklch",
                "gradient_hue_mode": "shorter",
                "gradient_angle": 135,
                "gradient_radial_shape": "circle at center",
                "gradient_mid_pos": 50,
                "mood": p["mood"],
                "bg_mode": p["bg_mode"],
                "day_bg_mode": p["bg_mode"] if p["bg_mode"] != "dark" else prev.get("day_bg_mode", "light"),
                "card_surface": p["card_surface"],
                "bg_svg_mode": p["bg_svg_mode"],
                "font_family": p.get("font_family", prev.get("font_family", "auto")),
                "font_scale": p.get("font_scale", prev.get("font_scale", "normal")),
                "contrast_mode": p.get("contrast_mode", prev.get("contrast_mode", "balanced")),
                "ui_zoom": p.get("ui_zoom", prev.get("ui_zoom", 100)),
                "glass_alpha": p.get("glass_alpha", prev.get("glass_alpha", 32)),
                "glass_blur": p.get("glass_blur", prev.get("glass_blur", 14)),
                "bg_strength": p.get("bg_strength", prev.get("bg_strength", 65)),
                "sync_cards_and_charts": True,
                "ui_tokens": {"light": {}, "dark": {}} if reset_pinned_tokens else prev.get("ui_tokens", {"light": {}, "dark": {}}),
                "state_overrides": {} if reset_pinned_tokens else prev.get("state_overrides", {}),
            }
        return normalize_settings(merged), preset["label"]

    # Custom or File preset: full 1:1 visual restore
    cfg = extract_preset_config(preset.get("config") or {})
    merged = {**prev}
    for k, v in cfg.items():
        if k in EXCLUDED_PRESET_KEYS:
            continue
        if k in ("ui_tokens", "state_overrides"):
            continue
        merged[k] = v

    if reset_pinned_tokens:
        merged["ui_tokens"] = cfg.get("ui_tokens", {"light": {}, "dark": {}})
        merged["state_overrides"] = cfg.get("state_overrides", {})
    else:
        merged["ui_tokens"] = prev.get("ui_tokens", {"light": {}, "dark": {}})
        merged["state_overrides"] = prev.get("state_overrides", {})

    if not is_admin:
        merged["user_custom_design"] = True

    return normalize_settings(merged), preset["label"]


def save_theme_preset_to_starter(slug: str, name: str, description: str, config_dict: dict) -> Path | None:
    """Write preset JSON into starter-django-nas/template/presets/themes/<slug>.json if available."""
    starter_dir = get_starter_presets_dir("themes")
    if starter_dir is None:
        return None
    starter_dir.mkdir(parents=True, exist_ok=True)
    safe = _safe_slug(slug)
    payload = {
        "schema": "design_studio.theme_preset.v1",
        "name": name,
        "slug": safe,
        "description": description or "",
        "config": extract_preset_config(config_dict),
    }
    target = starter_dir / f"{safe}.json"
    target.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return target


def delete_theme_preset_file_in_starter(slug: str) -> bool:
    starter_dir = get_starter_presets_dir("themes")
    if starter_dir is None:
        return False
    target = starter_dir / f"{_safe_slug(slug)}.json"
    if target.is_file():
        target.unlink()
        return True
    return False


def serialize_theme_preset(name: str, slug: str, description: str, config_dict: dict) -> str:
    payload = {
        "schema": "design_studio.theme_preset.v1",
        "name": name,
        "slug": _safe_slug(slug or name),
        "description": description or "",
        "config": extract_preset_config(config_dict),
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def parse_theme_preset_json(raw_text: str) -> tuple[dict | None, str | None]:
    try:
        data = json.loads(raw_text)
    except Exception:
        return None, "Ungültiges JSON-Format."
    if not isinstance(data, dict):
        return None, "JSON muss ein Objekt sein."
    cfg = data.get("config") if isinstance(data.get("config"), dict) else data.get("settings")
    if not isinstance(cfg, dict):
        return None, "Keine gültige Design-Konfiguration ('config' oder 'settings') gefunden."
    name = str(data.get("name") or data.get("label") or "").strip()[:120]
    if not name:
        return None, "Kein Vorlagen-Name ('name') im JSON enthalten."
    slug = _safe_slug(data.get("slug") or name)
    desc = str(data.get("description") or "").strip()[:240]
    return {
        "name": name,
        "slug": slug,
        "description": desc,
        "config": extract_preset_config(cfg),
    }, None
