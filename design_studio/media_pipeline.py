"""Pillow-based central image upload, EXIF transpose, aspect crop & WebP pipeline."""
from __future__ import annotations

from io import BytesIO
import os
import re
import uuid

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage

from .media_specs import (
    ALLOWED_INPUT_FORMATS,
    CARD_TIER_ORDER,
    MAX_UPLOAD_BYTES,
    MEDIA_PRESETS,
    WEBP_METHOD,
    WEBP_QUALITY,
    get_preset_spec,
    normalize_category,
    normalize_orientation,
)


def _compute_no_upscale_size(src_w: int, src_h: int, target_w: int, target_h: int) -> tuple[int, int]:
    """Compute crop/fit dimensions matching target aspect ratio without ever upscaling."""
    if src_w <= 0 or src_h <= 0:
        raise ValueError("Ungültige Bildmaße.")
    if src_w >= target_w and src_h >= target_h:
        return int(target_w), int(target_h)

    target_ratio = target_w / target_h
    src_ratio = src_w / src_h

    if src_ratio >= target_ratio:
        # Source is wider than target aspect: height is the limiting factor
        max_h = min(src_h, target_h)
        max_w = max(1, int(round(max_h * target_ratio)))
        if max_w > src_w:
            max_w = src_w
            max_h = max(1, int(round(max_w / target_ratio)))
    else:
        # Source is taller than target aspect: width is the limiting factor
        max_w = min(src_w, target_w)
        max_h = max(1, int(round(max_w / target_ratio)))
        if max_h > src_h:
            max_h = src_h
            max_w = max(1, int(round(max_h * target_ratio)))

    return max(1, int(max_w)), max(1, int(max_h))


_HEIF_REGISTERED = False


def ensure_heif_registered() -> bool:
    """Register pillow-heif openers (HEIC/HEIF/HIF + AVIF, incl. 10-/12-Bit HDR) once."""
    global _HEIF_REGISTERED
    if _HEIF_REGISTERED:
        return True
    try:
        import pillow_heif
        pillow_heif.register_heif_opener()
        if hasattr(pillow_heif, "register_avif_opener"):
            pillow_heif.register_avif_opener()
        _HEIF_REGISTERED = True
        return True
    except Exception:
        return False


def _prepare_image_mode(img):
    """Normalize Pillow image mode (incl. 10-/12-/16-Bit HDR & Display-P3 ICC) to 8-bit RGB/RGBA."""
    from PIL import Image

    # Convert 16-bit / HDR / float modes cleanly to 8-bit before WebP encoding
    if img.mode in ("I;16", "I;16B", "I;16L", "I;16N"):
        img = img.point(lambda i: i * (1.0 / 256.0)).convert("L").convert("RGB")
    elif img.mode in ("RGB;16", "RGBA;16"):
        img = img.convert("RGBA" if "A" in img.mode else "RGB")
    elif img.mode in ("I", "F"):
        img = img.convert("RGB")
    elif img.mode == "P":
        if "transparency" in img.info:
            img = img.convert("RGBA")
        else:
            img = img.convert("RGB")
    elif img.mode in ("LA", "PA"):
        img = img.convert("RGBA")
    elif img.mode not in ("RGB", "RGBA"):
        img = img.convert("RGB")

    # Convert embedded wide-gamut ICC profile (e.g. Apple Display P3) to sRGB if present
    icc = img.info.get("icc_profile")
    if icc:
        try:
            from PIL import ImageCms
            src_prof = ImageCms.ImageCmsProfile(BytesIO(icc))
            srgb_prof = ImageCms.createProfile("sRGB")
            out_mode = "RGBA" if img.mode == "RGBA" else "RGB"
            img = ImageCms.profileToProfile(img, src_prof, srgb_prof, outputMode=out_mode)
        except Exception:
            pass
    return img


def _humanize_decode_error(exc: Exception) -> str:
    msg = str(exc or "")
    low = msg.lower()
    if any(k in low for k in ("unexpected end of file", "iloc box", "outside of file bounds", "truncated", "broken data stream", "corrupt")):
        return (
            "Bilddatei ist unvollständig oder beschädigt (z. B. abgebrochener Kopiervorgang, "
            "USB-Stick oder nicht geladener iCloud-Platzhalter). Bitte Original erneut exportieren."
        )
    return f"Bilddatei konnte nicht gelesen werden ({msg[:140]})."


