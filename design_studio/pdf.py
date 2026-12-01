"""Central, crash-proof PDF rendering & WebP/RGBA-safe image resolver for all Baukasten kits.

- Resolves /media/ and /static/ URIs to local filesystem paths.
- Automatically converts WebP and RGBA/palette PNG images to ReportLab-compatible RGB JPEGs
  in a deterministic temp cache so xhtml2pdf never crashes with HTTP 500.
- Always catches all xhtml2pdf/ReportLab exceptions and falls back cleanly to print-ready HTML.
"""
from __future__ import annotations

import hashlib
from io import BytesIO
import logging
import os
import tempfile

from django.conf import settings
from django.contrib.staticfiles import finders
from django.http import HttpResponse
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)

_CONVERT_EXTS = {".webp", ".png", ".gif", ".bmp", ".tif", ".tiff"}


def _ensure_reportlab_safe_image(path: str) -> str:
    """Convert WebP/alpha/unsupported raster images to a cached RGB JPEG for ReportLab/xhtml2pdf."""
    if not path or not os.path.isfile(path):
        return path
    ext = os.path.splitext(path)[1].lower()
    if ext == ".svg":
        # ReportLab cannot embed raw SVG via ImageReader; return empty to skip gracefully
        return ""
    if ext not in _CONVERT_EXTS:
        return path
    try:
        from PIL import Image, ImageOps

        st = os.stat(path)
        key = hashlib.sha256(f"{path}:{st.st_mtime_ns}:{st.st_size}".encode("utf-8")).hexdigest()[:20]
        cache_dir = os.path.join(tempfile.gettempdir(), "ds_pdf_img_cache")
        os.makedirs(cache_dir, exist_ok=True)
        out_path = os.path.join(cache_dir, f"{key}.jpg")
        if os.path.isfile(out_path):
            return out_path

        with Image.open(path) as img:
            img = ImageOps.exif_transpose(img)
            if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
                rgba = img.convert("RGBA")
                bg = Image.new("RGB", rgba.size, (255, 255, 255))
                bg.paste(rgba, mask=rgba.split()[-1])
                rgb = bg
            else:
                rgb = img.convert("RGB")
            rgb.save(out_path, format="JPEG", quality=88, optimize=True)
        return out_path
    except Exception as exc:
        logger.warning("design_studio.pdf: image conversion failed for %s: %s", path, exc)
        return path


def pdf_link_callback(uri: str, rel: str = "") -> str:
    """Resolve /media/ and /static/ URIs to ReportLab-safe local filesystem paths."""
    if not uri:
        return uri
    clean_uri = uri.split("?", 1)[0].split("#", 1)[0]
    if clean_uri.startswith(("http://", "https://", "data:")):
        return uri

    resolved = ""
    if os.path.isfile(clean_uri):
        resolved = clean_uri
    else:
        media_url = getattr(settings, "MEDIA_URL", "/media/") or "/media/"
        media_root = getattr(settings, "MEDIA_ROOT", "")
        if media_root and clean_uri.startswith(media_url):
            rel_path = clean_uri[len(media_url):].lstrip("/\\")
            cand = os.path.join(str(media_root), rel_path)
            if os.path.isfile(cand):
                resolved = cand

        if not resolved:
            static_url = getattr(settings, "STATIC_URL", "/static/") or "/static/"
            static_root = getattr(settings, "STATIC_ROOT", "")
            if clean_uri.startswith(static_url):
                rel_path = clean_uri[len(static_url):].lstrip("/\\")
                if static_root:
                    cand = os.path.join(str(static_root), rel_path)
                    if os.path.isfile(cand):
                        resolved = cand
                if not resolved:
                    found = finders.find(rel_path)
                    if found:
                        resolved = found[0] if isinstance(found, (list, tuple)) else found

    if resolved:
        return _ensure_reportlab_safe_image(resolved)
    return uri


def render_pdf_response(
    template_name: str,
    context: dict,
    filename: str = "dokument.pdf",
    *,
    request=None,
    force_html: bool = False,
    attachment: bool = False,
) -> HttpResponse:
    """Render a Django template to PDF via xhtml2pdf, falling back safely to print-ready HTML.

    Never raises HTTP 500 on xhtml2pdf/ReportLab/image errors.
    """
    ctx = dict(context or {})
    want_html = force_html
    if request is not None:
        fmt = (request.GET.get("format") or "").strip().lower()
        if fmt in ("html", "print", "preview"):
            want_html = True
        elif fmt == "pdf":
            want_html = False
        if (request.GET.get("download") or "").strip() in ("1", "true", "yes"):
            attachment = True

    ctx.setdefault("is_pdf_render", not want_html)
    html = render_to_string(template_name, ctx, request=request)

    if not want_html:
        try:
            from xhtml2pdf import pisa

            buf = BytesIO()
            status = pisa.CreatePDF(
                html,
                dest=buf,
                encoding="utf-8",
                link_callback=pdf_link_callback,
            )
            if not status.err:
                pdf_bytes = buf.getvalue()
                if pdf_bytes:
                    disp = "attachment" if attachment else "inline"
                    safe_name = os.path.basename(filename).replace('"', "") or "dokument.pdf"
                    resp = HttpResponse(pdf_bytes, content_type="application/pdf")
                    resp["Content-Disposition"] = f'{disp}; filename="{safe_name}"'
                    return resp
            logger.warning("design_studio.pdf: xhtml2pdf reported err=%s for %s", getattr(status, "err", "?"), template_name)
        except ImportError:
            pass
        except Exception as exc:
            logger.exception("design_studio.pdf: xhtml2pdf failed for %s: %s", template_name, exc)

    # Clean HTML fallback (re-render with is_pdf_render=False if needed)
    if ctx.get("is_pdf_render"):
        ctx["is_pdf_render"] = False
        html = render_to_string(template_name, ctx, request=request)
    return HttpResponse(html, content_type="text/html; charset=utf-8")
