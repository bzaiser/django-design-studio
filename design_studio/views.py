import json

from django.conf import settings as django_settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.html import escape
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.translation import gettext as _
from django.views.decorators.http import require_POST

from .engine import (
    APP_PRESETS,
    DEFAULT_SETTINGS,
    MOODS,
    UI_TOKEN_GROUPS,
    compute_theme_palette,
    hex_to_hsl,
    normalize_settings,
    normalize_ui_tokens,
    parse_import_payload,
    serialize_export_payload,
)
from .menu import is_valid_bi_icon
from .presets import (
    _safe_slug,
    apply_theme_preset,
    delete_theme_preset_file_in_starter,
    extract_preset_config,
    get_starter_presets_dir,
    list_all_theme_presets,
    parse_theme_preset_json,
    resolve_theme_preset,
    save_theme_preset_to_starter,
    serialize_theme_preset,
)
from .storage import get_storage_adapter


@login_required
def studio_view(request):
    from .context_processors import _resolve_site_admin_theme

    adapter = get_storage_adapter()
    if request.method == "POST":
        return save_studio_view(request)
    default_norm = normalize_settings(DEFAULT_SETTINGS)
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    _su, site_ts = _resolve_site_admin_theme(adapter, default_norm)
    if not is_admin and not site_ts.get("allow_user_design", False):
        return HttpResponse("Kein Zugriff.", status=403)
    ts = adapter.get_settings(request.user)
    if not is_admin and not ts.get("user_custom_design", False):
        ts = dict(site_ts)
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
    from django.utils.http import url_has_allowed_host_and_scheme

    referer = request.META.get("HTTP_REFERER", "")
    next_param = request.GET.get("next", "").strip()
    if next_param and not url_has_allowed_host_and_scheme(
        next_param, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_param = ""
    if referer and not url_has_allowed_host_and_scheme(
        referer, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        referer = ""
    if next_param:
        request.session["ds_return_url"] = next_param
    elif referer and "/design-studio" not in referer:
        request.session["ds_return_url"] = referer
    sess_ret = request.session.get("ds_return_url") or ""
    if sess_ret and not url_has_allowed_host_and_scheme(
        sess_ret, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        sess_ret = ""
    back_url = next_param or sess_ret or "/"
    from .models import MediaAsset
    presets_grouped = list_all_theme_presets()
    return render(request, "design_studio/studio_page.html", {
        "theme_studio": ts,
        "theme_palette": palette,
        "theme_state_overrides_json": json.dumps(ts.get("state_overrides", {})),
        "theme_ui_tokens_json": json.dumps(ts.get("ui_tokens", {"light": {}, "dark": {}})),
        "ds_ui_token_groups": UI_TOKEN_GROUPS,
        "design_studio_presets": presets_grouped["all"],
        "design_studio_presets_grouped": presets_grouped,
        "ds_active_app_preset": request.session.get("ds_active_app_preset", ""),
        "ds_starter_presets_available": get_starter_presets_dir("themes") is not None,
        "media_total_count": MediaAsset.objects.count(),
        "back_url": back_url,
    })


@login_required
@require_POST
def save_studio_view(request):
    from .context_processors import _resolve_site_admin_theme

    adapter = get_storage_adapter()
    default_norm = normalize_settings(DEFAULT_SETTINGS)
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    _su, site_ts = _resolve_site_admin_theme(adapter, default_norm)
    if not is_admin and not site_ts.get("allow_user_design", False):
        return HttpResponse("Kein Zugriff.", status=403)

    prev = adapter.get_settings(request.user)
    if not is_admin and not prev.get("user_custom_design", False):
        prev = dict(site_ts)

    preset_key = request.POST.get("app_preset", "").strip()
    reset_pins = request.POST.get("reset_pinned_tokens") in ("1", "on", "true")
    applied_preset_label = None
    if preset_key:
        merged_preset, applied_preset_label = apply_theme_preset(
            prev, preset_key, reset_pinned_tokens=reset_pins, is_admin=is_admin
        )
        if merged_preset is not None:
            merged = merged_preset
        else:
            messages.error(request, _("Design-Vorlage nicht gefunden."))
            return redirect(request.POST.get("next") or request.META.get("HTTP_REFERER") or "design_studio:studio")
    elif not is_admin:
        has_prod_card = "product_card_fields_present" in request.POST
        merged = {
            **prev,
            "default_genre": request.POST.get("theme_default_genre", prev.get("default_genre", "")),
            "genre_photos_enabled": request.POST.get("theme_genre_photos_enabled") == "1",
            "user_custom_design": True,
        }
    else:
        bg_mode = request.POST.get("theme_bg_mode", prev.get("bg_mode", "auto"))
        raw_ov = request.POST.get("theme_state_overrides", "").strip()
        state_overrides = prev.get("state_overrides", {})
        if raw_ov:
            try:
                parsed = json.loads(raw_ov)
                if isinstance(parsed, dict):
                    state_overrides = parsed
            except Exception:
                pass
        raw_ui_tokens = request.POST.get("theme_ui_tokens", "").strip()
        ui_tokens = prev.get("ui_tokens", {"light": {}, "dark": {}})
        if raw_ui_tokens:
            try:
                parsed_ut = json.loads(raw_ui_tokens)
                if isinstance(parsed_ut, dict):
                    ui_tokens = normalize_ui_tokens(parsed_ut)
            except Exception:
                pass
        has_kpi = "kpi_ext_present" in request.POST
        kpi_url_overrides = prev.get("kpi_url_overrides", {})
        if "kpi_url_overrides_text" in request.POST:
            kpi_url_overrides = {}
            for line in request.POST.get("kpi_url_overrides_text", "").splitlines():
                line = line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                k, v = line.split("=", 1)
                k, v = k.strip()[:120], v.strip()[:300]
                if k and v:
                    kpi_url_overrides[k] = v
        has_prod_card = "product_card_fields_present" in request.POST
        merged = {
            **prev,
            "c1": request.POST.get("gradient_start") or prev.get("c1", "#6610f2"),
            "c2": request.POST.get("gradient_end") or prev.get("c2", "#0d6efd"),
            "c3": request.POST.get("gradient_mid") or prev.get("c3", "#ec4899"),
            "gradient_use_c3": (request.POST.get("gradient_use_c3") == "on") if "gradient_cfg_present" in request.POST else prev.get("gradient_use_c3", False),
            "gradient_type": request.POST.get("gradient_type", prev.get("gradient_type", "linear")),
            "gradient_space": request.POST.get("gradient_space", prev.get("gradient_space", "oklch")),
            "gradient_hue_mode": request.POST.get("gradient_hue_mode", prev.get("gradient_hue_mode", "shorter")),
            "gradient_angle": request.POST.get("gradient_angle", prev.get("gradient_angle", 135)),
            "gradient_radial_shape": request.POST.get("gradient_radial_shape", prev.get("gradient_radial_shape", "circle at center")),
            "gradient_mid_pos": request.POST.get("gradient_mid_pos", prev.get("gradient_mid_pos", 50)),
            "mood": request.POST.get("theme_mood", prev.get("mood", "modern")),
            "bg_mode": bg_mode,
            "day_bg_mode": bg_mode if bg_mode != "dark" else prev.get("day_bg_mode", "light"),
            "bg_custom": request.POST.get("theme_bg_custom") or prev.get("bg_custom", "#ffffff"),
            "sync_cards_and_charts": request.POST.get("theme_sync_cards") == "on" if "theme_sync_cards" in request.POST or has_kpi else prev.get("sync_cards_and_charts", True),
            "state_overrides": state_overrides,
            "ui_tokens": ui_tokens,
            "media_webp_quality": request.POST.get("media_webp_quality", prev.get("media_webp_quality", 82)),
            "media_keep_aspect": (request.POST.get("media_keep_aspect") == "on") if "media_settings_present" in request.POST else prev.get("media_keep_aspect", False),
            "card_surface": request.POST.get("theme_card_surface", prev.get("card_surface", "auto")),
            "contrast_mode": request.POST.get("theme_contrast_mode", prev.get("contrast_mode", "balanced")),
            "bg_svg_mode": request.POST.get("theme_bg_svg_mode", prev.get("bg_svg_mode", "auto")),
            "kpi_sparklines": (request.POST.get("kpi_sparklines") == "on") if has_kpi else prev.get("kpi_sparklines", True),
            "kpi_progress_bars": (request.POST.get("kpi_progress_bars") == "on") if has_kpi else prev.get("kpi_progress_bars", True),
            "kpi_watermarks": (request.POST.get("kpi_watermarks") == "on") if has_kpi else prev.get("kpi_watermarks", True),
            "kpi_spotlight": (request.POST.get("kpi_spotlight") == "on") if has_kpi else prev.get("kpi_spotlight", True),
            "kpi_click_navigation": (request.POST.get("kpi_click_navigation") == "on") if has_kpi else prev.get("kpi_click_navigation", True),
            "kpi_card_size": request.POST.get("kpi_card_size", prev.get("kpi_card_size", "compact")),
            "kpi_columns": request.POST.get("kpi_columns", prev.get("kpi_columns", "auto")),
            "kpi_style": request.POST.get("kpi_style", prev.get("kpi_style", "auto")),
            "product_card_style": request.POST.get("product_card_style", prev.get("product_card_style", "auto")),
            "product_card_size": request.POST.get("product_card_size", prev.get("product_card_size", "normal")),
            "product_card_columns": request.POST.get("product_card_columns", prev.get("product_card_columns", "auto")),
            "product_card_glow": (request.POST.get("product_card_glow") == "on") if has_prod_card else prev.get("product_card_glow", True),
            "product_card_hover_lift": (request.POST.get("product_card_hover_lift") == "on") if has_prod_card else prev.get("product_card_hover_lift", True),
            "product_card_price_highlight": (request.POST.get("product_card_price_highlight") == "on") if has_prod_card else prev.get("product_card_price_highlight", False),
            "product_card_show_cat_pill": (request.POST.get("product_card_show_cat_pill") == "on") if has_prod_card else prev.get("product_card_show_cat_pill", True),
            "product_card_show_mood_badges": (request.POST.get("product_card_show_mood_badges") == "on") if has_prod_card else prev.get("product_card_show_mood_badges", True),
            "kpi_url_overrides": kpi_url_overrides,
            "menu_layout": request.POST.get("theme_menu_layout", prev.get("menu_layout", "top")),
            "menu_style": request.POST.get("theme_menu_style", prev.get("menu_style", "auto")),
            "font_family": request.POST.get("theme_font_family", prev.get("font_family", "auto")),
            "font_scale": request.POST.get("theme_font_scale", prev.get("font_scale", "normal")),
            "ui_zoom": request.POST.get("theme_ui_zoom", prev.get("ui_zoom", 100)),
            "glass_alpha": request.POST.get("theme_glass_alpha", prev.get("glass_alpha", 32)),
            "glass_blur": request.POST.get("theme_glass_blur", prev.get("glass_blur", 14)),
            "bg_strength": request.POST.get("theme_bg_strength", prev.get("bg_strength", 65)),
            "menu_config": prev.get("menu_config", []),
            "menu_overflow_mode": request.POST.get("theme_menu_overflow_mode", prev.get("menu_overflow_mode", "auto_more")),
            "menu_sticky_mode": request.POST.get("theme_menu_sticky_mode", prev.get("menu_sticky_mode", "smart")),
            "menu_user_style": request.POST.get("theme_menu_user_style", prev.get("menu_user_style", "split")),
            "brand_title": request.POST.get("brand_title", prev.get("brand_title", "")),
            "brand_icon": request.POST.get("brand_icon", prev.get("brand_icon", "")),
            "default_genre": request.POST.get("theme_default_genre", prev.get("default_genre", "")),
            "genre_photos_enabled": request.POST.get("theme_genre_photos_enabled") == "1",
            "table_header_color": request.POST.get("theme_table_header_color", prev.get("table_header_color", "")),
            "allow_user_design": (request.POST.get("theme_allow_user_design") == "1") if has_kpi else prev.get("allow_user_design", False),
        }
        if "menu_config_json" in request.POST:
            raw_menu = request.POST.get("menu_config_json", "").strip()
            if raw_menu == "RESET":
                merged["menu_config"] = []
                merged["brand_title"] = ""
                merged["brand_icon"] = ""
            elif raw_menu:
                try:
                    parsed_menu = json.loads(raw_menu)
                    if isinstance(parsed_menu, list):
                        clean_menu = []
                        for idx, m_item in enumerate(parsed_menu):
                            if not isinstance(m_item, dict) or not m_item.get("id"):
                                continue
                            mid = str(m_item["id"]).strip()
                            ic = str(m_item.get("icon") or "").strip()
                            if not is_valid_bi_icon(ic):
                                ic = ""
                            disp = m_item.get("display") if m_item.get("display") in ("icon_text", "icon_only", "text_only") else "icon_text"
                            zn = m_item.get("zone") if m_item.get("zone") in ("main", "utility", "system") else "main"
                            from .genres import is_valid_genre
                            gr = str(m_item.get("genre") or "").strip()
                            if not is_valid_genre(gr):
                                gr = ""
                            parent_id = str(m_item.get("parent_id") or "").strip()[:40]
                            if parent_id == mid:
                                parent_id = ""
                            clean_menu.append({
                                "id": mid,
                                "label": str(m_item.get("label") or "").strip()[:40],
                                "icon": ic,
                                "display": disp,
                                "zone": zn,
                                "visible": bool(m_item.get("visible", True)),
                                "order": int(m_item.get("order", idx + 1)),
                                "genre": gr,
                                "parent_id": parent_id,
                            })
                        merged["menu_config"] = clean_menu
                except Exception:
                    pass
        if "web_menu_config_json" in request.POST:
            raw_wm = (request.POST.get("web_menu_config_json") or "").strip()
            if raw_wm:
                try:
                    from django.apps import apps
                    if apps.is_installed("site_kit"):
                        from site_kit.views import save_web_menu_config
                        save_web_menu_config(json.loads(raw_wm))
                except Exception:
                    pass

    norm = normalize_settings(merged)
    palette = compute_theme_palette(
        c1=norm["c1"],
        c2=norm["c2"],
        mood_key=norm["mood"],
        bg_mode=norm["bg_mode"],
        bg_custom=norm["bg_custom"],
        state_overrides=norm.get("state_overrides"),
        table_header_color=norm.get("table_header_color", ""),
        ui_tokens=norm.get("ui_tokens"),
        contrast_mode=norm.get("contrast_mode", "balanced"),
    )
    manual_precision = request.POST.get("theme_manual_precision") == "1"
    adapter.save_settings(request.user, norm, palette=palette, manual_precision=manual_precision)
    if applied_preset_label:
        request.session["ds_active_app_preset"] = preset_key
        messages.success(request, _("Vorlage „%(name)s“ angewendet.") % {"name": applied_preset_label})
    else:
        messages.success(request, _("Design Studio Einstellungen gespeichert."))
    return redirect(request.POST.get("next") or request.META.get("HTTP_REFERER") or "design_studio:studio")


@login_required
@require_POST
def save_custom_preset_view(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponse("Kein Zugriff.", status=403)
    from .models import CustomThemePreset

    name = (request.POST.get("preset_name") or "").strip()[:120]
    description = (request.POST.get("preset_description") or "").strip()[:240]
    save_to_starter = request.POST.get("save_to_starter") in ("1", "on", "true")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "design_studio:studio"
    if not name:
        messages.error(request, _("Bitte einen Namen für die Design-Vorlage angeben."))
        return redirect(next_url)

    adapter = get_storage_adapter()
    current_ts = dict(adapter.get_settings(request.user))
    raw_live = (request.POST.get("live_form_json") or "").strip()
    if raw_live:
        try:
            lf = json.loads(raw_live)
            if isinstance(lf, dict):
                field_map = {
                    "gradient_start": "c1",
                    "gradient_end": "c2",
                    "gradient_mid": "c3",
                    "gradient_type": "gradient_type",
                    "gradient_space": "gradient_space",
                    "gradient_hue_mode": "gradient_hue_mode",
                    "gradient_angle": "gradient_angle",
                    "gradient_radial_shape": "gradient_radial_shape",
                    "gradient_mid_pos": "gradient_mid_pos",
                    "theme_mood": "mood",
                    "theme_bg_mode": "bg_mode",
                    "theme_bg_custom": "bg_custom",
                    "theme_card_surface": "card_surface",
                    "theme_contrast_mode": "contrast_mode",
                    "theme_bg_svg_mode": "bg_svg_mode",
                    "theme_menu_layout": "menu_layout",
                    "theme_menu_style": "menu_style",
                    "theme_font_family": "font_family",
                    "theme_font_scale": "font_scale",
                    "theme_ui_zoom": "ui_zoom",
                    "theme_glass_alpha": "glass_alpha",
                    "theme_glass_blur": "glass_blur",
                    "theme_bg_strength": "bg_strength",
                    "theme_menu_overflow_mode": "menu_overflow_mode",
                    "theme_menu_sticky_mode": "menu_sticky_mode",
                    "theme_menu_user_style": "menu_user_style",
                    "theme_default_genre": "default_genre",
                    "theme_table_header_color": "table_header_color",
                    "kpi_card_size": "kpi_card_size",
                    "kpi_columns": "kpi_columns",
                    "kpi_style": "kpi_style",
                    "product_card_style": "product_card_style",
                    "product_card_size": "product_card_size",
                    "product_card_columns": "product_card_columns",
                }
                for fk, tk in field_map.items():
                    if fk in lf and lf[fk] not in (None, ""):
                        current_ts[tk] = lf[fk]
                if "gradient_use_c3" in lf:
                    current_ts["gradient_use_c3"] = bool(lf["gradient_use_c3"])
                if "theme_genre_photos_enabled" in lf:
                    current_ts["genre_photos_enabled"] = bool(lf["theme_genre_photos_enabled"])
                if isinstance(lf.get("theme_ui_tokens"), str) and lf["theme_ui_tokens"].strip():
                    try:
                        current_ts["ui_tokens"] = normalize_ui_tokens(json.loads(lf["theme_ui_tokens"]))
                    except Exception:
                        pass
                if isinstance(lf.get("theme_state_overrides"), str) and lf["theme_state_overrides"].strip():
                    try:
                        ov = json.loads(lf["theme_state_overrides"])
                        if isinstance(ov, dict):
                            current_ts["state_overrides"] = ov
                    except Exception:
                        pass
        except Exception:
            pass
    cfg = extract_preset_config(current_ts)
    slug = _safe_slug(name)

    obj, created = CustomThemePreset.objects.update_or_create(
        slug=slug,
        defaults={
            "name": name,
            "description": description,
            "config_json": cfg,
            "created_by": request.user,
        },
    )
    request.session["ds_active_app_preset"] = f"custom:{obj.slug}"
    msg = _("Design-Vorlage „%(name)s“ %(act)s.") % {
        "name": obj.name,
        "act": _("gespeichert") if created else _("aktualisiert"),
    }
    if save_to_starter:
        saved_path = save_theme_preset_to_starter(obj.slug, obj.name, obj.description, cfg)
        if saved_path:
            msg += " " + _("Auch im Starter-Template abgelegt.")
    messages.success(request, msg)
    return redirect(next_url)


@login_required
@require_POST
def delete_custom_preset_view(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponse("Kein Zugriff.", status=403)
    from .models import CustomThemePreset

    preset_key = (request.POST.get("preset_key") or "").strip()
    also_starter = request.POST.get("delete_starter") in ("1", "on", "true")
    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "design_studio:studio"
    if preset_key.startswith("custom:"):
        slug = preset_key.split(":", 1)[1].strip()
        deleted, _ = CustomThemePreset.objects.filter(slug=slug).delete()
        starter_removed = delete_theme_preset_file_in_starter(slug) if also_starter else False
        if deleted or starter_removed:
            messages.success(request, _("Design-Vorlage gelöscht."))
        else:
            messages.warning(request, _("Vorlage nicht gefunden."))
    elif preset_key.startswith("file:"):
        slug = preset_key.split(":", 1)[1].strip()
        if delete_theme_preset_file_in_starter(slug):
            messages.success(request, _("Starter-Design-Vorlage gelöscht."))
        else:
            messages.warning(request, _("Datei-Vorlage ist schreibgeschützt oder nicht im Starter-Ordner."))
    else:
        messages.warning(request, _("Standard-Vorlagen können nicht gelöscht werden."))
    return redirect(next_url)


@login_required
def export_custom_preset_view(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponse("Kein Zugriff.", status=403)
    preset_key = (request.GET.get("preset") or "").strip()
    preset = resolve_theme_preset(preset_key)
    if not preset:
        return HttpResponse("Vorlage nicht gefunden.", status=404)
    cfg = preset.get("config") or {k: preset[k] for k in ("c1", "c2", "mood", "bg_mode", "card_surface", "bg_svg_mode") if k in preset}
    payload = serialize_theme_preset(preset["label"], preset["slug"], preset.get("description", ""), cfg)
    resp = HttpResponse(payload, content_type="application/json; charset=utf-8")
    resp["Content-Disposition"] = f'attachment; filename="design-preset-{preset["slug"]}.json"'
    return resp


@login_required
@require_POST
def import_custom_preset_view(request):
    if not (request.user.is_staff or request.user.is_superuser):
        return HttpResponse("Kein Zugriff.", status=403)
    from .models import CustomThemePreset

    next_url = request.POST.get("next") or request.META.get("HTTP_REFERER") or "design_studio:studio"
    save_to_starter = request.POST.get("save_to_starter") in ("1", "on", "true")
    raw_text = ""
    if request.FILES.get("preset_file"):
        try:
            raw_text = request.FILES["preset_file"].read().decode("utf-8")
        except Exception:
            messages.error(request, _("Datei konnte nicht als UTF-8 gelesen werden."))
            return redirect(next_url)
    else:
        raw_text = (request.POST.get("preset_json") or "").strip()
    if not raw_text:
        messages.error(request, _("Bitte eine JSON-Vorlage auswählen oder einfügen."))
        return redirect(next_url)
    parsed, err = parse_theme_preset_json(raw_text)
    if err or not parsed:
        messages.error(request, err or _("Ungültige Vorlage."))
        return redirect(next_url)
    obj, _ = CustomThemePreset.objects.update_or_create(
        slug=parsed["slug"],
        defaults={
            "name": parsed["name"],
            "description": parsed["description"],
            "config_json": parsed["config"],
            "created_by": request.user,
        },
    )
    if save_to_starter:
        save_theme_preset_to_starter(obj.slug, obj.name, obj.description, parsed["config"])
    messages.success(request, _("Design-Vorlage „%(name)s“ importiert.") % {"name": obj.name})
    return redirect(next_url)


@require_POST
def demo_switch_preset_view(request):
    """Public session-only design switcher for demo apps (only active when SiteConfig.enable_demo_design_switcher=True)."""
    enabled = False
    try:
        from django.apps import apps
        if apps.is_installed("site_kit"):
            from site_kit.models import SiteConfig
            enabled = bool(getattr(SiteConfig.get_solo(), "enable_demo_design_switcher", False))
    except Exception:
        enabled = False

    next_url = (request.POST.get("next") or request.META.get("HTTP_REFERER") or "/").strip()
    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = "/"

    if not enabled:
        return HttpResponse("Demo-Umschalter nicht aktiviert.", status=403)

    if request.POST.get("reset") == "1":
        request.session.pop("ds_demo_preset", None)
        request.session.pop("ds_demo_bg_mode", None)
        return redirect(next_url)

    preset_key = (request.POST.get("demo_preset") or "").strip()
    if preset_key:
        if resolve_theme_preset(preset_key):
            request.session["ds_demo_preset"] = preset_key
        elif preset_key == "__default__":
            request.session.pop("ds_demo_preset", None)

    bg_mode = (request.POST.get("demo_bg_mode") or "").strip()
    if bg_mode in ("light", "dark", "auto"):
        request.session["ds_demo_bg_mode"] = bg_mode
    elif bg_mode == "__default__":
        request.session.pop("ds_demo_bg_mode", None)

    return redirect(next_url)


@login_required
@require_POST
def save_dashboard_layout_view(request):
    """Save or reset per-page dashboard layout (KPI size/cols/style, KPI & widget visibility/order/spans)."""
    from .context_processors import _resolve_site_admin_theme
    from .engine import KPI_CARD_SIZES, KPI_COLUMNS, KPI_STYLES

    try:
        body = json.loads(request.body.decode("utf-8") or "{}")
    except Exception:
        return JsonResponse({"ok": False, "error": "Ungültiges JSON."}, status=400)
    if not isinstance(body, dict):
        return JsonResponse({"ok": False, "error": "Ungültiges Payload."}, status=400)

    real_user = getattr(request, "_ds_real_user", request.user)
    page_key = str(body.get("page_key") or "dashboard").strip()[:80]
    scope = str(body.get("scope") or "user").strip()
    role_name = str(body.get("role") or "").strip()[:150]
    reset = bool(body.get("reset", False))
    is_admin = bool(getattr(real_user, "is_staff", False) or getattr(real_user, "is_superuser", False))
    if scope not in ("user", "site", "role"):
        return JsonResponse({"ok": False, "error": "Ungültiger Geltungsbereich."}, status=400)
    if scope in ("site", "role") and not is_admin:
        return JsonResponse({"ok": False, "error": "Nur Administratoren dürfen globale oder Rollen-Ansichten ändern."}, status=403)
    if scope == "role":
        from django.contrib.auth.models import Group
        if not role_name or not Group.objects.filter(name=role_name).exists():
            return JsonResponse({"ok": False, "error": "Unbekannte Rolle."}, status=400)

    adapter = get_storage_adapter()
    default_norm = normalize_settings(DEFAULT_SETTINGS)
    if scope in ("site", "role"):
        site_user, _site_ts = _resolve_site_admin_theme(adapter, default_norm)
        target_user = site_user or real_user
    else:
        target_user = real_user

    prev = dict(adapter.get_settings(target_user))

    if reset:
        clean_layout = {}
    else:
        raw_l = body.get("layout") if isinstance(body.get("layout"), dict) else {}
        clean_layout = {}
        if raw_l.get("kpi_card_size") in KPI_CARD_SIZES:
            clean_layout["kpi_card_size"] = raw_l["kpi_card_size"]
        if str(raw_l.get("kpi_columns") or "") in KPI_COLUMNS:
            clean_layout["kpi_columns"] = str(raw_l["kpi_columns"])
        if raw_l.get("kpi_style") in KPI_STYLES:
            clean_layout["kpi_style"] = raw_l["kpi_style"]
        if isinstance(raw_l.get("hidden_kpis"), list):
            clean_layout["hidden_kpis"] = [str(x)[:80] for x in raw_l["hidden_kpis"][:40] if str(x).strip()]
        if isinstance(raw_l.get("kpi_order"), list):
            clean_layout["kpi_order"] = [str(x)[:80] for x in raw_l["kpi_order"][:40] if str(x).strip()]
        if isinstance(raw_l.get("hidden_widgets"), list):
            clean_layout["hidden_widgets"] = [str(x)[:80] for x in raw_l["hidden_widgets"][:40] if str(x).strip()]
        if isinstance(raw_l.get("widget_order"), list):
            clean_layout["widget_order"] = [str(x)[:80] for x in raw_l["widget_order"][:40] if str(x).strip()]
        if isinstance(raw_l.get("widget_spans"), dict):
            spans = {}
            for wk, wv in list(raw_l["widget_spans"].items())[:40]:
                sv = str(wv or "").strip()
                if sv in ("auto", "4", "6", "8", "12"):
                    spans[str(wk)[:80]] = sv
            clean_layout["widget_spans"] = spans

    if scope == "role":
        role_layouts = dict(prev.get("dashboard_role_layouts") or {}) if isinstance(prev.get("dashboard_role_layouts"), dict) else {}
        per_role = dict(role_layouts.get(role_name) or {}) if isinstance(role_layouts.get(role_name), dict) else {}
        if reset:
            per_role.pop(page_key, None)
            if per_role:
                role_layouts[role_name] = per_role
            else:
                role_layouts.pop(role_name, None)
        else:
            per_role[page_key] = clean_layout
            role_layouts[role_name] = per_role
        prev["dashboard_role_layouts"] = role_layouts
    else:
        layouts = dict(prev.get("dashboard_layouts") or {}) if isinstance(prev.get("dashboard_layouts"), dict) else {}
        if reset:
            layouts.pop(page_key, None)
        else:
            layouts[page_key] = clean_layout
        prev["dashboard_layouts"] = layouts

    norm = normalize_settings(prev)
    palette = compute_theme_palette(
        c1=norm["c1"],
        c2=norm["c2"],
        mood_key=norm["mood"],
        bg_mode=norm["bg_mode"],
        bg_custom=norm["bg_custom"],
        state_overrides=norm.get("state_overrides"),
        table_header_color=norm.get("table_header_color", ""),
        ui_tokens=norm.get("ui_tokens"),
        contrast_mode=norm.get("contrast_mode", "balanced"),
    )
    adapter.save_settings(target_user, norm, palette=palette)
    resp_payload = {"ok": True, "page_key": page_key, "scope": scope, "layout": clean_layout}
    if scope == "role":
        resp_payload["role"] = role_name
    return JsonResponse(resp_payload)


@login_required
@require_POST
def set_preview_role_view(request):
    """Enable, switch, or exit server-side admin role preview mode stored in session."""
    from django.contrib.auth.models import Group
    from .middleware import SESSION_PREVIEW_ROLE_KEY

    real_user = getattr(request, "_ds_real_user", request.user)
    is_admin = bool(getattr(real_user, "is_staff", False) or getattr(real_user, "is_superuser", False))
    is_json = (request.content_type or "").startswith("application/json") or request.headers.get("X-Requested-With") == "XMLHttpRequest"

    if not is_admin:
        if is_json:
            return JsonResponse({"ok": False, "error": "Nur Administratoren dürfen die Rollen-Vorschau nutzen."}, status=403)
        return redirect("/")

    if (request.content_type or "").startswith("application/json"):
        try:
            body = json.loads(request.body.decode("utf-8") or "{}")
        except Exception:
            return JsonResponse({"ok": False, "error": "Ungültiges JSON."}, status=400)
        role_name = str(body.get("role") or "").strip()[:150]
        next_url = str(body.get("next") or "/").strip()
    else:
        role_name = str(request.POST.get("role") or "").strip()[:150]
        next_url = str(request.POST.get("next") or request.META.get("HTTP_REFERER") or "/").strip()

    if not url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        next_url = "/"

    if not role_name:
        request.session.pop(SESSION_PREVIEW_ROLE_KEY, None)
        if is_json:
            return JsonResponse({"ok": True, "role": ""})
        return redirect(next_url)

    group = Group.objects.filter(name=role_name).first()
    if group is None:
        if is_json:
            return JsonResponse({"ok": False, "error": "Unbekannte Rolle."}, status=400)
        messages.error(request, _("Unbekannte Rolle."))
        return redirect(next_url)

    request.session[SESSION_PREVIEW_ROLE_KEY] = group.name
    if is_json:
        return JsonResponse({"ok": True, "role": group.name})
    return redirect(next_url)


@login_required
def toggle_night_mode_view(request):
    from .context_processors import _resolve_site_admin_theme

    adapter = get_storage_adapter()
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    ts = adapter.get_settings(request.user)
    if not is_admin and not ts.get("user_custom_design", False):
        _su, site_ts = _resolve_site_admin_theme(adapter, normalize_settings(DEFAULT_SETTINGS))
        ts = {**site_ts, **{k: ts[k] for k in ("user_menu_layout", "user_night_bg") if k in ts}}
        if ts.get("user_night_bg") in ("auto", "light", "dark", "custom"):
            ts["bg_mode"] = ts["user_night_bg"]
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
    mood_key = ts.get("mood", "modern")
    if mood_key not in MOODS:
        mood_key = "modern"

    if palette.get("is_dark"):
        day_mode = ts.get("day_bg_mode", "light")
        if day_mode not in ("auto", "light", "custom"):
            day_mode = "light"
        if day_mode == "auto" and MOODS[mood_key].get("dark"):
            day_mode = "light"
        if day_mode == "custom" and hex_to_hsl(ts.get("bg_custom", "#ffffff"))["l"] < 50:
            day_mode = "light"
        ts["bg_mode"] = day_mode
    else:
        cur_bg = ts.get("bg_mode", "auto")
        ts["day_bg_mode"] = cur_bg if cur_bg in ("auto", "light", "custom") else "light"
        ts["bg_mode"] = "dark"
    ts["user_night_bg"] = ts["bg_mode"]

    new_palette = compute_theme_palette(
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
    adapter.save_settings(request.user, ts, palette=new_palette, manual_precision=False)
    next_url = (request.GET.get("next") or request.POST.get("next") or "").strip()
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(request.META.get("HTTP_REFERER") or "/")


@login_required
def toggle_menu_layout_view(request):
    from .context_processors import _resolve_site_admin_theme

    adapter = get_storage_adapter()
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    ts = adapter.get_settings(request.user)
    if not is_admin and not ts.get("user_custom_design", False):
        _su, site_ts = _resolve_site_admin_theme(adapter, normalize_settings(DEFAULT_SETTINGS))
        ts = {**site_ts, **{k: ts[k] for k in ("user_menu_layout", "user_night_bg") if k in ts}}
        if ts.get("user_menu_layout") in ("top", "sidebar"):
            ts["menu_layout"] = ts["user_menu_layout"]
    ts["menu_layout"] = "top" if ts.get("menu_layout") == "sidebar" else "sidebar"
    ts["user_menu_layout"] = ts["menu_layout"]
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
    adapter.save_settings(request.user, ts, palette=palette, manual_precision=False)
    next_url = (request.GET.get("next") or request.POST.get("next") or "").strip()
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect(request.META.get("HTTP_REFERER") or "/")


@login_required
def export_theme_json_view(request):
    adapter = get_storage_adapter()
    ts = adapter.get_settings(request.user)
    payload = serialize_export_payload(ts)
    resp = HttpResponse(json.dumps(payload, indent=2), content_type="application/json")
    resp["Content-Disposition"] = 'attachment; filename="design-studio-theme.json"'
    return resp


@login_required
@require_POST
def import_theme_json_view(request):
    from django.utils.http import url_has_allowed_host_and_scheme

    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    if not is_admin:
        return HttpResponseForbidden(_("Nur Administratoren dürfen Themes importieren."))
    adapter = get_storage_adapter()
    raw_text = ""
    if request.FILES.get("theme_file"):
        raw_text = request.FILES["theme_file"].read().decode("utf-8", errors="replace")
    elif request.POST.get("theme_json"):
        raw_text = request.POST.get("theme_json", "")
    elif request.body:
        raw_text = request.body.decode("utf-8", errors="replace")

    next_target = (request.POST.get("next") or request.META.get("HTTP_REFERER") or "").strip()
    if not next_target or not url_has_allowed_host_and_scheme(
        next_target, allowed_hosts={request.get_host()}, require_https=request.is_secure()
    ):
        next_target = "design_studio:studio"

    try:
        parsed = json.loads(raw_text)
        imported = parse_import_payload(parsed)
    except Exception as exc:
        if request.headers.get("x-requested-with") == "XMLHttpRequest":
            return JsonResponse({"status": "error", "message": str(exc)}, status=400)
        messages.error(request, _("Ungültige Theme-JSON-Datei."))
        return redirect(next_target)

    palette = compute_theme_palette(
        c1=imported["c1"],
        c2=imported["c2"],
        mood_key=imported["mood"],
        bg_mode=imported["bg_mode"],
        bg_custom=imported["bg_custom"],
        state_overrides=imported.get("state_overrides"),
        table_header_color=imported.get("table_header_color", ""),
        ui_tokens=imported.get("ui_tokens"),
        contrast_mode=imported.get("contrast_mode", "balanced"),
    )
    adapter.save_settings(request.user, imported, palette=palette, manual_precision=False)

    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"status": "success", "theme_studio": imported})
    messages.success(request, _("Theme-Vorlage erfolgreich importiert."))
    return redirect(next_target)


def _pwa_theme_context(request):
    user = getattr(request, "user", None)
    if user and getattr(user, "is_authenticated", False):
        ts = get_storage_adapter().get_settings(user)
    else:
        ts = normalize_settings(DEFAULT_SETTINGS)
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
    app_name = ts.get("brand_title") or getattr(django_settings, "DESIGN_STUDIO_APP_NAME", "App")
    return ts, palette, str(app_name)


def pwa_manifest_view(request):
    _, palette, app_name = _pwa_theme_context(request)
    icons = getattr(django_settings, "DESIGN_STUDIO_PWA_ICONS", None) or [
        {
            "src": reverse("design_studio:pwa_icon_svg"),
            "sizes": "any",
            "type": "image/svg+xml",
            "purpose": "any maskable",
        }
    ]
    payload = {
        "name": app_name,
        "short_name": app_name[:12],
        "start_url": getattr(django_settings, "DESIGN_STUDIO_PWA_START_URL", "/"),
        "scope": "/",
        "display": "standalone",
        "theme_color": palette.get("primary_color", "#0d6efd"),
        "background_color": palette.get("background_color", "#ffffff"),
        "icons": icons,
    }
    return HttpResponse(
        json.dumps(payload, ensure_ascii=False),
        content_type="application/manifest+json; charset=utf-8",
    )


def pwa_icon_svg_view(request):
    _, palette, app_name = _pwa_theme_context(request)
    c1 = escape(palette.get("c1", "#6610f2"))
    c2 = escape(palette.get("c2", "#0d6efd"))
    letter = escape((getattr(django_settings, "DESIGN_STUDIO_PWA_ICON_TEXT", "") or app_name[:1] or "A").upper())
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">'
        '<defs><linearGradient id="g" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{c1}"/><stop offset="100%" stop-color="{c2}"/>'
        '</linearGradient></defs>'
        '<rect width="512" height="512" rx="112" fill="url(#g)"/>'
        f'<text x="50%" y="54%" dominant-baseline="middle" text-anchor="middle" '
        'font-family="system-ui,-apple-system,sans-serif" font-weight="700" font-size="260" fill="#ffffff">'
        f"{letter}</text></svg>"
    )
    return HttpResponse(svg, content_type="image/svg+xml; charset=utf-8")


def pwa_sw_view(request):
    static_url = getattr(django_settings, "STATIC_URL", "/static/").rstrip("/") + "/"
    sw_js = f"""const CACHE_NAME = 'ds-pwa-v1.5.0';
const STATIC_PREFIX = '{static_url}design_studio/';

self.addEventListener('install', (event) => {{
    self.skipWaiting();
}});

self.addEventListener('activate', (event) => {{
    event.waitUntil(
        caches.keys().then((keys) =>
            Promise.all(keys.filter((k) => k !== CACHE_NAME).map((k) => caches.delete(k)))
        ).then(() => self.clients.claim())
    );
}});

self.addEventListener('fetch', (event) => {{
    const req = event.request;
    if (req.method !== 'GET') return;
    const url = new URL(req.url);
    if (url.origin !== self.location.origin) return;

    if (url.pathname.startsWith(STATIC_PREFIX)) {{
        event.respondWith(
            fetch(req).then((res) => {{
                if (res && res.status === 200) {{
                    const copy = res.clone();
                    caches.open(CACHE_NAME).then((c) => c.put(req, copy));
                }}
                return res;
            }}).catch(() => caches.match(req))
        );
        return;
    }}

    if (req.mode === 'navigate') {{
        event.respondWith(
            fetch(req).catch(() => caches.match(req))
        );
    }}
}});
"""
    resp = HttpResponse(sw_js, content_type="application/javascript; charset=utf-8")
    resp["Service-Worker-Allowed"] = "/"
    return resp


def admin_theme_css_view(request):
    ts, palette, _ = _pwa_theme_context(request)
    c1 = palette.get("c1", "#6610f2")
    c2 = palette.get("c2", "#0d6efd")
    primary = palette.get("primary_color", "#0d6efd")
    bg = palette.get("background_color", "#ffffff")
    fg = palette.get("text_color", "#212529")
    sidebar_bg = palette.get("sidebar_bg_color", "#f8f9fa")
    tbl_head_bg = palette.get("table_header_bg_color", primary)
    tbl_head_fg = palette.get("table_header_text_color", "#ffffff")
    border = palette.get("table_border_color", "rgba(128,128,128,0.22)")
    is_dark = bool(palette.get("is_dark"))
    brutal = bool(palette.get("brutal")) or ts.get("resolved_card_surface") == "brutal"
    radius = "0px" if brutal else "14px"
    btn_radius = "0px" if brutal else "999px"
    quiet = "#94a3b8" if is_dark else "#64748b"
    grad_css = ts.get("gradient_css") or f"linear-gradient(135deg in oklch, {c1} 0%, {c2} 100%)"

    css = f"""/* Design Studio dynamic CSS variables for Django Admin */
:root,
html[data-theme="light"],
html[data-theme="dark"] {{
    --app-primary: {primary};
    --app-gradient: {grad_css};
    --primary: {primary};
    --secondary: {c1};
    --accent: #ffffff;
    --primary-fg: #ffffff;
    --body-fg: {fg};
    --body-bg: {bg};
    --body-quiet-color: {quiet};
    --body-loud-color: {fg};
    --header-color: #ffffff;
    --header-branding-color: #ffffff;
    --header-bg: {c1};
    --header-link-color: rgba(255, 255, 255, 0.92);
    --breadcrumbs-fg: #ffffff;
    --breadcrumbs-link-fg: rgba(255, 255, 255, 0.9);
    --breadcrumbs-bg: color-mix(in srgb, {c1} 82%, #000000);
    --link-fg: {primary};
    --link-hover-color: {c1};
    --link-selected-fg: {c2};
    --hairline-color: {border};
    --border-color: {border};
    --darkened-bg: {sidebar_bg};
    --selected-bg: color-mix(in srgb, {primary} 14%, {bg});
    --selected-row: color-mix(in srgb, {primary} 12%, {bg});
    --button-fg: #ffffff;
    --button-bg: {primary};
    --button-hover-bg: {c1};
    --default-button-bg: {c1};
    --default-button-hover-bg: {c2};
}}

#header {{
    background: var(--app-gradient) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 18px rgba(0, 0, 0, 0.12);
    padding: 10px 24px !important;
}}

.ds-admin-branding {{
    display: flex;
    align-items: center;
    gap: 14px;
    flex-wrap: wrap;
}}

.ds-admin-back-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 14px;
    border-radius: {btn_radius};
    background: rgba(255, 255, 255, 0.22) !important;
    color: #ffffff !important;
    font-weight: 700;
    font-size: 0.88rem;
    text-decoration: none !important;
    border: 1px solid rgba(255, 255, 255, 0.34);
    box-shadow: 0 2px 10px rgba(0, 0, 0, 0.14);
    transition: transform 0.15s ease, background 0.15s ease;
}}
.ds-admin-back-pill:hover {{
    background: rgba(255, 255, 255, 0.34) !important;
    color: #ffffff !important;
    transform: translateY(-1px);
}}

#site-name a {{
    display: inline-flex;
    align-items: center;
    gap: 7px;
    font-weight: 700;
    color: #ffffff !important;
    text-decoration: none !important;
}}

div.breadcrumbs {{
    background: color-mix(in srgb, {primary} 14%, {sidebar_bg}) !important;
    color: {fg} !important;
    border-bottom: 1px solid {border};
}}
div.breadcrumbs a {{
    color: {primary} !important;
    font-weight: 600;
}}

.module,
#content-related,
#changelist-filter,
.inline-group {{
    border-radius: {radius} !important;
    overflow: hidden;
    border: 1px solid {border} !important;
    background: color-mix(in srgb, {primary} 4%, {bg}) !important;
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.06);
}}

.module h2,
.module caption,
.inline-group h2,
#changelist-filter h2 {{
    background: var(--app-gradient) !important;
    color: {tbl_head_fg} !important;
    font-weight: 700;
}}

#result_list thead th {{
    background: {tbl_head_bg} !important;
    color: {tbl_head_fg} !important;
}}
#result_list thead th a {{
    color: {tbl_head_fg} !important;
}}

.button,
input[type=submit],
input[type=button],
.submit-row input,
a.button,
.object-tools a:link,
.object-tools a:visited {{
    background: var(--app-gradient) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: {btn_radius} !important;
    font-weight: 600;
    padding: 7px 16px;
}}
"""
    return HttpResponse(css, content_type="text/css; charset=utf-8")


@login_required
@require_POST
def upload_genre_bg_view(request):
    from .bg_media import save_user_genre_bg
    from .context_processors import _resolve_site_admin_theme

    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    if not is_admin:
        site_ts, _site_user = _resolve_site_admin_theme(request.user, normalize_settings(DEFAULT_SETTINGS))
        if not bool(site_ts.get("allow_user_design", False)):
            return JsonResponse({"ok": False, "error": "Design-Änderung ist nur für Administratoren freigegeben."}, status=403)

    genre_key = (request.POST.get("genre_key") or "").strip()
    uploaded = request.FILES.get("image")
    try:
        info = save_user_genre_bg(request.user, genre_key, uploaded)
    except ValueError as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({"ok": False, "error": f"Upload fehlgeschlagen: {exc}"}, status=500)

    return JsonResponse({
        "ok": True,
        "genre_key": genre_key,
        "url": info["url"],
        "ext": info["ext"],
        "width": info["width"],
        "height": info["height"],
        "size_kb": round(info["size_bytes"] / 1024, 1),
    })


@login_required
@require_POST
def delete_genre_bg_view(request):
    from .bg_media import delete_user_genre_bg
    from .context_processors import _resolve_site_admin_theme

    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    if not is_admin:
        site_ts, _site_user = _resolve_site_admin_theme(request.user, normalize_settings(DEFAULT_SETTINGS))
        if not bool(site_ts.get("allow_user_design", False)):
            return JsonResponse({"ok": False, "error": "Design-Änderung ist nur für Administratoren freigegeben."}, status=403)

    genre_key = (request.POST.get("genre_key") or "").strip()
    removed = delete_user_genre_bg(request.user, genre_key)
    return JsonResponse({"ok": True, "removed": removed, "genre_key": genre_key})


def serve_genre_bg_view(request, genre_key: str):
    from django.http import Http404
    from .bg_media import CONTENT_TYPE_BY_EXT, get_user_genre_bg_path
    from .context_processors import _resolve_site_admin_theme

    clean_key = (genre_key or "").strip()
    path = None
    if getattr(request.user, "is_authenticated", False):
        path = get_user_genre_bg_path(request.user, clean_key)
    if not path or not path.is_file():
        site_user, _site_ts = _resolve_site_admin_theme(get_storage_adapter(), normalize_settings(DEFAULT_SETTINGS))
        if site_user is not None:
            path = get_user_genre_bg_path(site_user, clean_key)
    if not path or not path.is_file():
        raise Http404("Kein eigenes Hintergrundbild vorhanden.")
    ext = path.suffix.lstrip(".").lower()
    content_type = CONTENT_TYPE_BY_EXT.get(ext, "application/octet-stream")
    resp = HttpResponse(path.read_bytes(), content_type=content_type)
    resp["Cache-Control"] = "private, max-age=86400"
    resp["X-Content-Type-Options"] = "nosniff"
    return resp


def get_branding_editor_context():
    from .branding import get_branding_context, merge_channels_config
    from .models import BrandingProfile

    bp = BrandingProfile.get_solo()
    person_options = []
    try:
        from django.apps import apps
        if apps.is_installed("domain_kit"):
            Person = apps.get_model("domain_kit", "Person")
            for p in Person.objects.prefetch_related("roles").order_by("last_name", "first_name"):
                role_names = ", ".join(r.name for r in p.roles.all())
                person_options.append({
                    "ref": f"person:{p.id}",
                    "label": f"{p.full_name} ({role_names})" if role_names else p.full_name,
                })
    except Exception:
        pass
    return {
        "bp": bp,
        "channels": merge_channels_config(bp.channels_config_json),
        "person_options": person_options,
        "branding_preview": get_branding_context("pdf"),
    }


@login_required
def branding_view(request):
    from django.contrib import messages
    from django.utils.http import url_has_allowed_host_and_scheme
    from .branding import DEFAULT_CHANNELS
    from .models import BrandingProfile

    if not (getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False)):
        return HttpResponse("Kein Zugriff.", status=403)

    bp = BrandingProfile.get_solo()
    if request.method == "POST":
        bp.org_name = (request.POST.get("org_name") or "").strip()[:140]
        bp.tagline = (request.POST.get("tagline") or "").strip()[:200]
        bp.address = (request.POST.get("address") or "").strip()
        bp.phone = (request.POST.get("phone") or "").strip()[:60]
        bp.email = (request.POST.get("email") or "").strip()[:140]
        bp.reply_to_email = (request.POST.get("reply_to_email") or "").strip()[:140]
        bp.website = (request.POST.get("website") or "").strip()[:200]
        bp.tax_id = (request.POST.get("tax_id") or "").strip()[:80]
        bp.iban = (request.POST.get("iban") or "").strip()[:60]
        bp.bic = (request.POST.get("bic") or "").strip()[:30]
        bp.press_person_ref = (request.POST.get("press_person_ref") or "").strip()[:64]
        bp.press_contact = (request.POST.get("press_contact") or "").strip()
        bp.about_short = (request.POST.get("about_short") or "").strip()
        bp.email_signature = (request.POST.get("email_signature") or "").strip()
        bp.footer_text = (request.POST.get("footer_text") or "").strip()[:240]
        if request.FILES.get("logo"):
            bp.logo = request.FILES["logo"]
        elif request.POST.get("remove_logo") == "1":
            bp.logo = None

        ch_cfg = {}
        for ch, opts in DEFAULT_CHANNELS.items():
            ch_cfg[ch] = {k: bool(request.POST.get(f"ch_{ch}_{k}")) for k in opts}
        bp.channels_config_json = ch_cfg
        bp.save()
        messages.success(request, "Branding & Kanal-Einstellungen gespeichert.")
        next_url = (request.POST.get("next") or "").strip()
        if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
            return redirect(next_url)
        return redirect("design_studio:branding")

    return render(request, "design_studio/branding.html", get_branding_editor_context())


@login_required
@require_POST
def website_theme_action_view(request):
    from django.apps import apps
    from django.contrib import messages
    from .bg_media import get_user_genre_bg_map
    from .context_processors import _resolve_site_admin_theme

    if not (getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False)):
        return HttpResponse("Kein Zugriff.", status=403)
    if not apps.is_installed("site_kit"):
        return redirect("design_studio:studio")

    from site_kit.models import SiteConfig
    sc = SiteConfig.get_solo()
    action = (request.POST.get("website_theme_action") or "").strip()
    if action == "unlock":
        sc.website_theme_locked = False
        sc.save(update_fields=["website_theme_locked"])
        messages.info(request, "Webseite-Design ist wieder mit dem Admin-App-Design gekoppelt.")
    else:
        adapter = get_storage_adapter()
        default_norm = normalize_settings(DEFAULT_SETTINGS)
        site_user, admin_ts = _resolve_site_admin_theme(adapter, default_norm)
        snapshot = dict(normalize_settings(admin_ts))
        bg_map = get_user_genre_bg_map(site_user or request.user)
        gkey = snapshot.get("default_genre") or "standard"
        if gkey in bg_map:
            snapshot["custom_bg_photo_url"] = bg_map[gkey]
        sc.website_theme_json = snapshot
        sc.website_theme_locked = True
        sc.save(update_fields=["website_theme_json", "website_theme_locked"])
        messages.success(request, "Aktuelles Design für die öffentliche Webseite festgeschrieben.")
    next_url = (request.POST.get("next") or request.META.get("HTTP_REFERER") or "").strip()
    if next_url and next_url.startswith("/"):
        return redirect(next_url)
    return redirect("design_studio:studio")


def _visible_media_queryset(user, scope_filter: str = ""):
    """Return MediaAssets visible to `user` respecting private/editorial/shared scopes."""
    from django.db.models import Q
    from .models import MediaAsset
    from .permissions import user_has_role

    is_editorial = bool(user_has_role(user, "editorial"))
    is_admin = bool(getattr(user, "is_staff", False) or getattr(user, "is_superuser", False))
    sf = (scope_filter or "").strip().lower()

    if is_admin and sf == "all_admin":
        return MediaAsset.objects.all()

    if is_editorial:
        base_qs = MediaAsset.objects.filter(Q(scope__in=["editorial", "shared"]) | Q(uploaded_by=user))
    else:
        base_qs = MediaAsset.objects.filter(Q(uploaded_by=user) | Q(scope="shared"))

    if sf == "mine":
        return base_qs.filter(uploaded_by=user)
    if sf == "private":
        return base_qs.filter(scope="private", uploaded_by=user)
    if sf == "editorial" and is_editorial:
        return base_qs.filter(scope="editorial")
    if sf == "shared":
        return base_qs.filter(scope="shared")
    if sf == "pool":
        return base_qs.filter(scope__in=["editorial", "shared"] if is_editorial else ["shared"])
    return base_qs


@login_required
def media_library_view(request):
    from django.db.models import Q
    from .media_specs import (
        CARD_DISPLAY_SIZES,
        MEDIA_CATEGORY_CHOICES,
        ORIENTATIONS,
        WEBP_QUALITY,
        get_presets_for_ui,
    )
    from .models import MediaAsset
    from .permissions import user_has_role

    cat = (request.GET.get("category") or "").strip().lower()
    ori = (request.GET.get("orientation") or "").strip().lower()
    q = (request.GET.get("q") or "").strip()
    scope_filter = (request.GET.get("scope") or "").strip().lower()
    uploaded_filter = (request.GET.get("uploaded") or "").strip().lower()

    base_visible = _visible_media_queryset(request.user, "")
    qs = _visible_media_queryset(request.user, scope_filter)
    if cat:
        qs = qs.filter(category=cat)
    if ori:
        qs = qs.filter(orientation=ori)
    if uploaded_filter in ("1h", "today", "7d", "30d"):
        from datetime import timedelta
        from django.utils import timezone as dj_tz
        now = dj_tz.now()
        if uploaded_filter == "1h":
            qs = qs.filter(created_at__gte=now - timedelta(hours=1))
        elif uploaded_filter == "today":
            local_today = dj_tz.localdate(now)
            qs = qs.filter(created_at__date=local_today)
        elif uploaded_filter == "7d":
            qs = qs.filter(created_at__gte=now - timedelta(days=7))
        elif uploaded_filter == "30d":
            qs = qs.filter(created_at__gte=now - timedelta(days=30))
    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(alt_text__icontains=q)
            | Q(tags__icontains=q)
            | Q(original_filename__icontains=q)
        )
    qs = qs.order_by("-created_at")

    presets = get_presets_for_ui()
    is_media_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    return render(request, "design_studio/media_library.html", {
        "assets": qs[:120],
        "total_count": base_visible.count(),
        "filtered_count": qs.count(),
        "presets": presets,
        "presets_json": json.dumps(presets),
        "card_sizes": CARD_DISPLAY_SIZES,
        "category_choices": MEDIA_CATEGORY_CHOICES,
        "orientation_choices": ORIENTATIONS,
        "scope_choices": MediaAsset.SCOPE_CHOICES,
        "is_editorial_media_user": bool(user_has_role(request.user, "editorial")),
        "is_media_admin": is_media_admin,
        "webp_quality": WEBP_QUALITY,
        "active_category": cat,
        "active_orientation": ori,
        "active_query": q,
        "active_scope": scope_filter,
        "active_uploaded": uploaded_filter,
    })


@login_required
def media_api_list(request):
    from django.db.models import Case, IntegerField, Q, Value, When
    from .media_specs import MEDIA_PRESETS, ORIENTATION_KEYS, get_presets_for_ui
    from .models import MediaAsset

    cat = (request.GET.get("category") or "").strip().lower()
    ori = (request.GET.get("orientation") or "").strip().lower()
    q = (request.GET.get("q") or "").strip()
    scope_filter = (request.GET.get("scope") or "").strip().lower()
    relaxed = (request.GET.get("relaxed") or "").strip() in ("1", "true", "yes")
    try:
        limit = max(1, min(120, int(request.GET.get("limit", 48))))
    except (TypeError, ValueError):
        limit = 48

    qs = _visible_media_queryset(request.user, scope_filter)
    if q:
        qs = qs.filter(
            Q(title__icontains=q)
            | Q(alt_text__icontains=q)
            | Q(tags__icontains=q)
            | Q(original_filename__icontains=q)
        )

    exact_count = qs.filter(
        **({} if not (cat and cat in MEDIA_PRESETS) else {"category": cat}),
        **({} if not (ori and ori in ORIENTATION_KEYS) else {"orientation": ori}),
    ).count()

    if not relaxed:
        if cat and cat in MEDIA_PRESETS:
            qs = qs.filter(category=cat)
        if ori and ori in ORIENTATION_KEYS:
            qs = qs.filter(orientation=ori)
    else:
        # Sort exact matches first when relaxed
        whens = []
        if cat in MEDIA_PRESETS and ori in ORIENTATION_KEYS:
            whens.append(When(category=cat, orientation=ori, then=Value(0)))
        if cat in MEDIA_PRESETS:
            whens.append(When(category=cat, then=Value(1)))
        if ori in ORIENTATION_KEYS:
            whens.append(When(orientation=ori, then=Value(2)))
        if whens:
            qs = qs.annotate(
                _match_rank=Case(*whens, default=Value(3), output_field=IntegerField())
            ).order_by("_match_rank", "-created_at")

    items = [a.to_api_dict() for a in qs[:limit]]
    return JsonResponse({
        "ok": True,
        "count": len(items),
        "exact_count": exact_count,
        "items": items,
        "presets": get_presets_for_ui(),
    })


@login_required
@require_POST
def media_api_upload(request):
    from .media_pipeline import process_and_store_media

    uploaded = request.FILES.get("file") or request.FILES.get("image")
    category = (request.POST.get("category") or "cards").strip().lower()
    orientation = (request.POST.get("orientation") or "landscape").strip().lower()
    max_tier = (request.POST.get("max_tier") or "").strip().lower() or None
    auto_portrait = (request.POST.get("auto_portrait", "1")).strip().lower() not in ("0", "false", "no")
    keep_aspect = None
    if request.POST.get("keep_aspect_present") == "1" or "keep_aspect" in request.POST:
        keep_aspect = request.POST.get("keep_aspect") in ("1", "on", "true", "yes")
    crop_box = None
    raw_crop = (request.POST.get("crop_box") or "").strip()
    if raw_crop:
        try:
            parsed_crop = json.loads(raw_crop)
            if isinstance(parsed_crop, dict):
                crop_box = parsed_crop
        except (ValueError, TypeError):
            crop_box = None
    title = (request.POST.get("title") or "").strip()
    alt_text = (request.POST.get("alt_text") or "").strip()
    tags = (request.POST.get("tags") or "").strip()
    from .permissions import user_has_role
    is_editorial = bool(user_has_role(request.user, "editorial"))
    raw_scope = (request.POST.get("scope") or "").strip().lower()
    if is_editorial:
        req_scope = raw_scope if raw_scope in ("private", "editorial", "shared") else "editorial"
    else:
        req_scope = raw_scope if raw_scope in ("private", "editorial") else "private"

    try:
        asset = process_and_store_media(
            uploaded,
            category=category,
            orientation=orientation,
            max_tier=max_tier,
            auto_portrait=auto_portrait,
            keep_aspect=keep_aspect,
            crop_box=crop_box,
            title=title,
            alt_text=alt_text,
            tags=tags,
            user=request.user,
            scope=req_scope,
        )
    except ValueError as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({"ok": False, "error": f"Bildverarbeitung fehlgeschlagen: {exc}"}, status=500)

    credit = (request.POST.get("copyright_credit") or "").strip()[:180]
    lic = (request.POST.get("license_type") or "own").strip()[:24]
    rights_ok = request.POST.get("rights_confirmed") in ("1", "on", "true", "yes")
    update_fields = []
    if credit:
        asset.copyright_credit = credit
        update_fields.append("copyright_credit")
    if lic in ("own", "permission", "cc", "stock"):
        asset.license_type = lic
        update_fields.append("license_type")
    if rights_ok:
        from django.utils import timezone
        asset.rights_confirmed_by = request.user
        asset.rights_confirmed_at = timezone.now()
        update_fields.extend(["rights_confirmed_by", "rights_confirmed_at"])
    if update_fields:
        asset.save(update_fields=update_fields)

    return JsonResponse({"ok": True, "asset": asset.to_api_dict()}, status=201)


@login_required
@require_POST
def media_api_preview(request):
    """Return a lightweight WebP preview for formats browsers cannot decode natively (e.g. HEIC/HEIF/HIF/TIFF)."""
    from .media_pipeline import render_preview_webp

    uploaded = request.FILES.get("file") or request.FILES.get("image")
    try:
        webp_bytes = render_preview_webp(uploaded, max_dim=480)
    except ValueError as exc:
        return JsonResponse({"ok": False, "error": str(exc)}, status=400)
    except Exception as exc:
        return JsonResponse({"ok": False, "error": f"Vorschau fehlgeschlagen: {exc}"}, status=500)
    resp = HttpResponse(webp_bytes, content_type="image/webp")
    resp["Cache-Control"] = "no-store"
    return resp


@login_required
@require_POST
def media_api_update(request, pk):
    from django.shortcuts import get_object_or_404
    from .models import MediaAsset

    asset = get_object_or_404(MediaAsset, pk=pk)
    from .permissions import user_has_role
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    is_editorial = bool(user_has_role(request.user, "editorial"))
    if not is_admin and asset.uploaded_by_id != request.user.id:
        return JsonResponse({"ok": False, "error": "Keine Berechtigung."}, status=403)

    update_fields = ["updated_at"]
    if "title" in request.POST:
        asset.title = (request.POST.get("title") or "").strip()[:160]
        update_fields.append("title")
    if "alt_text" in request.POST:
        asset.alt_text = (request.POST.get("alt_text") or "").strip()[:240]
        update_fields.append("alt_text")
    if "tags" in request.POST:
        asset.tags = (request.POST.get("tags") or "").strip()[:240]
        update_fields.append("tags")
    if "scope" in request.POST:
        new_scope = (request.POST.get("scope") or "").strip().lower()
        allowed_scopes = ("private", "editorial", "shared") if is_editorial else ("private", "editorial")
        if new_scope in allowed_scopes:
            asset.scope = new_scope
            update_fields.append("scope")
    asset.save(update_fields=update_fields)
    new_slug = (request.POST.get("filename_slug") or "").strip()
    if new_slug:
        from .media_pipeline import rename_media_asset
        try:
            rename_media_asset(asset, new_slug)
        except Exception:
            pass
    return JsonResponse({"ok": True, "asset": asset.to_api_dict()})


@login_required
@require_POST
def media_api_delete(request, pk):
    from django.shortcuts import get_object_or_404
    from .models import MediaAsset

    asset = get_object_or_404(MediaAsset, pk=pk)
    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    if not is_admin and asset.uploaded_by_id != request.user.id:
        return JsonResponse({"ok": False, "error": "Keine Berechtigung."}, status=403)
    asset.delete()
    return JsonResponse({"ok": True})


@login_required
@require_POST
def media_api_bulk_delete(request):
    """Admin-only bulk delete for MediaAsset items (deletes each asset so files/derivatives are cleaned up)."""
    from .models import MediaAsset

    is_admin = bool(getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False))
    if not is_admin:
        return JsonResponse({"ok": False, "error": "Nur Administratoren dürfen Bilder gesammelt löschen."}, status=403)

    raw_ids = request.POST.getlist("ids")
    if not raw_ids and request.body:
        try:
            payload = json.loads(request.body.decode("utf-8"))
            if isinstance(payload, dict) and isinstance(payload.get("ids"), list):
                raw_ids = [str(x) for x in payload["ids"]]
        except Exception:
            pass

    clean_ids = [str(x).strip() for x in raw_ids if str(x).strip()]
    if not clean_ids:
        return JsonResponse({"ok": False, "error": "Keine Bilder ausgewählt."}, status=400)

    deleted_ids = []
    for asset in MediaAsset.objects.filter(pk__in=clean_ids):
        aid = str(asset.id)
        asset.delete()
        deleted_ids.append(aid)

    return JsonResponse({"ok": True, "deleted": len(deleted_ids), "deleted_ids": deleted_ids})


