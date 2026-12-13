import uuid

from django.conf import settings
from django.core.files.storage import default_storage
from django.db import models
from django.utils.translation import gettext_lazy as _

from .media_specs import (
    CARD_TIER_ORDER,
    MEDIA_CATEGORY_CHOICES,
    ORIENTATIONS,
    resolve_card_tier,
)


class UserThemePreference(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="design_studio_preference",
    )
    config = models.JSONField(_("Design Studio Config"), default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Design Studio Preference")
        verbose_name_plural = _("Design Studio Preferences")

    def __str__(self):
        return f"DesignStudio({self.user})"


class BrandingProfile(models.Model):
    """Singleton branding & channel configuration shared across all kits."""
    org_name = models.CharField(max_length=140, blank=True, default="")
    tagline = models.CharField(max_length=200, blank=True, default="")
    logo = models.FileField(upload_to="design_studio/branding/", blank=True, null=True)
    address = models.TextField(blank=True, default="")
    phone = models.CharField(max_length=60, blank=True, default="")
    email = models.EmailField(blank=True, default="")
    reply_to_email = models.EmailField(blank=True, default="")
    website = models.URLField(blank=True, default="")
    tax_id = models.CharField(max_length=80, blank=True, default="")
    iban = models.CharField(max_length=60, blank=True, default="")
    bic = models.CharField(max_length=30, blank=True, default="")
    press_person_ref = models.CharField(max_length=64, blank=True, default="")
    press_contact = models.TextField(blank=True, default="")
    about_short = models.TextField(blank=True, default="")
    email_signature = models.TextField(blank=True, default="")
    footer_text = models.CharField(max_length=240, blank=True, default="")
    channels_config_json = models.JSONField(default=dict, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = _("Branding & Kanäle")
        verbose_name_plural = _("Branding & Kanäle")

    @classmethod
    def get_solo(cls):
        obj = cls.objects.order_by("pk").first()
        if obj is None:
            obj = cls.objects.create()
        return obj

    def __str__(self):
        return self.org_name or "BrandingProfile"


class MediaAsset(models.Model):
    """Central processed WebP media asset shared across Designer-Kit, site_kit, list_kit & cal_kit."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(_("Titel"), max_length=160, blank=True, default="")
    alt_text = models.CharField(_("Alt-Text"), max_length=240, blank=True, default="")
    tags = models.CharField(_("Tags"), max_length=240, blank=True, default="")
    category = models.CharField(
        _("Kategorie"),
        max_length=24,
        choices=MEDIA_CATEGORY_CHOICES,
        default="cards",
        db_index=True,
    )
    orientation = models.CharField(
        _("Ausrichtung"),
        max_length=16,
        choices=ORIENTATIONS,
        default="landscape",
        db_index=True,
    )
    original_filename = models.CharField(max_length=180, blank=True, default="")
    file = models.FileField(upload_to="design_studio/media/", max_length=320)
    width = models.PositiveIntegerField(default=0)
    height = models.PositiveIntegerField(default=0)
    file_size = models.PositiveIntegerField(default=0)
    mime_type = models.CharField(max_length=40, default="image/webp")
    variants_json = models.JSONField(default=dict, blank=True)
    mobile_asset = models.ForeignKey(
        "self",
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="desktop_parents",
    )
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ds_media_assets",
    )
    SCOPE_CHOICES = [
        ("private", "Persönlich (nur für mich)"),
        ("editorial", "Redaktion & Verein"),
        ("shared", "Vereins-Pool (alle Mitglieder)"),
    ]
    scope = models.CharField(
        _("Freigabe"),
        max_length=16,
        choices=SCOPE_CHOICES,
        default="editorial",
        db_index=True,
    )
    LICENSE_TYPE_CHOICES = [
        ("own", "Eigenes Werk / Foto"),
        ("permission", "Mit Einwilligung / Nutzungsrecht"),
        ("cc", "Creative Commons (CC)"),
        ("stock", "Stock-Lizenz"),
    ]
    copyright_credit = models.CharField(max_length=180, blank=True, default="")
    license_type = models.CharField(max_length=24, choices=LICENSE_TYPE_CHOICES, blank=True, default="own")
    rights_confirmed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ds_confirmed_media_assets",
    )
    rights_confirmed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = _("Medien-Asset")
        verbose_name_plural = _("Medien-Assets")

    def __str__(self):
        return f"{self.title or self.original_filename} ({self.category}/{self.orientation} {self.width}x{self.height})"

    @property
    def url(self) -> str:
        if self.file:
            try:
                return self.file.url
            except Exception:
                pass
        return ""

    @property
    def thumb_url(self) -> str:
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        for key in ("thumb", "sm", "md", "std", "full"):
            v = variants.get(key)
            if isinstance(v, dict) and v.get("url"):
                return v["url"]
        return self.url

    def get_variant(self, tier: str | None = None) -> dict:
        """Return best matching variant dict {url, width, height, size, path}."""
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        if self.category == "cards":
            resolved = resolve_card_tier(tier)
            # Fall back down if max_tier was capped
            idx = CARD_TIER_ORDER.index(resolved)
            for cand in reversed(CARD_TIER_ORDER[: idx + 1]):
                v = variants.get(cand)
                if isinstance(v, dict) and v.get("url"):
                    return v
            for cand in CARD_TIER_ORDER:
                v = variants.get(cand)
                if isinstance(v, dict) and v.get("url"):
                    return v
        elif tier and isinstance(variants.get(tier), dict) and variants[tier].get("url"):
            return variants[tier]
        return {
            "url": self.url,
            "width": self.width,
            "height": self.height,
            "size": self.file_size,
            "path": getattr(self.file, "name", "") or "",
        }

    def get_srcset(self) -> str:
        """Return responsive srcset string for multi-tier card assets."""
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        parts = []
        seen_widths = set()
        for tkey in CARD_TIER_ORDER:
            v = variants.get(tkey)
            if isinstance(v, dict) and v.get("url") and v.get("width"):
                w = int(v["width"])
                if w not in seen_widths:
                    seen_widths.add(w)
                    parts.append(f"{v['url']} {w}w")
        return ", ".join(parts)

    def get_portrait_variant(self) -> dict | None:
        """Return portrait variant for < 768px Art Direction (explicit mobile_asset or auto-generated)."""
        if self.mobile_asset_id and self.mobile_asset:
            return {
                "url": self.mobile_asset.url,
                "width": self.mobile_asset.width,
                "height": self.mobile_asset.height,
                "size": self.mobile_asset.file_size,
            }
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        pv = variants.get("portrait")
        if isinstance(pv, dict) and pv.get("url"):
            return pv
        return None

    @property
    def file_size_display(self) -> str:
        kb = (self.file_size or 0) / 1024
        if kb >= 1024:
            return f"{kb / 1024:.2f} MB"
        return f"{kb:.0f} KB"

    def to_api_dict(self) -> dict:
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        return {
            "id": str(self.id),
            "title": self.title,
            "alt_text": self.alt_text,
            "tags": self.tags,
            "category": self.category,
            "category_label": self.get_category_display(),
            "orientation": self.orientation,
            "orientation_label": self.get_orientation_display(),
            "original_filename": self.original_filename,
            "url": self.url,
            "thumb_url": self.thumb_url,
            "width": self.width,
            "height": self.height,
            "file_size": self.file_size,
            "file_size_display": self.file_size_display,
            "mime_type": self.mime_type,
            "variants": variants,
            "srcset": self.get_srcset(),
            "has_portrait": bool(self.get_portrait_variant()),
            "copyright_credit": self.copyright_credit,
            "license_type": self.license_type,
            "rights_confirmed": bool(self.rights_confirmed_at),
            "scope": self.scope,
            "scope_label": self.get_scope_display(),
            "uploaded_by_id": self.uploaded_by_id,
            "created_at": self.created_at.isoformat() if self.created_at else "",
        }

    def delete_files(self) -> None:
        """Delete primary file and all stored derivative files from storage."""
        paths = set()
        if self.file and getattr(self.file, "name", ""):
            paths.add(self.file.name)
        variants = self.variants_json if isinstance(self.variants_json, dict) else {}
        for v in variants.values():
            if isinstance(v, dict) and v.get("path"):
                paths.add(v["path"])
        for p in paths:
            try:
                if default_storage.exists(p):
                    default_storage.delete(p)
            except Exception:
                pass

    def delete(self, *args, **kwargs):
        self.delete_files()
        return super().delete(*args, **kwargs)


class CustomThemePreset(models.Model):
    """User-saved 1-Klick-Start Design-Studio preset (full visual snapshot)."""

    name = models.CharField(_("Name"), max_length=120)
    slug = models.SlugField(_("Slug"), max_length=140, unique=True)
    description = models.CharField(_("Beschreibung"), max_length=240, blank=True, default="")
    config_json = models.JSONField(_("Design-Konfiguration"), default=dict, blank=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="ds_custom_theme_presets",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name", "id"]
        verbose_name = _("Eigene Design-Vorlage")
        verbose_name_plural = _("Eigene Design-Vorlagen")

    def __str__(self):
        return self.name
