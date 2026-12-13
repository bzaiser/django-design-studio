from django.db import migrations, models


def mark_existing_member_artwork_assets_private(apps, schema_editor):
    MediaAsset = apps.get_model("design_studio", "MediaAsset")
    try:
        Entry = apps.get_model("list_kit", "Entry")
        EntryImage = apps.get_model("list_kit", "EntryImage")
    except LookupError:
        return
    try:
        artwork_entries = Entry.objects.filter(collection__template__slug="meine-werke-tpl")
        cover_ids = set(
            artwork_entries.exclude(cover_media_asset_id__isnull=True).values_list("cover_media_asset_id", flat=True)
        )
        img_ids = set(
            EntryImage.objects.filter(entry__collection__template__slug="meine-werke-tpl")
            .exclude(media_asset_id__isnull=True)
            .values_list("media_asset_id", flat=True)
        )
        all_ids = cover_ids | img_ids
        if all_ids:
            MediaAsset.objects.filter(id__in=all_ids).update(scope="private")
    except Exception:
        pass


class Migration(migrations.Migration):

    dependencies = [
        ("design_studio", "0006_customthemepreset"),
    ]

    operations = [
        migrations.AddField(
            model_name="mediaasset",
            name="scope",
            field=models.CharField(
                choices=[
                    ("private", "Persönlich (nur für mich)"),
                    ("editorial", "Redaktion & Verein"),
                    ("shared", "Vereins-Pool (alle Mitglieder)"),
                ],
                db_index=True,
                default="editorial",
                max_length=16,
                verbose_name="Freigabe",
            ),
        ),
        migrations.RunPython(mark_existing_member_artwork_assets_private, migrations.RunPython.noop),
    ]
