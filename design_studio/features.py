"""Central, non-destructive runtime feature & profile registry across all Baukasten kits.

Stores runtime overrides inside ``design_studio.BrandingProfile.channels_config_json``
(no database migrations, no server restart, no data loss when disabling features).

Resolution order for each feature:
1. Required kit must be active in ``settings.INSTALLED_APPS`` (if specified).
2. Explicit runtime override in ``BrandingProfile.channels_config_json["app_features"]``.
3. App-level ``settings.APP_FEATURES`` (or legacy setting e.g. ``CAL_KIT_ENABLE_PROGRAMS``).
4. Active business profile default (``business`` | ``verein`` | ``kunstverein`` | ``general``).
"""
from __future__ import annotations

from django.apps import apps
from django.conf import settings as django_settings

NPO_PROFILES = frozenset({"verein", "club", "association", "npo", "nonprofit", "kunstverein"})

PROFILE_CHOICES: tuple[tuple[str, str, str], ...] = (
    ("business", "Unternehmen / Shop", "Produkte, Shop, Community & neutrale Sprache ohne Vereinsfunktionen."),
    ("verein", "Verein / NPO", "Programme, öffentliche Termine, News, Vorstand/Personen & Mitgliederbereich."),
    ("kunstverein", "Kultur / Kunstverein", "Vereinsprofil inkl. Künstler- & Mitglieder-Werke-Galerien."),
    ("general", "Allgemein / Neutral", "Neutrale Basis ohne Vereins- oder Shop-Vorgaben."),
)

VALID_PROFILES = frozenset(p[0] for p in PROFILE_CHOICES)

FEATURE_GROUPS: tuple[tuple[str, str, str], ...] = (
    ("calendar", "Kalender, Programme & Termine", "bi-calendar-event"),
    ("website", "Webseite, Inhalte & Medien", "bi-globe2"),
    ("commerce", "Shop & Community", "bi-shop-window"),
    ("org", "Organisation & Mitglieder", "bi-people"),
    ("app", "App-spezifische Funktionen", "bi-sliders"),
)

FEATURE_REGISTRY: tuple[dict, ...] = (
    {
        "key": "programs",
        "label": "Programme, Kurse & Angebots-Vorlagen",
        "description": "Jahresprogramm, Angebots-Vorlagen, Druck-Studio und Programm-Blöcke in Kalender & Webseite.",
        "group": "calendar",
        "kit": "cal_kit",
        "legacy_setting": "CAL_KIT_ENABLE_PROGRAMS",
    },
    {
        "key": "public_events",
        "label": "Öffentliche Termine & Anmeldung",
        "description": "Öffentliche Terminseite (/termine/), Termin-Blöcke und Veranstaltungs-Anmeldung.",
        "group": "calendar",
        "kit": "cal_kit",
    },
    {
        "key": "public_news",
        "label": "Öffentliche News / Blog",
        "description": "News-Übersicht (/news/), News-Archiv, RSS-Feed und News-Feed-Blöcke.",
        "group": "website",
        "kit": "list_kit",
    },
    {
        "key": "public_people",
        "label": "Vorstand, Dozenten & Kontakte öffentlich",
        "description": "Öffentliche Personen-/Team-Blöcke und Personen-Detailseiten (/personen/).",
        "group": "website",
        "kit": "domain_kit",
    },
    {
        "key": "artworks",
        "label": "Mitglieder-Werke & Künstler-Galerie",
        "description": "Werke-Galerie-Blöcke und Künstler-Filter auf der Bilderseite.",
        "group": "website",
        "kit": "list_kit",
    },
    {
        "key": "newsletter",
        "label": "Newsletter & Opt-In-Anmeldung",
        "description": "Newsletter-Verwaltung, Versand und Anmelde-Baustein auf der Webseite.",
        "group": "website",
        "kit": "site_kit",
    },
    {
        "key": "shop",
        "label": "Shop & Produktkatalog",
        "description": "Öffentlicher Shop, Warenkorb und Produktkatalog-Blöcke.",
        "group": "commerce",
        "kit": "commerce_kit",
    },
    {
        "key": "community",
        "label": "Community-Feed & Beiträge",
        "description": "Öffentlicher Community-Feed, Beiträge und Gamification.",
        "group": "commerce",
        "kit": "community_kit",
    },
    {
        "key": "member_area",
        "label": "Mitgliederbereich & Vereins-Sprache",
        "description": "Vereins- und Mitglieder-Hinweise im Profil & Datenschutz-Gate.",
        "group": "org",
        "kit": "auth_kit",
    },
)