def render_preview_webp(uploaded_file, max_dim: int = 480) -> bytes:
    """Decode any supported image (incl. HEIC/HEIF/HIF/AVIF/TIFF) in memory and return a small WebP preview."""
    from PIL import Image, ImageOps, UnidentifiedImageError

    ensure_heif_registered()
    if uploaded_file is None:
        raise ValueError("Keine Bilddatei ausgewählt.")
    if hasattr(uploaded_file, "seek"):
        try:
            uploaded_file.seek(0)
        except Exception:
            pass
    raw_bytes = uploaded_file.read(MAX_UPLOAD_BYTES + 1)
    if not raw_bytes or len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError("Datei leer oder zu groß (max. 20 MB).")
    try:
        src_img = Image.open(BytesIO(raw_bytes))
        src_fmt = (src_img.format or "").upper()
        if src_fmt not in ALLOWED_INPUT_FORMATS:
            raise ValueError(f"Nicht unterstütztes Bildformat ({src_fmt or 'unbekannt'}).")
        if getattr(src_img, "n_frames", 1) > 1:
            try:
                src_img.seek(0)
            except Exception:
                pass
        src_img.load()
        img = ImageOps.exif_transpose(src_img)
    except UnidentifiedImageError as exc:
        raise ValueError("Datei konnte nicht als gültiges Bild gelesen werden.") from exc
    except Exception as exc:
        if isinstance(exc, ValueError) and str(exc).startswith("Nicht unterstütztes Bildformat"):
            raise
        raise ValueError(_humanize_decode_error(exc)) from exc

    img = _prepare_image_mode(img)
    img.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
    buf = BytesIO()
    img.save(buf, format="WEBP", quality=78, method=4)
    return buf.getvalue()


def _resolve_global_media_defaults() -> tuple[int, bool]:
    """Read global media_webp_quality and media_keep_aspect from site admin theme settings."""
    try:
        from .context_processors import _resolve_site_admin_theme
        from .engine import DEFAULT_SETTINGS, normalize_settings
        from .storage import get_storage_adapter
        _, site_ts = _resolve_site_admin_theme(get_storage_adapter(), normalize_settings(DEFAULT_SETTINGS))
        q = int(site_ts.get("media_webp_quality", WEBP_QUALITY))
        if q not in (75, 82, 90):
            q = WEBP_QUALITY
        return q, bool(site_ts.get("media_keep_aspect", False))
    except Exception:
        return WEBP_QUALITY, False


def _encode_variant(
    img,
    target_w: int,
    target_h: int,
    *,
    keep_aspect: bool = False,
    quality: int = WEBP_QUALITY,
) -> tuple[bytes, int, int]:
    """Scale (and optionally center-crop) without ever upscaling, then encode as WebP."""
    from PIL import Image, ImageOps

    if keep_aspect:
        bound_w = min(img.width, int(target_w))
        bound_h = min(img.height, int(target_h))
        fitted = ImageOps.contain(
            img,
            (max(1, bound_w), max(1, bound_h)),
            method=Image.Resampling.LANCZOS,
        )
        out_w, out_h = fitted.width, fitted.height
    else:
        out_w, out_h = _compute_no_upscale_size(img.width, img.height, target_w, target_h)
        fitted = ImageOps.fit(
            img,
            (out_w, out_h),
            method=Image.Resampling.LANCZOS,
            centering=(0.5, 0.5),
        )
    fitted = _prepare_image_mode(fitted)
    buf = BytesIO()
    fitted.save(buf, format="WEBP", quality=int(quality), method=WEBP_METHOD)
    data = buf.getvalue()
    return data, out_w, out_h


_UGLY_NAME_RE = re.compile(
    r"^(?:gemini[_\-\s]*generated[_\-\s]*image|whatsapp[_\-\s]*image|img|pxl|dsc|dcim|screenshot|bildschirmfoto|photo|image|unnamed)[_\-\s0-9a-z]*$",
    re.I,
)


