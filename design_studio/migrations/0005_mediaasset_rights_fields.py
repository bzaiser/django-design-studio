from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("design_studio", "0004_mediaasset"),
    ]

    operations = [
        migrations.AddField(
            model_name="mediaasset",
            name="copyright_credit",
            field=models.CharField(blank=True, default="", max_length=180),
        ),
        migrations.AddField(
            model_name="mediaasset",
            name="license_type",
            field=models.CharField(
                blank=True,
                choices=[
                    ("own", "Eigenes Werk / Foto"),
                    ("permission", "Mit Einwilligung / Nutzungsrecht"),
                    ("cc", "Creative Commons (CC)"),
                    ("stock", "Stock-Lizenz"),
                ],
                default="own",
                max_length=24,
            ),
        ),
        migrations.AddField(
            model_name="mediaasset",
            name="rights_confirmed_at",
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.AddField(
            model_name="mediaasset",
            name="rights_confirmed_by",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name="ds_confirmed_media_assets",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
    ]