PROFILE_FEATURE_DEFAULTS: dict[str, dict[str, bool]] = {
    "verein": {
        "programs": True,
        "public_events": True,
        "public_news": True,
        "public_people": True,
        "artworks": False,
        "newsletter": True,
        "shop": False,
        "community": False,
        "member_area": True,
    },
    "kunstverein": {
        "programs": True,
        "public_events": True,
        "public_news": True,
        "public_people": True,
        "artworks": True,
        "newsletter": True,
        "shop": False,
        "community": False,
        "member_area": True,
    },
    "business": {
        "programs": False,
        "public_events": False,
        "public_news": True,
        "public_people": False,
        "artworks": False,
        "newsletter": True,
        "shop": True,
        "community": True,
        "member_area": False,
    },
    "general": {
        "programs": False,
        "public_events": True,
        "public_news": True,
        "public_people": False,
        "artworks": False,
        "newsletter": True,
        "shop": True,
        "community": True,
        "member_area": False,
    },
}


def _read_branding_channels() -> dict:
    """Safely read BrandingProfile.channels_config_json without failing before migrations."""
    try:
        from .models import BrandingProfile
        raw = BrandingProfile.objects.order_by("pk").values_list("channels_config_json", flat=True).first()
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


def _get_registered_specs() -> list[dict]:
    specs = [dict(s) for s in FEATURE_REGISTRY]
    known = {s["key"] for s in specs}
    extra = getattr(django_settings, "APP_FEATURES_EXTRA", None)
    if isinstance(extra, (list, tuple)):
        for item in extra:
            if not isinstance(item, dict):
                continue
            key = str(item.get("key") or "").strip()
            if not key or key in known:
                continue
            known.add(key)
            specs.append({
                "key": key,
                "label": str(item.get("label") or key),
                "description": str(item.get("description") or ""),
                "group": str(item.get("group") or "app"),
                "kit": str(item.get("kit") or "").strip(),
                "default": bool(item.get("default", True)),
            })
    return specs


def _normalize_profile(raw: str) -> str:
    val = (raw or "").strip().lower()
    if val in ("club", "association", "npo", "nonprofit"):
        return "verein"
    if val in ("shop", "company", "commercial"):
        return "business"
    return val if val in VALID_PROFILES else ""


def get_active_profile() -> str:
    """Return active normalized business profile (DB override > settings > DomainModuleSettings > 'general')."""
    ch = _read_branding_channels()
    db_prof = _normalize_profile(str(ch.get("app_profile") or ""))
    if db_prof:
        return db_prof

    raw_setting = (
        getattr(django_settings, "APP_BUSINESS_PROFILE", "")
        or getattr(django_settings, "DOMAIN_KIT_BUSINESS_PROFILE", "")
        or getattr(django_settings, "CAL_KIT_BUSINESS_PROFILE", "")
        or ""
    )
    set_prof = _normalize_profile(str(raw_setting))
    if set_prof:
        return set_prof

    if apps.is_installed("domain_kit"):
        try:
            from domain_kit.models import DomainModuleSettings
            dom_prof = _normalize_profile(str(getattr(DomainModuleSettings.get_solo(), "business_profile", "") or ""))
            if dom_prof:
                return dom_prof
        except Exception:
            pass
    return "general"


def get_profile_default(key: str, profile: str | None = None, spec: dict | None = None) -> bool:
    prof = _normalize_profile(profile or "") or get_active_profile()
    defaults = PROFILE_FEATURE_DEFAULTS.get(prof, PROFILE_FEATURE_DEFAULTS["general"])
    if key in defaults:
        return bool(defaults[key])
    if spec and "default" in spec:
        return bool(spec["default"])
    return True


def _resolve_single_feature(spec: dict, db_overrides: dict, app_settings_map: dict, profile: str) -> tuple[bool, str, bool]:
    """Return (enabled, source, kit_available)."""
    kit = str(spec.get("kit") or "").strip()
    kit_available = True if not kit else apps.is_installed(kit)
    if not kit_available:
        return False, "kit_missing", False

    key = spec["key"]
    if key in db_overrides and isinstance(db_overrides[key], bool):
        return db_overrides[key], "runtime", True

    if key in app_settings_map:
        return bool(app_settings_map[key]), "settings", True

    legacy = spec.get("legacy_setting")
    if legacy and hasattr(django_settings, legacy):
        return bool(getattr(django_settings, legacy)), "settings", True

    return get_profile_default(key, profile=profile, spec=spec), "profile", True