def clean_media_slug(raw_name: str, fallback: str = "bild") -> str:
    from django.utils.text import slugify
    stem = os.path.splitext(os.path.basename(str(raw_name or "")))[0].strip()
    if not stem or _UGLY_NAME_RE.match(stem) or re.fullmatch(r"[0-9a-f_\-\s]+", stem, re.I):
        return slugify(fallback)[:48] or "bild"
    sl = slugify(stem)[:48].strip("-")
    return sl or (slugify(fallback)[:48] or "bild")


def _build_filename(category: str, orientation: str, tier: str, width: int, height: int, short_id: str, slug: str = "") -> str:
    safe_tier = re.sub(r"[^a-z0-9_]+", "", tier.lower()) or "std"
    prefix = re.sub(r"[^a-z0-9\-]+", "", (slug or "").lower())[:48].strip("-") or "img"
    return f"design_studio/media/img/{prefix}-{short_id}-{safe_tier}-{width}x{height}.webp"


def rename_media_asset(asset, new_slug: str) -> bool:
    from django.utils.text import slugify
    sl = slugify(os.path.splitext(str(new_slug or ""))[0])[:48].strip("-")
    if not sl:
        return False
    short_id = asset.id.hex[:8]
    variants = dict(asset.variants_json or {})
    new_primary = ""
    old_primary = str(asset.file.name) if asset.file else ""

    for tkey, vinfo in list(variants.items()):
        if not isinstance(vinfo, dict) or not vinfo.get("path"):
            continue
        old_path = str(vinfo["path"])
        w = int(vinfo.get("width") or asset.width or 0)
        h = int(vinfo.get("height") or asset.height or 0)
        new_rel = _build_filename(asset.category, asset.orientation, tkey, w, h, short_id, slug=sl)
        if old_path == new_rel:
            if old_path == old_primary:
                new_primary = old_path
            continue
        if default_storage.exists(old_path):
            with default_storage.open(old_path, "rb") as f:
                data = f.read()
            saved_path, url = _save_bytes(new_rel, data)
            try:
                default_storage.delete(old_path)
            except Exception:
                pass
            vinfo = dict(vinfo)
            vinfo["path"] = saved_path
            vinfo["url"] = url
            variants[tkey] = vinfo
            if old_path == old_primary:
                new_primary = saved_path

    if not new_primary and old_primary and default_storage.exists(old_primary):
        ext = os.path.splitext(old_primary)[1].lower() or ".webp"
        new_rel = f"design_studio/media/img/{sl}-{short_id}{ext}"
        if old_primary != new_rel:
            with default_storage.open(old_primary, "rb") as f:
                data = f.read()
            saved_path, _ = _save_bytes(new_rel, data)
            try:
                default_storage.delete(old_primary)
            except Exception:
                pass
            new_primary = saved_path

    if new_primary:
        asset.file.name = new_primary
    asset.variants_json = variants
    asset.save(update_fields=["file", "variants_json", "updated_at"])
    return True


def _save_bytes(rel_path: str, data: bytes) -> tuple[str, str]:
    saved_path = default_storage.save(rel_path, ContentFile(data))
    url = default_storage.url(saved_path)
    return saved_path, url


def _apply_normalized_crop(img, crop_box: dict | None):
    """Apply a validated normalized crop rectangle {x, y, w, h} in [0..1] to an EXIF-oriented Pillow image."""
    if not isinstance(crop_box, dict):
        return img
    try:
        x = float(crop_box.get("x", 0.0))
        y = float(crop_box.get("y", 0.0))
        w = float(crop_box.get("w", 1.0))
        h = float(crop_box.get("h", 1.0))
    except (TypeError, ValueError):
        return img
    if w <= 0.01 or h <= 0.01:
        return img
    x = max(0.0, min(0.99, x))
    y = max(0.0, min(0.99, y))
    w = max(0.01, min(1.0 - x, w))
    h = max(0.01, min(1.0 - y, h))
    x0 = max(0, min(img.width - 1, int(round(x * img.width))))
    y0 = max(0, min(img.height - 1, int(round(y * img.height))))
    x1 = max(x0 + 1, min(img.width, int(round((x + w) * img.width))))
    y1 = max(y0 + 1, min(img.height, int(round((y + h) * img.height))))
    if x0 == 0 and y0 == 0 and x1 == img.width and y1 == img.height:
        return img
    return img.crop((x0, y0, x1, y1))


