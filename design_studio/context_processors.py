import hashlib
import json
from pathlib import Path

from django.conf import settings as django_settings


def _compute_asset_version() -> str:
    base = Path(__file__).resolve().parent / "static" / "design_studio"
    h = hashlib.sha256()
    for rel in ("css/design-studio.css", "js/design-studio.js", "js/doc-viewer.js", "js/studio-workbench.js", "js/dashboard-customizer.js"):
        fp = base / rel
        if fp.is_file():
            h.update(fp.read_bytes())
    return h.hexdigest()[:10]


_DS_ASSET_VERSION = _compute_asset_version()

from .bg_media import get_user_genre_bg_map
from .engine import APP_PRESETS, DEFAULT_SETTINGS, UI_TOKEN_GROUPS, compute_theme_palette, normalize_settings
from .genres import GENRE_CHOICES, GENRE_DEFINITIONS, resolve_request_genre
from .menu import compute_system_hub_state, resolve_user_menu
from .presets import apply_theme_preset, get_starter_presets_dir, list_all_theme_presets
from .storage import get_storage_adapter


def _resolve_site_admin_theme(adapter, default_norm):
    try:
        from django.contrib.auth import get_user_model

        staff_users = list(
            get_user_model()
            .objects.filter(is_staff=True, is_active=True)
            .order_by("-is_superuser", "-last_login", "id")[:10]
        )
        for su in staff_users:
            su_ts = adapter.get_settings(su)
            if su_ts != default_norm:
                return su, su_ts
        if staff_users:
            return staff_users[0], adapter.get_settings(staff_users[0])
    except Exception:
        pass
    return None, default_norm


