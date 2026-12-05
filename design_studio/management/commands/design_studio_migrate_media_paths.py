"""Migrate existing MediaAsset files with adblocker-sensitive paths (/banner/, /social/) to neutral paths."""
from __future__ import annotations

import os
import re

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand

from design_studio.models import MediaAsset

_SENSITIVE_RE = re.compile(r"(^|/)(banner|social)(/|_|-) ?", re.IGNORECASE)


def _needs_migration(rel_path: str) -> bool:
    p = (rel_path or "").replace("\\", "/")
    return bool(p and _SENSITIVE_RE.search(p))


def _move_storage_file(old_path: str, new_path: str, *, dry_run: bool) -> tuple[str, str]:
    if dry_run:
        return new_path, default_storage.url(new_path)
    if not default_storage.exists(old_path):
        return old_path, default_storage.url(old_path)
    with default_storage.open(old_path, "rb") as fh:
        data = fh.read()
    saved_path = default_storage.save(new_path, ContentFile(data))
    if saved_path != old_path:
        try:
            default_storage.delete(old_path)
        except Exception:
            pass
    return saved_path, default_storage.url(saved_path)


class Command(BaseCommand):
    help = "Verschiebt bestehende Mediathek-Dateien mit Adblocker-kritischen Pfaden (/banner/, /social/) auf neutrale Pfade."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true", help="Nur anzeigen, keine Dateien/DB ändern.")

    def handle(self, *args, **options):
        dry_run = bool(options.get("dry_run"))
        moved_assets = 0
        for asset in MediaAsset.objects.all().iterator():
            short_id = asset.id.hex[:8]
            changed = False
            variants = dict(asset.variants_json or {})
            new_primary_path = None

            for tkey, vinfo in list(variants.items()):
                if not isinstance(vinfo, dict):
                    continue
                old_p = str(vinfo.get("path") or "").strip()
                if not _needs_migration(old_p):
                    continue
                ext = os.path.splitext(old_p)[1].lower() or ".webp"
                w = int(vinfo.get("width") or asset.width or 0)
                h = int(vinfo.get("height") or asset.height or 0)
                safe_tier = re.sub(r"[^a-z0-9_]+", "", str(tkey).lower()) or "std"
                target_p = f"design_studio/media/img/img_{short_id}_{safe_tier}_{w}x{h}{ext}"
                saved_p, saved_url = _move_storage_file(old_p, target_p, dry_run=dry_run)
                variants[tkey] = {**vinfo, "path": saved_p, "url": saved_url}
                if asset.file and asset.file.name == old_p:
                    new_primary_path = saved_p
                changed = True

            if asset.file and _needs_migration(asset.file.name) and new_primary_path is None:
                old_p = asset.file.name
                ext = os.path.splitext(old_p)[1].lower() or ".webp"
                target_p = f"design_studio/media/img/img_{short_id}_std_{asset.width}x{asset.height}{ext}"
                saved_p, _ = _move_storage_file(old_p, target_p, dry_run=dry_run)
                new_primary_path = saved_p
                changed = True

            if changed:
                moved_assets += 1
                self.stdout.write(f"{'[DRY-RUN] ' if dry_run else ''}Migriert: {asset.id} ({asset.category})")
                if not dry_run:
                    if new_primary_path:
                        asset.file.name = new_primary_path
                    asset.variants_json = variants
                    asset.save(update_fields=["file", "variants_json"])

        self.stdout.write(self.style.SUCCESS(f"Fertig: {moved_assets} MediaAsset(s) {'würden migriert' if dry_run else 'migriert'}."))
