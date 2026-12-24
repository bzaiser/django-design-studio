"""Template tags for Design Studio central responsive media & format presets."""
from __future__ import annotations

from django import template

from ..media_specs import (
    CARD_DISPLAY_SIZES,
    MEDIA_PRESETS,
    WEBP_QUALITY,
    get_presets_for_ui,
    normalize_category,
    resolve_card_tier,
)
from ..models import MediaAsset

register = template.Library()

CARD_SIZES_ATTR = {
    "xs": "(max-width: 575.98px) 50vw, 240px",
    "s": "(max-width: 575.98px) 100vw, (max-width: 991.98px) 50vw, 360px",
    "sm": "(max-width: 575.98px) 100vw, (max-width: 991.98px) 50vw, 360px",
    "m": "(max-width: 767.98px) 100vw, (max-width: 1199.98px) 50vw, 600px",
    "md": "(max-width: 767.98px) 100vw, (max-width: 1199.98px) 50vw, 600px",
    "l": "(max-width: 767.98px) 100vw, 800px",
    "lg": "(max-width: 767.98px) 100vw, 800px",
    "xl": "(max-width: 767.98px) 100vw, 1200px",
    "full": "100vw",
}


@register.simple_tag
def get_media_presets():
    return get_presets_for_ui()


@register.simple_tag
def get_card_display_sizes():
    return CARD_DISPLAY_SIZES


@register.simple_tag
def get_webp_quality():
    return WEBP_QUALITY


@register.inclusion_tag("design_studio/components/responsive_picture.html")
def ds_picture(
    source=None,
    *,
    fallback_url: str = "",
    category: str = "cards",
    size: str = "m",
    alt: str = "",
    css_class: str = "img-fluid",
    picture_class: str = "",
    style: str = "",
    mobile_asset=None,
    sizes: str = "",
    prefer_thumb: bool = False,
    art_direction: bool = True,
):
    """Render standardized responsive <picture> / <img> for MediaAsset or legacy URL.

    - Hero/Banner/Page-BG: <picture> with <source media="(max-width: 767.98px)"> portrait variant
    - Cards: srcset (sm/md/lg) + sizes + tier-matched src
    - Hero: fetchpriority="high" & loading="eager"; all others: loading="lazy"
    - Explicit width/height attributes to prevent CLS
    """
    cat = normalize_category(category)
    asset = source if isinstance(source, MediaAsset) else None
    plain_url = ""
    if asset is None:
        if isinstance(source, str):
            plain_url = source.strip()
        elif hasattr(source, "url"):
            try:
                plain_url = source.url
            except Exception:
                plain_url = ""
    if not asset and not plain_url and fallback_url:
        plain_url = str(fallback_url).strip()

    is_hero = cat == "hero"
    loading = "eager" if is_hero else "lazy"
    fetchpriority = "high" if is_hero else ""

    ctx = {
        "has_media": False,
        "use_picture": False,
        "portrait_url": "",
        "portrait_width": "",
        "portrait_height": "",
        "src": "",
        "srcset": "",
        "sizes": sizes or "",
        "width": "",
        "height": "",
        "alt": alt or "",
        "css_class": css_class or "",
        "picture_class": picture_class or "",
        "style": style or "",
        "loading": loading,
        "fetchpriority": fetchpriority,
    }

    if asset is not None:
        ctx["has_media"] = True
        if not ctx["alt"]:
            ctx["alt"] = asset.alt_text or asset.title or ""

        if prefer_thumb and asset.category == "gallery":
            v = asset.get_variant("thumb")
            ctx["src"] = v.get("url") or asset.url
            ctx["width"] = v.get("width") or asset.width or ""
            ctx["height"] = v.get("height") or asset.height or ""
            return ctx

        if asset.category == "cards":
            tier = resolve_card_tier(size)
            v = asset.get_variant(tier)
            ctx["src"] = v.get("url") or asset.url
            ctx["width"] = v.get("width") or asset.width or ""
            ctx["height"] = v.get("height") or asset.height or ""
            srcset = asset.get_srcset()
            if srcset:
                ctx["srcset"] = srcset
                ctx["sizes"] = sizes or CARD_SIZES_ATTR.get((size or "m").lower(), CARD_SIZES_ATTR["m"])
            return ctx

        # Art-direction categories (hero, banner, page_bg)
        ctx["src"] = asset.url
        ctx["width"] = asset.width or ""
        ctx["height"] = asset.height or ""

        pv = None
        if isinstance(mobile_asset, MediaAsset):
            pv = {
                "url": mobile_asset.url,
                "width": mobile_asset.width,
                "height": mobile_asset.height,
            }
        elif art_direction and (
            MEDIA_PRESETS.get(cat, {}).get("art_direction")
            or MEDIA_PRESETS.get(asset.category, {}).get("art_direction")
        ):
            pv = asset.get_portrait_variant()

        if pv and pv.get("url"):
            ctx["use_picture"] = True
            ctx["portrait_url"] = pv["url"]
            ctx["portrait_width"] = pv.get("width") or ""
            ctx["portrait_height"] = pv.get("height") or ""
        return ctx

    if plain_url:
        ctx["has_media"] = True
        ctx["src"] = plain_url
    return ctx