def theme_context(request):
    user = getattr(request, "user", None)
    real_user = getattr(request, "_ds_real_user", user)
    preview_role = str(getattr(request, "_ds_preview_role", "") or "").strip()
    is_auth = bool(user and getattr(user, "is_authenticated", False))
    is_real_admin = bool(
        real_user
        and getattr(real_user, "is_authenticated", False)
        and (getattr(real_user, "is_superuser", False) or getattr(real_user, "is_staff", False))
    )
    adapter = get_storage_adapter()
    default_norm = normalize_settings(DEFAULT_SETTINGS)
    if is_auth:
        ts = adapter.get_settings(real_user if preview_role else user)
    else:
        ts = dict(default_norm)
    user_own_ts = ts

    site_user = None
    site_ts = default_norm
    is_admin_user = bool(getattr(user, "is_superuser", False) or getattr(user, "is_staff", False))
    if not is_admin_user:
        site_user, site_ts = _resolve_site_admin_theme(adapter, default_norm)
        allow_user_design = bool(site_ts.get("allow_user_design", False))
        if not allow_user_design or not ts.get("user_custom_design", False):
            merged_ts = dict(site_ts)
            if ts.get("user_menu_layout") in ("top", "sidebar"):
                merged_ts["menu_layout"] = ts["user_menu_layout"]
            if ts.get("user_night_bg") in ("auto", "light", "dark", "custom"):
                merged_ts["bg_mode"] = ts["user_night_bg"]
            ts = merged_ts
        else:
            ts = dict(ts)
            ts["allow_user_design"] = True
            for shared_key in ("brand_title", "brand_icon", "menu_config", "menu_overflow_mode", "menu_sticky_mode", "menu_user_style", "menu_style"):
                if site_ts.get(shared_key):
                    ts[shared_key] = site_ts[shared_key]
    elif not getattr(user, "is_superuser", False):
        site_user, site_ts = _resolve_site_admin_theme(adapter, default_norm)
        if ts == default_norm:
            ts = dict(site_ts)
        else:
            ts = dict(ts)
            for shared_key in ("brand_title", "brand_icon", "default_genre", "menu_config"):
                if not ts.get(shared_key) and site_ts.get(shared_key):
                    ts[shared_key] = site_ts[shared_key]

    if not ts.get("brand_title"):
        try:
            from django.apps import apps
            if apps.is_installed("site_kit"):
                from site_kit.models import SiteConfig
                sname = (SiteConfig.get_solo().site_name or "").strip()
                if sname and sname not in ("Mein Verein", "Meine Organisation"):
                    ts = {**ts, "brand_title": sname}
        except Exception:
            pass

    default_preset_env = str(getattr(django_settings, "DEFAULT_THEME_PRESET", "") or "").strip()
    if default_preset_env and ts == default_norm:
        applied_default, _lbl = apply_theme_preset(ts, default_preset_env, reset_pinned_tokens=True, is_admin=True)
        if applied_default is not None:
            ts = applied_default

    ds_website_theme = {"locked": False, "summary": ""}
    website_bg_override = ""
    ds_demo_switcher_enabled = False
    ds_demo_active_preset = ""
    ds_demo_active_bg_mode = ""
    try:
        from django.apps import apps
        if apps.is_installed("site_kit"):
            from site_kit.models import SiteConfig
            sc_obj = SiteConfig.get_solo()
            ds_demo_switcher_enabled = bool(getattr(sc_obj, "enable_demo_design_switcher", False))
            wt_locked = bool(getattr(sc_obj, "website_theme_locked", False))
            wt_json = getattr(sc_obj, "website_theme_json", None) or {}
            if wt_locked and isinstance(wt_json, dict) and wt_json:
                ds_website_theme = {
                    "locked": True,
                    "summary": f"{wt_json.get('mood', 'modern')} · {wt_json.get('c1', '')}",
                }
                if getattr(request, "_ds_is_public_website", False):
                    ts = normalize_settings(wt_json)
                    website_bg_override = (wt_json.get("custom_bg_photo_url") or "").strip()
    except Exception:
        pass

    if ds_demo_switcher_enabled and getattr(request, "_ds_is_public_website", False):
        sess_preset = (request.session.get("ds_demo_preset") or "").strip() if hasattr(request, "session") else ""
        sess_bg = (request.session.get("ds_demo_bg_mode") or "").strip() if hasattr(request, "session") else ""
        if sess_preset:
            demo_ts, _lbl = apply_theme_preset(ts, sess_preset, reset_pinned_tokens=True, is_admin=True)
            if demo_ts is not None:
                ts = demo_ts
                ds_demo_active_preset = sess_preset
        if sess_bg in ("light", "dark", "auto"):
            ts = normalize_settings({**ts, "bg_mode": sess_bg})
            ds_demo_active_bg_mode = sess_bg

    palette = compute_theme_palette(
        c1=ts["c1"],
        c2=ts["c2"],
        mood_key=ts["mood"],
        bg_mode=ts["bg_mode"],
        bg_custom=ts["bg_custom"],
        state_overrides=ts.get("state_overrides"),
        table_header_color=ts.get("table_header_color", ""),
        ui_tokens=ts.get("ui_tokens"),
        contrast_mode=ts.get("contrast_mode", "balanced"),
    )
    user_menu = resolve_user_menu(user, saved_menu_config=ts.get("menu_config"))
    system_items, system_active, system_entry_url = compute_system_hub_state(request, user_menu["system_items"])
    active_genre = resolve_request_genre(request, user_menu["all_items"], default_genre=ts.get("default_genre", ""))
    custom_genre_bgs = get_user_genre_bg_map(user) if is_auth else {}
    if not custom_genre_bgs and site_user is not None:
        custom_genre_bgs = get_user_genre_bg_map(site_user)
    if active_genre and active_genre.get("key") in custom_genre_bgs:
        active_genre = {**active_genre, "custom_photo_url": custom_genre_bgs[active_genre["key"]]}
    if website_bg_override:
        ds_bg_photo_url = website_bg_override
        if active_genre:
            active_genre = {**active_genre, "custom_photo_url": website_bg_override}
    elif active_genre:
        ds_bg_photo_url = active_genre.get("custom_photo_url") or (active_genre.get("photo_url") if ts.get("genre_photos_enabled") else "")
    else:
        ds_bg_photo_url = custom_genre_bgs.get("standard", "")

    web_menu_ctx = {}
    if is_auth:
        try:
            from django.apps import apps
            if apps.is_installed("site_kit"):
                from site_kit.views import get_web_menu_studio_context
                web_menu_ctx = get_web_menu_studio_context()
        except Exception:
            web_menu_ctx = {}

    from .branding import get_branding_context
    from .features import get_all_features
    from .permissions import get_business_profile, is_npo_profile

    is_public_website = bool(getattr(request, "_ds_is_public_website", False))

    presets_grouped = list_all_theme_presets()
    if (is_admin_user or is_real_admin) and site_user is None:
        site_user, site_ts = _resolve_site_admin_theme(adapter, default_norm)
    site_dash_layouts = site_ts.get("dashboard_layouts") if isinstance(site_ts.get("dashboard_layouts"), dict) else {}
    role_dash_layouts = site_ts.get("dashboard_role_layouts") if isinstance(site_ts.get("dashboard_role_layouts"), dict) else {}
    merged_dash_layouts = {}
    if site_dash_layouts:
        merged_dash_layouts.update(site_dash_layouts)
    if is_auth and preview_role and is_real_admin:
        rl = role_dash_layouts.get(preview_role)
        if isinstance(rl, dict):
            merged_dash_layouts.update(rl)
    else:
        if is_auth and role_dash_layouts and not is_admin_user:
            try:
                for gname in user.groups.order_by("name").values_list("name", flat=True):
                    rl = role_dash_layouts.get(gname)
                    if isinstance(rl, dict):
                        merged_dash_layouts.update(rl)
            except Exception:
                pass
        if is_auth and isinstance(user_own_ts.get("dashboard_layouts"), dict):
            merged_dash_layouts.update(user_own_ts["dashboard_layouts"])
    ds_dashboard_roles = []
    if is_auth and is_real_admin:
        try:
            from django.contrib.auth.models import Group
            ds_dashboard_roles = list(Group.objects.order_by("name").values_list("name", flat=True))
        except Exception:
            ds_dashboard_roles = []
    return {
        **web_menu_ctx,
        "theme_studio": ts,
        "ds_is_real_admin": is_real_admin,
        "ds_preview_role": preview_role if is_real_admin else "",
        "ds_dashboard_layouts_json": json.dumps(merged_dash_layouts) if is_auth else "{}",
        "ds_dashboard_site_layouts_json": json.dumps(site_dash_layouts) if (is_auth and is_real_admin) else "{}",
        "ds_dashboard_role_layouts_json": json.dumps(role_dash_layouts) if (is_auth and is_real_admin) else "{}",
        "ds_dashboard_roles": ds_dashboard_roles,
        "ds_branding": get_branding_context("print"),
        "ds_business_profile": get_business_profile(),
        "ds_is_npo_profile": is_npo_profile(),
        "ds_features": get_all_features(),
        "ds_is_public_website": is_public_website,
        "ds_demo_switcher_enabled": ds_demo_switcher_enabled,
        "ds_demo_active_preset": ds_demo_active_preset,
        "ds_demo_active_bg_mode": ds_demo_active_bg_mode,
        "theme_palette": palette,
        "theme_state_overrides_json": json.dumps(ts.get("state_overrides", {})),
        "theme_ui_tokens_json": json.dumps(ts.get("ui_tokens", {"light": {}, "dark": {}})),
        "ds_ui_token_groups": UI_TOKEN_GROUPS,
        "theme_palette_json": "" if is_public_website else json.dumps({
            "mood": palette["mood"],
            "is_dark": palette["is_dark"],
            "brutal": palette["brutal"],
            "glow": palette["glow"],
            "sync_cards_and_charts": ts.get("sync_cards_and_charts", True),
            "states": palette["states"],
        }),
        "design_studio_presets": presets_grouped["all"],
        "design_studio_presets_grouped": presets_grouped,
        "ds_active_app_preset": request.session.get("ds_active_app_preset", "") if hasattr(request, "session") else "",
        "ds_starter_presets_available": get_starter_presets_dir("themes") is not None,
        "nav_main_items": user_menu["main_items"] if is_auth else [],
        "nav_utility_items": user_menu["utility_items"] if is_auth else [],
        "nav_system_items": system_items if is_auth else [],
        "nav_system_active": system_active if is_auth else False,
        "nav_system_entry_url": system_entry_url if is_auth else "",
        "nav_system_has_updates": bool(user_menu.get("has_updates")) if is_auth else False,
        "nav_has_notify_item": bool(user_menu.get("has_notify_item")) if is_auth else False,
        "ds_unread_notifications_count": int(user_menu.get("unread_notifications_count") or 0) if is_auth else 0,
        "menu_studio_items": user_menu["all_items"],
        "menu_icon_choices": user_menu["icon_choices"],
        "genre_choices": [(gk, str(gl)) for gk, gl in GENRE_CHOICES],
        "active_genre": active_genre,
        "ds_bg_photo_url": ds_bg_photo_url,
        "ds_website_theme": ds_website_theme,
        "genre_preview_json": json.dumps({
            **{
                k: {
                    "label": str(v["label"]),
                    "primary": v["primary"],
                    "secondary": v["secondary"],
                    "bg_light": v["bg_light"],
                    "svg": v["svg"],
                    "photo_url": (
                        __import__("django.templatetags.static", fromlist=["static"]).static(v["photo_url"])
                        if v.get("photo_url") and not v["photo_url"].startswith(("http://", "https://", "/"))
                        else v.get("photo_url", "")
                    ),
                    "custom_photo_url": custom_genre_bgs.get(k, ""),
                }
                for k, v in GENRE_DEFINITIONS.items()
            },
            "standard": {
                "label": "Standard (kein Genre)",
                "primary": "",
                "secondary": "",
                "bg_light": "",
                "svg": "",
                "photo_url": "",
                "custom_photo_url": custom_genre_bgs.get("standard", ""),
            },
        }),
        "design_studio_app_name": ts.get("brand_title") or getattr(django_settings, "DESIGN_STUDIO_APP_NAME", "App"),
        "design_studio_app_icon": ts.get("brand_icon") or getattr(django_settings, "DESIGN_STUDIO_APP_ICON", "bi-speedometer2"),
        "design_studio_pwa_enabled": bool(getattr(django_settings, "DESIGN_STUDIO_PWA_ENABLED", True)),
        "has_commerce_kit": __import__("django.apps", fromlist=["apps"]).apps.is_installed("commerce_kit"),
        "ds_asset_v": _DS_ASSET_VERSION,
    }