def process_and_store_media(
    uploaded_file,
    *,
    category: str = "cards",
    orientation: str = "landscape",
    max_tier: str | None = None,
    auto_portrait: bool = True,
    keep_aspect: bool | None = None,
    quality: int | None = None,
    crop_box: dict | None = None,
    title: str = "",
    alt_text: str = "",
    tags: str = "",
    user=None,
    scope: str | None = None,
):
    """Validate, EXIF-transpose, crop/scale, encode to WebP, and create a MediaAsset."""
    from PIL import Image, ImageOps, UnidentifiedImageError
    from .models import MediaAsset
    from .permissions import user_has_role

    valid_scopes = {"private", "editorial", "shared"}
    resolved_scope = (scope or "").strip().lower()
    if resolved_scope not in valid_scopes:
        if user and getattr(user, "is_authenticated", False) and not user_has_role(user, "editorial"):
            resolved_scope = "private"
        else:
            resolved_scope = "editorial"

    if uploaded_file is None:
        raise ValueError("Keine Bilddatei ausgewählt.")

    size = getattr(uploaded_file, "size", None)
    if size is not None and size > MAX_UPLOAD_BYTES:
        mb = size / (1024 * 1024)
        raise ValueError(f"Datei zu groß ({mb:.1f} MB) — maximal {MAX_UPLOAD_BYTES // (1024 * 1024)} MB erlaubt.")

    if hasattr(uploaded_file, "seek"):
        try:
            uploaded_file.seek(0)
        except Exception:
            pass
    raw_bytes = uploaded_file.read(MAX_UPLOAD_BYTES + 1)
    if not raw_bytes:
        raise ValueError("Die hochgeladene Datei ist leer.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(f"Datei zu groß — maximal {MAX_UPLOAD_BYTES // (1024 * 1024)} MB erlaubt.")

    orig_name = os.path.basename(getattr(uploaded_file, "name", "") or "bild")[:180]
    ctype = (getattr(uploaded_file, "content_type", "") or "").lower()
    head_txt = raw_bytes[:512].decode("utf-8", errors="ignore").lower()
    if orig_name.lower().endswith(".svg") or "svg" in ctype or "<svg" in head_txt:
        svg_text = raw_bytes.decode("utf-8", errors="ignore")
        if "<svg" not in svg_text.lower():
            raise ValueError("Die SVG-Datei enthält kein gültiges <svg>-Element.")
        # Sanitize SVG (XSS protection: strip scripts, foreignObject, event handlers, javascript: URIs)
        svg_text = re.sub(r"<\s*(?:script|foreignobject)[^>]*>.*?<\s*/\s*(?:script|foreignobject)\s*>", "", svg_text, flags=re.I | re.S)
        svg_text = re.sub(r"<\s*(?:script|foreignobject)[^>]*/\s*>", "", svg_text, flags=re.I)
        svg_text = re.sub(r"\s+on[a-z]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+)", "", svg_text, flags=re.I)
        svg_text = re.sub(r"(?:href|xlink:href)\s*=\s*([\"'])\s*javascript:[^\"']*\1", "", svg_text, flags=re.I)
        clean_svg = svg_text.encode("utf-8")
        # Extract dimensions from viewBox or width/height
        svg_w, svg_h = 800, 600
        vb_m = re.search(r'viewBox\s*=\s*["\']\s*[\d.\-]+\s+[\d.\-]+\s+([\d.]+)\s+([\d.]+)', svg_text, flags=re.I)
        if vb_m:
            try:
                svg_w = max(1, int(float(vb_m.group(1))))
                svg_h = max(1, int(float(vb_m.group(2))))
            except Exception:
                pass
        cat = normalize_category(category)
        ori = normalize_orientation(orientation)
        asset_uuid = uuid.uuid4()
        short_id = asset_uuid.hex[:8]
        clean_title = (title or "").strip()[:160] or (os.path.splitext(orig_name)[0].replace("_", " ").replace("-", " ").strip()[:160] or "Grafik")
        file_slug = clean_media_slug(title or orig_name, fallback=cat or "grafik")
        clean_alt = (alt_text or "").strip()[:240] or clean_title
        clean_tags = (tags or "").strip()[:240]
        rel = f"design_studio/media/{cat}/{file_slug}-{short_id}.svg"
        saved_path, url = _save_bytes(rel, clean_svg)
        v_entry = {"path": saved_path, "url": url, "width": svg_w, "height": svg_h, "size": len(clean_svg)}
        return MediaAsset.objects.create(
            id=asset_uuid,
            title=clean_title,
            alt_text=clean_alt,
            tags=clean_tags,
            category=cat,
            orientation=ori,
            original_filename=orig_name,
            file=saved_path,
            width=svg_w,
            height=svg_h,
            file_size=len(clean_svg),
            mime_type="image/svg+xml",
            variants_json={"std": v_entry, "md": v_entry, "lg": v_entry, "thumb": v_entry},
            uploaded_by=user if (user and getattr(user, "is_authenticated", False)) else None,
            scope=resolved_scope,
        )

    ensure_heif_registered()
    try:
        src_img = Image.open(BytesIO(raw_bytes))
        src_fmt = (src_img.format or "").upper()
        if src_fmt not in ALLOWED_INPUT_FORMATS:
            raise ValueError(
                f"Nicht unterstütztes Bildformat ({src_fmt or 'unbekannt'}). Erlaubt sind JPG, MPO, PNG, WebP, GIF, HEIC/HEIF/HIF, AVIF, BMP, TIFF und SVG."
            )
        if getattr(src_img, "n_frames", 1) > 1:
            try:
                src_img.seek(0)
            except Exception:
                pass
        src_img.load()
        img = ImageOps.exif_transpose(src_img)
    except UnidentifiedImageError as exc:
        raise ValueError("Die Datei konnte nicht als gültiges Bild (JPG, PNG, WebP, HEIC/AVIF, GIF, BMP, TIFF, SVG) gelesen werden.") from exc
    except Exception as exc:
        if isinstance(exc, ValueError) and str(exc).startswith("Nicht unterstütztes Bildformat"):
            raise
        raise ValueError(_humanize_decode_error(exc)) from exc

    # 1. Normalize HDR/ICC to 8-bit sRGB
    img = _prepare_image_mode(img)

    cat = normalize_category(category)
    raw_ori = (orientation or "landscape").strip().lower()
    if raw_ori == "auto":
        if img.width > img.height * 1.08:
            ori = "landscape"
        elif img.height > img.width * 1.08:
            ori = "portrait"
        else:
            ori = "square"
    else:
        ori = normalize_orientation(raw_ori)
    def_quality, def_keep_aspect = _resolve_global_media_defaults()
    eff_quality = int(quality) if quality in (75, 82, 90) else def_quality
    eff_keep_aspect = def_keep_aspect if keep_aspect is None else bool(keep_aspect)
    if crop_box and not eff_keep_aspect:
        img = _apply_normalized_crop(img, crop_box)
    asset_uuid = uuid.uuid4()
    short_id = asset_uuid.hex[:8]
    orig_name = os.path.basename(getattr(uploaded_file, "name", "") or "bild")[:180]
    clean_title = (title or "").strip()[:160]
    if not clean_title:
        clean_title = os.path.splitext(orig_name)[0].replace("_", " ").replace("-", " ").strip()[:160] or "Bild"
    file_slug = clean_media_slug(title or orig_name, fallback=cat or "bild")
    clean_alt = (alt_text or "").strip()[:240] or clean_title
    clean_tags = (tags or "").strip()[:240]

    variants: dict[str, dict] = {}
    primary_path = ""
    primary_w = 0
    primary_h = 0
    primary_size = 0

    if cat == "cards":
        # Generate multi-tier derivatives (sm, md, lg), optionally capped by max_tier
        max_idx = len(CARD_TIER_ORDER) - 1
        if max_tier and max_tier.strip().lower() in CARD_TIER_ORDER:
            max_idx = CARD_TIER_ORDER.index(max_tier.strip().lower())
        tiers_to_build = CARD_TIER_ORDER[: max_idx + 1]

        for tkey in tiers_to_build:
            spec = get_preset_spec("cards", ori, tkey)
            data, w, h = _encode_variant(img, spec["width"], spec["height"], keep_aspect=eff_keep_aspect, quality=eff_quality)
            rel = _build_filename(cat, ori, tkey, w, h, short_id, slug=file_slug)
            saved_path, url = _save_bytes(rel, data)
            variants[tkey] = {
                "path": saved_path,
                "url": url,
                "width": w,
                "height": h,
                "size": len(data),
            }
            # Largest generated tier becomes primary file
            primary_path = saved_path
            primary_w = w
            primary_h = h
            primary_size = len(data)

    elif cat == "gallery":
        # Generate 600x600 square thumbnail + full lightbox view
        thumb_spec = get_preset_spec("gallery", "square", "thumb")
        t_data, tw, th = _encode_variant(img, thumb_spec["width"], thumb_spec["height"], keep_aspect=False, quality=eff_quality)
        t_rel = _build_filename(cat, "square", "thumb", tw, th, short_id, slug=file_slug)
        t_path, t_url = _save_bytes(t_rel, t_data)
        variants["thumb"] = {
            "path": t_path,
            "url": t_url,
            "width": tw,
            "height": th,
            "size": len(t_data),
        }

        full_spec = get_preset_spec("gallery", ori)
        f_data, fw, fh = _encode_variant(img, full_spec["width"], full_spec["height"], keep_aspect=eff_keep_aspect, quality=eff_quality)
        f_rel = _build_filename(cat, ori, "full", fw, fh, short_id, slug=file_slug)
        f_path, f_url = _save_bytes(f_rel, f_data)
        variants["full"] = {
            "path": f_path,
            "url": f_url,
            "width": fw,
            "height": fh,
            "size": len(f_data),
        }
        primary_path, primary_w, primary_h, primary_size = f_path, fw, fh, len(f_data)

    else:
        spec = get_preset_spec(cat, ori)
        data, w, h = _encode_variant(img, spec["width"], spec["height"], keep_aspect=eff_keep_aspect, quality=eff_quality)
        rel = _build_filename(cat, ori, "std", w, h, short_id, slug=file_slug)
        saved_path, url = _save_bytes(rel, data)
        variants["std"] = {
            "path": saved_path,
            "url": url,
            "width": w,
            "height": h,
            "size": len(data),
        }
        primary_path, primary_w, primary_h, primary_size = saved_path, w, h, len(data)

        # Optional automatic portrait derivative for < 768px Art Direction
        if auto_portrait and MEDIA_PRESETS[cat].get("art_direction") and ori == "landscape":
            p_spec = get_preset_spec(cat, "portrait")
            p_data, pw, ph = _encode_variant(img, p_spec["width"], p_spec["height"], keep_aspect=eff_keep_aspect, quality=eff_quality)
            p_rel = _build_filename(cat, "portrait", "mobile", pw, ph, short_id, slug=file_slug)
            p_path, p_url = _save_bytes(p_rel, p_data)
            variants["portrait"] = {
                "path": p_path,
                "url": p_url,
                "width": pw,
                "height": ph,
                "size": len(p_data),
            }

    asset = MediaAsset.objects.create(
        id=asset_uuid,
        title=clean_title,
        alt_text=clean_alt,
        tags=clean_tags,
        category=cat,
        orientation=ori,
        original_filename=orig_name,
        file=primary_path,
        width=primary_w,
        height=primary_h,
        file_size=primary_size,
        mime_type="image/webp",
        variants_json=variants,
        uploaded_by=user if (user and getattr(user, "is_authenticated", False)) else None,
        scope=resolved_scope,
    )
    return asset