def feature_enabled(key: str, default: bool = True) -> bool:
    """Return True if feature ``key`` is enabled and its backing kit is installed."""
    specs = {s["key"]: s for s in _get_registered_specs()}
    spec = specs.get(key)
    if not spec:
        app_map = getattr(django_settings, "APP_FEATURES", None)
        ch = _read_branding_channels()
        db_ov = ch.get("app_features") if isinstance(ch.get("app_features"), dict) else {}
        if key in db_ov and isinstance(db_ov[key], bool):
            return db_ov[key]
        if isinstance(app_map, dict) and key in app_map:
            return bool(app_map[key])
        return bool(default)

    ch = _read_branding_channels()
    db_ov = ch.get("app_features") if isinstance(ch.get("app_features"), dict) else {}
    app_map = getattr(django_settings, "APP_FEATURES", None)
    if not isinstance(app_map, dict):
        app_map = {}
    profile = get_active_profile()
    enabled, _src, _kit_ok = _resolve_single_feature(spec, db_ov, app_map, profile)
    return enabled


def get_all_features() -> dict[str, bool]:
    """Return dict {feature_key: bool} for fast template access as ``ds_features``."""
    ch = _read_branding_channels()
    db_ov = ch.get("app_features") if isinstance(ch.get("app_features"), dict) else {}
    app_map = getattr(django_settings, "APP_FEATURES", None)
    if not isinstance(app_map, dict):
        app_map = {}
    profile = get_active_profile()
    out: dict[str, bool] = {}
    for spec in _get_registered_specs():
        enabled, _src, _kit_ok = _resolve_single_feature(spec, db_ov, app_map, profile)
        out[spec["key"]] = enabled
    return out


def get_feature_matrix() -> list[dict]:
    """Return grouped feature metadata list for the admin UI switchboard."""
    ch = _read_branding_channels()
    db_ov = ch.get("app_features") if isinstance(ch.get("app_features"), dict) else {}
    app_map = getattr(django_settings, "APP_FEATURES", None)
    if not isinstance(app_map, dict):
        app_map = {}
    profile = get_active_profile()

    by_group: dict[str, list[dict]] = {}
    for spec in _get_registered_specs():
        enabled, source, kit_ok = _resolve_single_feature(spec, db_ov, app_map, profile)
        grp = spec.get("group") or "app"
        by_group.setdefault(grp, []).append({
            "key": spec["key"],
            "label": spec["label"],
            "description": spec.get("description") or "",
            "kit": spec.get("kit") or "",
            "kit_available": kit_ok,
            "enabled": enabled,
            "source": source,
        })

    grouped: list[dict] = []
    for gkey, glabel, gicon in FEATURE_GROUPS:
        items = by_group.get(gkey) or []
        if items:
            grouped.append({
                "key": gkey,
                "label": glabel,
                "icon": gicon,
                "items": items,
            })
    return grouped


def save_feature_overrides(
    *,
    profile: str | None = None,
    toggles: dict[str, bool] | None = None,
    apply_profile_defaults: bool = False,
) -> dict:
    """Persist runtime profile & feature toggles into BrandingProfile.channels_config_json."""
    from .models import BrandingProfile

    bp = BrandingProfile.get_solo()
    ch = dict(bp.channels_config_json) if isinstance(bp.channels_config_json, dict) else {}

    clean_prof = _normalize_profile(profile or "")
    if clean_prof:
        ch["app_profile"] = clean_prof
    active_prof = clean_prof or get_active_profile()

    specs = _get_registered_specs()
    valid_keys = {s["key"] for s in specs}

    if apply_profile_defaults:
        new_ov: dict[str, bool] = {}
        for spec in specs:
            kit = str(spec.get("kit") or "").strip()
            if not kit or apps.is_installed(kit):
                new_ov[spec["key"]] = get_profile_default(spec["key"], profile=active_prof, spec=spec)
        ch["app_features"] = new_ov
    elif toggles is not None:
        current_ov = dict(ch.get("app_features")) if isinstance(ch.get("app_features"), dict) else {}
        for key, val in toggles.items():
            if key in valid_keys:
                current_ov[key] = bool(val)
        ch["app_features"] = current_ov

    bp.channels_config_json = ch
    bp.save(update_fields=["channels_config_json", "updated_at"])
    return {"profile": active_prof, "features": get_all_features()}


def get_features_editor_context() -> dict:
    """Context dict for embedding ``design_studio/partials/features_content.html``."""
    return {
        "ds_feature_profiles": PROFILE_CHOICES,
        "ds_active_profile": get_active_profile(),
        "ds_feature_groups": get_feature_matrix(),
    }