@login_required
@require_POST
def features_save_view(request):
    """Save runtime business profile & feature toggles without restart or data loss."""
    from django.contrib import messages
    from django.shortcuts import redirect
    from django.utils.http import url_has_allowed_host_and_scheme
    from .features import _get_registered_specs, save_feature_overrides

    if not (getattr(request.user, "is_staff", False) or getattr(request.user, "is_superuser", False)):
        return HttpResponse("Nur Administratoren dürfen Funktions-Schalter ändern.", status=403)

    app_profile = (request.POST.get("app_profile") or "").strip().lower()
    apply_defaults = request.POST.get("apply_profile_defaults") in ("1", "on", "true")
    toggles = {}
    if not apply_defaults:
        from django.apps import apps
        for spec in _get_registered_specs():
            kit = str(spec.get("kit") or "").strip()
            if kit and not apps.is_installed(kit):
                continue
            key = spec["key"]
            toggles[key] = request.POST.get(f"feature_{key}") in ("1", "on", "true")

    res = save_feature_overrides(
        profile=app_profile or None,
        toggles=None if apply_defaults else toggles,
        apply_profile_defaults=apply_defaults,
    )
    if apply_defaults:
        messages.success(
            request,
            f"App-Profil „{res['profile']}“ und zugehörige Funktions-Voreinstellungen wurden übernommen.",
        )
    else:
        messages.success(request, "App-Profil & Funktions-Schalter gespeichert.")

    next_url = (request.POST.get("next") or "").strip()
    if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
        return redirect(next_url)
    return redirect("design_studio:studio")
