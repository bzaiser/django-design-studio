import json
import os
import sys

import django
from django.conf import settings
from django.core.management import call_command
from django.test import Client, TestCase

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY="test-secret-key",
        DATABASES={"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}},
        INSTALLED_APPS=[
            "django.contrib.auth",
            "django.contrib.contenttypes",
            "django.contrib.sessions",
            "django.contrib.messages",
            "django.contrib.staticfiles",
            "design_studio",
        ],
        MIDDLEWARE=[
            "django.contrib.sessions.middleware.SessionMiddleware",
            "django.middleware.common.CommonMiddleware",
            "django.middleware.csrf.CsrfViewMiddleware",
            "django.contrib.auth.middleware.AuthenticationMiddleware",
            "django.contrib.messages.middleware.MessageMiddleware",
        ],
        ROOT_URLCONF="tests.test_design_studio",
        TEMPLATES=[{
            "BACKEND": "django.template.backends.django.DjangoTemplates",
            "APP_DIRS": True,
            "OPTIONS": {
                "context_processors": [
                    "django.template.context_processors.request",
                    "django.contrib.auth.context_processors.auth",
                    "django.contrib.messages.context_processors.messages",
                    "design_studio.context_processors.theme_context",
                ],
            },
        }],
        STATIC_URL="/static/",
    )
    django.setup()

from django.contrib.auth import get_user_model
from django.http import JsonResponse
from django.shortcuts import render
from django.urls import include, path


def _test_role_dash_view(request):
    from design_studio.models import UserThemePreference
    from design_studio.permissions import user_has_role

    # Verify ORM FK query works with RolePreviewUserProxy
    list(UserThemePreference.objects.filter(user=request.user))
    if request.GET.get("json") == "1":
        return JsonResponse({
            "is_staff": bool(request.user.is_staff),
            "is_superuser": bool(request.user.is_superuser),
            "groups": list(request.user.groups.values_list("name", flat=True)),
            "has_offerings": user_has_role(request.user, "calendar_offerings"),
            "has_finance": user_has_role(request.user, "finance"),
        })
    return render(request, "design_studio/layouts/dashboard.html")


urlpatterns = [
    path("design-studio/", include("design_studio.urls")),
    path("test-dash/", _test_role_dash_view, name="test_dash"),
]


class DesignStudioPackageTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="ds_user", password="pw", is_staff=True)
        self.client = Client()
        self.client.force_login(self.user)

    def test_studio_page_save_toggle_export_import(self):
        resp = self.client.get("/design-studio/")
        self.assertEqual(resp.status_code, 200)

        # Save via Studio form
        resp = self.client.post("/design-studio/save/", {
            "kpi_ext_present": "1",
            "gradient_start": "#1e3a8a",
            "gradient_end": "#0f766e",
            "theme_mood": "serioes",
            "theme_bg_mode": "light",
            "theme_card_surface": "glass",
            "theme_bg_svg_mode": "grid",
            "theme_sync_cards": "on",
            "kpi_sparklines": "on",
            "theme_menu_layout": "sidebar",
            "theme_menu_style": "glass",
            "menu_config_json": json.dumps([
                {"id": "design_studio", "label": "Studio", "icon": "bi-palette", "display": "icon_text", "zone": "utility", "visible": True, "order": 1}
            ]),
            "next": "/",
        })
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], "/")

        studio_html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn("Abbrechen", studio_html)
        self.assertIn("dsMenuTableBody", studio_html)

    def test_starter_layouts_render_and_scaffold_protects_existing_files(self):
        import tempfile
        from pathlib import Path
        from django.template.loader import render_to_string
        from django.test import RequestFactory, override_settings

        rf = RequestFactory()
        req = rf.get("/")
        req.user = self.user
        for tpl in (
            "design_studio/layouts/base.html",
            "design_studio/layouts/dashboard.html",
            "design_studio/layouts/list_page.html",
            "design_studio/components/kpi_card.html",
        ):
            html = render_to_string(tpl, {"title": "Test KPI", "value": "99", "unit": "€", "icon": "bi-star"}, request=req)
            self.assertTrue(len(html) > 20)

        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = Path(tmp) / "templates"
            tpl_dir.mkdir(parents=True, exist_ok=True)
            existing = tpl_dir / "base.html"
            existing.write_text("CUSTOM_KEEP", encoding="utf-8")
            with override_settings(BASE_DIR=tmp):
                call_command("design_studio_scaffold")
            self.assertEqual(existing.read_text(encoding="utf-8"), "CUSTOM_KEEP")
            self.assertTrue((tpl_dir / "dashboard.html").exists())

        # Save preset
        resp = self.client.post("/design-studio/save/", {"app_preset": "neon_dark"})
        self.assertEqual(resp.status_code, 302)

        # Export JSON
        exp = self.client.get("/design-studio/export/")
        self.assertEqual(exp.status_code, 200)
        data = json.loads(exp.content.decode("utf-8"))
        self.assertEqual(data["mood"], "neon")
        self.assertEqual(data["bg_mode"], "dark")

        # Toggle Night -> Day -> Night
        self.client.get("/design-studio/toggle-night/")
        exp_day = json.loads(self.client.get("/design-studio/export/").content.decode("utf-8"))
        self.assertEqual(exp_day["bg_mode"], "light")

        # Import modified JSON
        data["mood"] = "serioes"
        data["card_surface"] = "glass"
        imp = self.client.post(
            "/design-studio/import/",
            {"theme_json": json.dumps(data)},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(imp.status_code, 200)
        self.assertEqual(imp.json()["theme_studio"]["mood"], "serioes")

    def test_doctor_detects_and_cleans_overrides_and_checks_base_html(self):
        import io
        import tempfile
        from pathlib import Path
        from django.core.management.base import CommandError

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            override_dir = tmp_path / "templates" / "design_studio" / "includes"
            override_dir.mkdir(parents=True)
            (override_dir / "navbar.html").write_text("OLD", encoding="utf-8")

            base_html = tmp_path / "templates" / "base.html"
            base_html.write_text('{% extends "design_studio/layouts/base.html" %}', encoding="utf-8")

            with self.settings(BASE_DIR=tmp_path):
                out = io.StringIO()
                with self.assertRaises(CommandError):
                    call_command("design_studio_doctor", strict=True, stdout=out)
                self.assertIn("Lokaler Override", out.getvalue())

                out_clean = io.StringIO()
                call_command("design_studio_doctor", clean_overrides=True, strict=True, stdout=out_clean)
                self.assertFalse((tmp_path / "templates" / "design_studio").exists())
                self.assertTrue((tmp_path / "templates" / "design_studio.bak").exists())
                self.assertIn("Alles OK", out_clean.getvalue())

    def test_update_command_runs_pip_with_target_and_skips_missing_static_root(self):
        import io
        from unittest.mock import patch

        with patch("design_studio.management.commands.design_studio_update.subprocess.run") as mock_run:
            out = io.StringIO()
            call_command(
                "design_studio_update",
                target="/opt/ds-pkg",
                repo="git+https://example.com/repo.git@main",
                stdout=out,
            )
            self.assertGreaterEqual(mock_run.call_count, 1)
            args = mock_run.call_args_list[0][0][0]
            self.assertIn("--upgrade", args)
            self.assertIn("--target", args)
            self.assertIn("/opt/ds-pkg", args)
            self.assertIn("git+https://example.com/repo.git@main", args)
            self.assertIn("collectstatic übersprungen", out.getvalue())

            mock_run.reset_mock()
            with patch.object(settings, "INSTALLED_APPS", ["design_studio", "django.contrib.auth"]):
                call_command("design_studio_update", all_kits=True, skip_migrate=True, target="/opt/ds-pkg", stdout=io.StringIO())
                args_all = mock_run.call_args[0][0]
                self.assertTrue(any("django-design-studio" in a for a in args_all))
                self.assertFalse(any("domain-django-kit" in a for a in args_all))

    def test_offline_vendor_assets_and_cdn_free_templates(self):
        from pathlib import Path
        pkg_dir = Path(__file__).resolve().parent.parent / "design_studio"
        vendor = pkg_dir / "static" / "design_studio" / "vendor"
        for rel in (
            "bootstrap/bootstrap.min.css",
            "bootstrap/bootstrap.bundle.min.js",
            "bootstrap-icons/bootstrap-icons.min.css",
            "bootstrap-icons/fonts/bootstrap-icons.woff2",
            "sortable/Sortable.min.js",
        ):
            self.assertTrue((vendor / rel).exists(), f"Missing vendor asset: {rel}")

        for tpl in (
            pkg_dir / "templates" / "design_studio" / "layouts" / "base.html",
            pkg_dir / "templates" / "design_studio" / "studio_page.html",
        ):
            content = tpl.read_text(encoding="utf-8")
            self.assertNotIn("cdn.jsdelivr.net", content)

    def test_expanded_icons_manual_icon_and_brand_title_config(self):
        from design_studio.menu import MENU_ICON_CHOICES

        self.assertGreater(len(MENU_ICON_CHOICES), 100)
        resp = self.client.post(
            "/design-studio/save/",
            {
                "brand_title": "Mein NAS Studio",
                "brand_icon": "bi-hdd-network",
                "menu_config_json": json.dumps([
                    {
                        "id": "design_studio",
                        "icon": "bi-rocket-takeoff",
                        "label": "Start",
                        "display": "icon_text",
                        "zone": "utility",
                        "visible": True,
                        "order": 1,
                    }
                ]),
            },
        )
        self.assertEqual(resp.status_code, 302)
        studio_page = self.client.get("/design-studio/")
        html = studio_page.content.decode("utf-8")
        self.assertIn("Mein NAS Studio", html)
        self.assertIn("bi-hdd-network", html)
        self.assertIn("bi-rocket-takeoff", html)

    def test_toggle_menu_layout_switches_between_top_and_sidebar(self):
        from design_studio.storage import get_storage_adapter

        resp1 = self.client.get("/design-studio/toggle-menu-layout/")
        self.assertEqual(resp1.status_code, 302)
        self.assertEqual(get_storage_adapter().get_settings(self.user)["menu_layout"], "sidebar")
        self.assertIn('data-menu-layout="sidebar"', self.client.get("/design-studio/").content.decode("utf-8"))

        resp2 = self.client.get("/design-studio/toggle-menu-layout/")
        self.assertEqual(resp2.status_code, 302)
        self.assertEqual(get_storage_adapter().get_settings(self.user)["menu_layout"], "top")
        self.assertIn('data-menu-layout="top"', self.client.get("/design-studio/").content.decode("utf-8"))

    def test_pwa_manifest_icon_and_service_worker(self):
        manifest = self.client.get("/design-studio/manifest.webmanifest")
        self.assertEqual(manifest.status_code, 200)
        self.assertIn("application/manifest+json", manifest["Content-Type"])
        data = json.loads(manifest.content.decode("utf-8"))
        self.assertEqual(data["display"], "standalone")
        self.assertEqual(data["icons"][0]["src"], "/design-studio/pwa-icon.svg")

        icon = self.client.get("/design-studio/pwa-icon.svg")
        self.assertEqual(icon.status_code, 200)
        self.assertIn("image/svg+xml", icon["Content-Type"])
        self.assertIn("<svg", icon.content.decode("utf-8"))

        sw = self.client.get("/design-studio/sw.js")
        self.assertEqual(sw.status_code, 200)
        self.assertEqual(sw["Service-Worker-Allowed"], "/")
        self.assertIn("CACHE_NAME", sw.content.decode("utf-8"))

        page_html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn('rel="manifest"', page_html)
        self.assertIn("serviceWorker.register", page_html)

    def test_admin_theme_css_maps_palette_variables(self):
        self.client.post("/design-studio/save/", {"app_preset": "neon_dark"})
        css_resp = self.client.get("/design-studio/admin.css")
        self.assertEqual(css_resp.status_code, 200)
        self.assertIn("text/css", css_resp["Content-Type"])
        css_text = css_resp.content.decode("utf-8")
        self.assertIn("--app-gradient:", css_text)
        self.assertIn("--header-bg:", css_text)
        self.assertIn("#header", css_text)

    def test_studio_page_renders_8_state_harmony_grid_and_saves_overrides(self):
        html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn('id="studioStateOverrides"', html)
        self.assertIn('id="studioSwatchGrid"', html)
        resp = self.client.post(
            "/design-studio/save/",
            {"theme_state_overrides": json.dumps({"1": "#26D96B", "8": "#7126D9"})},
        )
        self.assertEqual(resp.status_code, 302)
        exp = json.loads(self.client.get("/design-studio/export/").content.decode("utf-8"))
        self.assertEqual(exp["state_overrides"]["1"], "#26D96B")
        self.assertEqual(exp["state_overrides"]["8"], "#7126D9")

    def test_liquid_glass_density_and_zoom_settings(self):
        resp = self.client.post(
            "/design-studio/save/",
            {
                "theme_card_surface": "liquid",
                "theme_font_scale": "compact",
                "theme_ui_zoom": "75",
                "theme_glass_alpha": "40",
                "theme_glass_blur": "18",
                "theme_bg_strength": "80",
            },
        )
        self.assertEqual(resp.status_code, 302)
        html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn('data-card-surface="liquid"', html)
        self.assertIn('data-font-scale="compact"', html)
        self.assertIn('data-ui-zoom="75"', html)
        self.assertIn("--app-ui-zoom: 75;", html)
        self.assertIn("--glass-alpha: 0.40;", html)
        self.assertIn("--glass-blur: 18px;", html)
        self.assertIn("--bg-strength: 0.80;", html)

    def test_new_liquid_and_density_presets(self):
        resp = self.client.post("/design-studio/save/", {"app_preset": "cockpit_kompakt"})
        self.assertEqual(resp.status_code, 302)
        html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn('data-card-surface="liquid"', html)
        self.assertIn('data-font-scale="compact"', html)
        self.assertIn('data-ui-zoom="95"', html)

    def test_design_studio_css_includes_ds_tabs_and_panel_styles(self):
        from pathlib import Path
        css_path = Path(__file__).resolve().parent.parent / "design_studio" / "static" / "design_studio" / "css" / "design-studio.css"
        css = css_path.read_text(encoding="utf-8")
        self.assertIn(".nav-tabs.ds-tabs", css)
        self.assertIn(".ds-tab-panel", css)

    def test_per_page_genre_saves_and_renders_with_photo_toggle(self):
        resp = self.client.post(
            "/design-studio/save/",
            {
                "theme_genre_photos_enabled": "1",
                "menu_config_json": json.dumps([
                    {"id": "design_studio", "icon": "bi-palette", "label": "Studio", "display": "icon_only", "zone": "utility", "visible": True, "order": 1, "genre": "scifi"},
                ]),
            },
        )
        self.assertEqual(resp.status_code, 302)
        html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn('data-genre="scifi"', html)
        self.assertIn('id="ds-genre-svg-layer"', html)
        self.assertIn('id="ds-genre-photo-layer"', html)
        self.assertIn('ds-menu-genre', html)

    def test_domain_kit_modular_subsections_menu_filtering(self):
        from unittest.mock import MagicMock, patch
        from design_studio.menu import resolve_user_menu

        mock_settings = MagicMock()
        mock_settings.is_module_enabled.side_effect = lambda mod: mod in ("persons", "documents")

        custom_items = [
            {"id": "persons", "url_name": "domain_kit:persons", "default_label": "Personen", "zone": "main", "visible": True},
            {"id": "assets", "url_name": "domain_kit:assets", "default_label": "Assets", "zone": "main", "visible": True},
            {"id": "documents", "url_name": "domain_kit:documents", "default_label": "Dokumente", "zone": "main", "visible": True},
            {"id": "search", "url_name": "domain_kit:search", "default_label": "Suche", "zone": "main", "visible": True},
        ]

        with self.settings(DESIGN_STUDIO_MENU_ITEMS=custom_items):
            with patch("django.apps.apps.is_installed", return_value=True), \
                 patch("django.apps.apps.get_model") as mock_get_model:
                mock_model = MagicMock()
                mock_model.get_solo.return_value = mock_settings
                mock_get_model.return_value = mock_model

                res = resolve_user_menu(user=None)
                all_ids = [it["id"] for it in res["all_items"]]
                self.assertIn("persons", all_ids)
                self.assertIn("documents", all_ids)
                self.assertNotIn("assets", all_ids)
                self.assertNotIn("search", all_ids)

        # Test auto-discovery of enabled domain items when not in DESIGN_STUDIO_MENU_ITEMS at all
        mock_settings.is_module_enabled.side_effect = lambda mod: mod == "master_data"
        with self.settings(DESIGN_STUDIO_MENU_ITEMS=[]):
            with patch("django.apps.apps.is_installed", return_value=True), \
                 patch("django.apps.apps.get_model") as mock_get_model:
                mock_model = MagicMock()
                mock_model.get_solo.return_value = mock_settings
                mock_get_model.return_value = mock_model

                res = resolve_user_menu(user=None)
                all_ids = [it["id"] for it in res["all_items"]]
                self.assertIn("master_data", all_ids)
                self.assertNotIn("persons", all_ids)


    def test_custom_genre_background_upload_validation_serve_and_delete(self):
        import struct
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        from design_studio.bg_media import MAX_BYTES, detect_image_info

        def make_png(w, h):
            ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
            return b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"

        def make_jpeg(w, h):
            # Minimal SOI + SOF0 segment with height & width
            sof_body = struct.pack(">BHHB", 8, h, w, 3) + b"\x01\x11\x00\x02\x11\x00\x03\x11\x00"
            return b"\xff\xd8\xff\xc0" + struct.pack(">H", len(sof_body) + 2) + sof_body + b"\xff\xd9"

        def make_webp_vp8x(w, h):
            body = b"\x00\x00\x00\x00" + (w - 1).to_bytes(3, "little") + (h - 1).to_bytes(3, "little")
            return b"RIFF" + struct.pack("<I", 4 + 8 + len(body)) + b"WEBP" + b"VP8X" + struct.pack("<I", len(body)) + body

        # Pure-Python header parsing works for PNG, JPEG, WebP
        self.assertEqual(detect_image_info(make_png(1920, 1080)), ("png", 1920, 1080))
        self.assertEqual(detect_image_info(make_jpeg(1280, 720)), ("jpeg", 1280, 720))
        self.assertEqual(detect_image_info(make_webp_vp8x(2560, 1440)), ("webp", 2560, 1440))

        self.client.force_login(self.user)
        with tempfile.TemporaryDirectory() as tmp:
            with self.settings(BASE_DIR=tmp):
                # 1. Reject SVG / non-image format
                r_svg = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "natur", "image": SimpleUploadedFile("bad.svg", b"<svg xmlns='http://www.w3.org/2000/svg'></svg>", content_type="image/svg+xml")},
                )
                self.assertEqual(r_svg.status_code, 400)
                self.assertFalse(r_svg.json()["ok"])

                # 2. Reject too small resolution (< 640x360)
                r_small = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "natur", "image": SimpleUploadedFile("tiny.png", make_png(320, 200), content_type="image/png")},
                )
                self.assertEqual(r_small.status_code, 400)
                self.assertIn("640", r_small.json()["error"])

                # 3. Reject too large resolution (> 6000x6000)
                r_huge = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "natur", "image": SimpleUploadedFile("huge.png", make_png(7000, 4000), content_type="image/png")},
                )
                self.assertEqual(r_huge.status_code, 400)
                self.assertIn("6000", r_huge.json()["error"])

                # 4. Reject > 5 MB file
                r_big = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "natur", "image": SimpleUploadedFile("big.png", make_png(1920, 1080) + (b"\x00" * (MAX_BYTES + 10)), content_type="image/png")},
                )
                self.assertEqual(r_big.status_code, 400)
                self.assertIn("5 MB", r_big.json()["error"])

                # 5. Reject unknown genre
                r_bad_genre = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "invalid_genre", "image": SimpleUploadedFile("ok.png", make_png(1280, 720), content_type="image/png")},
                )
                self.assertEqual(r_bad_genre.status_code, 400)

                # 6. Valid PNG upload succeeds and is served with image/png
                r_ok = self.client.post(
                    "/design-studio/genre-bg/upload/",
                    {"genre_key": "natur", "image": SimpleUploadedFile("forest.png", make_png(1920, 1080), content_type="image/png")},
                )
                self.assertEqual(r_ok.status_code, 200)
                data = r_ok.json()
                self.assertTrue(data["ok"])
                self.assertEqual(data["width"], 1920)
                self.assertEqual(data["height"], 1080)
                self.assertIn("/design-studio/genre-bg/natur/", data["url"])

                serve_resp = self.client.get("/design-studio/genre-bg/natur/")
                self.assertEqual(serve_resp.status_code, 200)
                self.assertEqual(serve_resp["Content-Type"], "image/png")

                # 7. Select genre 'natur' WITHOUT internet photos -> custom image STILL renders in bg_layer!
                self.client.post("/design-studio/save/", {"theme_default_genre": "natur"})
                page_html = self.client.get("/design-studio/").content.decode("utf-8")
                self.assertIn("dsGenreBgModal", page_html)
                self.assertIn("/design-studio/genre-bg/natur/", page_html)
                self.assertIn('id="ds-genre-photo-layer"', page_html)

                # 8. Delete custom image -> serve returns 404
                r_del = self.client.post("/design-studio/genre-bg/delete/", {"genre_key": "natur"})
                self.assertEqual(r_del.status_code, 200)
                self.assertTrue(r_del.json()["removed"])
                self.assertEqual(self.client.get("/design-studio/genre-bg/natur/").status_code, 404)

    def test_notify_kit_unread_badge_and_ops_kit_update_dot(self):
        from unittest.mock import MagicMock, patch
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from design_studio.menu import resolve_user_menu

        self.user.is_staff = True
        self.user.save()

        mock_notif_qs = MagicMock()
        mock_notif_qs.order_by.return_value.values_list.return_value = [
            ("Backup fehlgeschlagen", "danger")
        ] + [(f"Info {i}", "info") for i in range(11)]

        mock_notif_model = MagicMock()
        mock_notif_model.objects.filter.return_value = mock_notif_qs

        mock_update_settings = MagicMock()
        mock_update_settings.last_result_json = {"has_updates": True}
        mock_update_model = MagicMock()
        mock_update_model.get_solo.return_value = mock_update_settings

        def fake_is_installed(app_name):
            return app_name in ("domain_kit", "notify_kit", "ops_kit")

        def fake_get_model(app_label, model_name):
            if app_label == "domain_kit":
                raise RuntimeError("domain_kit DB error should not block notify_kit")
            if app_label == "notify_kit" and model_name == "Notification":
                return mock_notif_model
            if app_label == "ops_kit" and model_name == "UpdateSettings":
                return mock_update_model
            raise LookupError(f"{app_label}.{model_name}")

        with patch("django.apps.apps.is_installed", side_effect=fake_is_installed), \
             patch("django.apps.apps.get_model", side_effect=fake_get_model):
            res = resolve_user_menu(user=self.user)
            self.assertTrue(res["has_updates"])
            self.assertTrue(res["has_notify_item"])
            notif_items = [it for it in res["all_items"] if it["id"] == "notifications"]
            self.assertEqual(len(notif_items), 1)
            notif_item = notif_items[0]
            self.assertEqual(notif_item["badge_count"], 12)
            self.assertEqual(notif_item["badge_level"], "danger")
            self.assertEqual(notif_item["icon"], "bi-bell-fill")
            self.assertIn("12 ungelesen", notif_item["badge_tooltip"])
            self.assertIn("Backup fehlgeschlagen", notif_item["badge_tooltip"])

            studio_items = [it for it in res["all_items"] if it["id"] == "design_studio"]
            self.assertTrue(studio_items[0]["badge_dot"])

            rf = RequestFactory()
            req = rf.get("/design-studio/")
            req.user = self.user
            html = render_to_string("design_studio/layouts/base.html", {}, request=req)
            self.assertIn("app-navbar-header", html)
            self.assertIn("app-navbar-toggles", html)
            self.assertIn("menu-layout-toggle-btn", html)
            self.assertIn("sidebarCollapseBtn", html)
            self.assertIn("ds-nav-badge", html)
            self.assertIn("9+", html)
            self.assertIn("bi-bell-fill", html)
            self.assertIn("ds-nav-dot", html)
            self.assertIn("Neue Updates verfügbar", html)

    def test_anonymous_user_hides_navbar_and_menus(self):
        from django.contrib.auth.models import AnonymousUser
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context

        rf = RequestFactory()
        req = rf.get("/accounts/login/")
        req.user = AnonymousUser()

        ctx = theme_context(req)
        self.assertEqual(ctx["nav_main_items"], [])
        self.assertEqual(ctx["nav_utility_items"], [])
        self.assertEqual(ctx["nav_system_items"], [])
        self.assertFalse(ctx["nav_system_active"])
        self.assertFalse(ctx["nav_has_notify_item"])
        self.assertEqual(ctx["ds_unread_notifications_count"], 0)

        base_html = render_to_string("design_studio/layouts/base.html", {}, request=req)
        self.assertNotIn("<nav class=\"navbar", base_html)
        self.assertNotIn("navMainList", base_html)
        self.assertNotIn("navUtilityList", base_html)

        nav_html = render_to_string("design_studio/includes/navbar.html", {}, request=req)
        self.assertEqual(nav_html.strip(), "")

    def test_optional_kits_auto_discovered_in_menu_with_staff_filter(self):
        from unittest.mock import patch
        from design_studio.menu import resolve_user_menu

        def fake_is_installed(app_name):
            return app_name in ("cal_kit", "list_kit", "site_kit")

        with self.settings(DESIGN_STUDIO_MENU_ITEMS=[]):
            with patch("django.apps.apps.is_installed", side_effect=fake_is_installed):
                # Regular user sees calendar + lists, not staff-only builder / site_manage
                self.user.is_staff = False
                self.user.save()
                res_user = resolve_user_menu(user=self.user)
                user_ids = [it["id"] for it in res_user["all_items"]]
                self.assertIn("calendar", user_ids)
                self.assertIn("lists", user_ids)
                self.assertNotIn("list_builder", user_ids)
                self.assertNotIn("site_manage", user_ids)

                # Staff user sees all auto-discovered kit menu items
                self.user.is_staff = True
                self.user.save()
                res_staff = resolve_user_menu(user=self.user)
                staff_ids = [it["id"] for it in res_staff["all_items"]]
                self.assertIn("calendar", staff_ids)
                self.assertIn("lists", staff_ids)
                self.assertIn("list_builder", staff_ids)
                self.assertIn("site_manage", staff_ids)

    def test_no_missing_migrations(self):
        call_command("makemigrations", "design_studio", "--check", "--dry-run", verbosity=0)

    def test_menu_designer_persists_system_hub_zone_and_moves_back_to_main(self):
        import json
        from django.contrib.auth import get_user_model
        from design_studio.menu import resolve_user_menu
        from design_studio.storage import get_storage_adapter

        staff = get_user_model().objects.create_user(username="menu_adm", password="pw", is_staff=True)
        self.client.force_login(staff)

        payload = json.dumps([
            {"id": "home", "label": "Start", "icon": "bi-house", "display": "icon_text", "zone": "main", "visible": True, "order": 1},
            {"id": "design_studio", "label": "Studio", "icon": "bi-palette", "display": "icon_text", "zone": "system", "visible": True, "order": 2},
        ])
        r = self.client.post("/design-studio/save/", {"menu_config_json": payload})
        self.assertEqual(r.status_code, 302)

        menu = resolve_user_menu(staff, saved_menu_config=get_storage_adapter().get_settings(staff).get("menu_config"))
        sys_ids = [x["id"] for x in menu["system_items"]]
        main_ids = [x["id"] for x in menu["main_items"]]
        self.assertIn("design_studio", sys_ids)
        self.assertNotIn("design_studio", main_ids)

        # Move back to main
        payload2 = json.dumps([
            {"id": "home", "label": "Start", "icon": "bi-house", "display": "icon_text", "zone": "main", "visible": True, "order": 1},
            {"id": "design_studio", "label": "Studio", "icon": "bi-palette", "display": "icon_text", "zone": "main", "visible": True, "order": 2},
        ])
        self.client.post("/design-studio/save/", {"menu_config_json": payload2})
        menu2 = resolve_user_menu(staff, saved_menu_config=get_storage_adapter().get_settings(staff).get("menu_config"))
        self.assertIn("design_studio", [x["id"] for x in menu2["main_items"]])
        self.assertNotIn("design_studio", [x["id"] for x in menu2["system_items"]])

    def test_ops_backups_not_injected_when_app_has_own_profile_hub(self):
        from unittest.mock import patch
        from django.apps import apps as django_apps
        from django.test import override_settings
        from design_studio.menu import resolve_user_menu

        self.user.is_staff = True
        self.user.save()
        app_menu = [
            {"id": "dashboard", "url": "/", "default_label": "Dashboard", "icon": "bi-speedometer2", "zone": "main", "order": 1},
            {"id": "settings", "url": "/profile/", "default_label": "Einstellungen", "icon": "bi-gear", "zone": "utility", "display": "icon_only", "order": 2},
        ]
        orig_is_installed = django_apps.is_installed

        def fake_is_installed(name):
            if name == "ops_kit":
                return True
            if name == "auth_kit":
                return False
            return orig_is_installed(name)

        with override_settings(DESIGN_STUDIO_MENU_ITEMS=app_menu):
            with patch.object(django_apps, "is_installed", side_effect=fake_is_installed):
                res = resolve_user_menu(self.user)
        self.assertEqual([x["id"] for x in res["system_items"]], [])
        self.assertEqual([x["id"] for x in res["utility_items"]], ["settings"])

    def test_utility_gear_settings_promoted_to_system_hub_prevents_double_gear(self):
        from django.test import override_settings
        from design_studio.menu import resolve_user_menu

        self.user.is_staff = True
        self.user.save()
        app_menu = [
            {"id": "settings", "url": "/profile/", "default_label": "Einstellungen", "icon": "bi-gear", "zone": "utility", "display": "icon_only", "order": 1},
            {"id": "ops_backups", "url": "/ops/backups/", "default_label": "Datensicherung", "icon": "bi-shield-check", "zone": "system", "display": "icon_text", "order": 2, "staff_only": True},
        ]
        with override_settings(DESIGN_STUDIO_MENU_ITEMS=app_menu):
            res = resolve_user_menu(self.user)
        self.assertEqual([x["id"] for x in res["utility_items"]], [])
        self.assertEqual([x["id"] for x in res["system_items"]], ["settings", "ops_backups"])
        self.assertEqual(res["system_items"][0]["display"], "icon_text")

    def test_system_hub_tabs_include_renders_only_with_multiple_items(self):
        from django.template.loader import render_to_string

        single_html = render_to_string("design_studio/includes/system_hub_tabs.html", {
            "nav_system_active": True,
            "nav_system_items": [{"url": "/ops/backups/", "icon": "bi-shield-check", "label": "Backup", "is_active": True}],
        })
        self.assertEqual(single_html.strip(), "")

        multi_html = render_to_string("design_studio/includes/system_hub_tabs.html", {
            "nav_system_active": True,
            "nav_system_items": [
                {"url": "/profile/", "icon": "bi-person-gear", "label": "Einstellungen", "is_active": True},
                {"url": "/ops/backups/", "icon": "bi-shield-check", "label": "Datensicherung", "is_active": False},
            ],
        })
        self.assertIn("ds-system-hub-tabs", multi_html)
        self.assertIn("Einstellungen", multi_html)
        self.assertIn("Datensicherung", multi_html)

    def test_studio_menu_editor_renders_hierarchical_tree_and_table_views(self):
        staff = get_user_model().objects.create_user(username="tree_adm", password="pw", is_staff=True)
        self.client.force_login(staff)
        res = self.client.get("/design-studio/")
        self.assertEqual(res.status_code, 200)
        html = res.content.decode("utf-8")
        for needle in (
            'id="dsMenuViewToggleBar"',
            'id="dsMenuLivePreview"',
            'id="dsMenuTreeView"',
            'id="dsTreeZoneMain"',
            'id="dsTreeZoneUtility"',
            'id="dsTreeZoneSystem"',
            'id="dsMenuTableView"',
            'id="dsMenuTableBody"',
        ):
            self.assertIn(needle, html)

    def test_existing_non_staff_inherits_admin_theme_and_allow_user_design_toggle(self):
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context
        from design_studio.storage import get_storage_adapter

        User = get_user_model()
        admin = User.objects.create_user(username="site_admin_theme", password="pw", is_staff=True, is_superuser=True)
        demo = User.objects.create_user(username="demo_presse_existing", password="pw", is_staff=False)
        adapter = get_storage_adapter()

        # Admin sets custom color + allow_user_design=False
        self.client.force_login(admin)
        self.client.post("/design-studio/save/", {
            "kpi_ext_present": "1",
            "gradient_start": "#123456",
            "gradient_end": "#654321",
        })
        # Simulate demo_presse already having an old blue UserThemePreference row
        old_blue = adapter.get_settings(demo)
        old_blue["c1"] = "#6610f2"
        old_blue["menu_layout"] = "sidebar"
        adapter.save_settings(demo, old_blue)

        # When allow_user_design=False, demo_presse MUST still inherit #123456 from admin
        req = RequestFactory().get("/")
        req.user = demo
        ctx = theme_context(req)
        self.assertEqual(ctx["theme_studio"]["c1"], "#123456")

        # Non-staff cannot open or save /design-studio/ while allow_user_design=False
        self.client.force_login(demo)
        self.assertEqual(self.client.get("/design-studio/").status_code, 403)
        self.assertEqual(self.client.post("/design-studio/save/", {"app_preset": "finanz_serioes"}).status_code, 403)

        # Admin enables allow_user_design=True
        self.client.force_login(admin)
        self.client.post("/design-studio/save/", {
            "kpi_ext_present": "1",
            "gradient_start": "#123456",
            "gradient_end": "#654321",
            "theme_allow_user_design": "1",
        })
        self.client.force_login(demo)
        r_page = self.client.get("/design-studio/")
        self.assertEqual(r_page.status_code, 200)
        html = r_page.content.decode("utf-8")
        self.assertIn("App-Vorlage (1-Klick-Start)", html)
        self.assertNotIn("Menü-Studio", html)

        # Demo user applies finanz_serioes preset + genre
        self.client.post("/design-studio/save/", {"app_preset": "finanz_serioes"})
        self.client.post("/design-studio/save/", {"theme_default_genre": "technik", "theme_genre_photos_enabled": "1"})
        ctx2 = theme_context(req)
        self.assertEqual(ctx2["theme_studio"]["default_genre"], "technik")
        self.assertTrue(ctx2["theme_studio"]["genre_photos_enabled"])
        self.assertNotEqual(ctx2["theme_studio"]["c1"], "#123456")

    def test_anonymous_visitor_receives_site_admin_custom_genre_bg(self):
        import struct
        import tempfile
        from django.contrib.auth import get_user_model
        from django.contrib.auth.models import AnonymousUser
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import Client, RequestFactory
        from design_studio.context_processors import theme_context

        User = get_user_model()
        admin = User.objects.create_user(username="bg_admin", password="pw", is_staff=True, is_superuser=True)
        self.client.force_login(admin)
        ihdr = struct.pack(">IIBBBBB", 1280, 720, 8, 2, 0, 0, 0)
        png_bytes = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"
        with tempfile.TemporaryDirectory() as tmp:
            with self.settings(BASE_DIR=tmp):
                up = SimpleUploadedFile("bg.png", png_bytes, content_type="image/png")
                r_up = self.client.post("/design-studio/genre-bg/upload/", {"genre_key": "natur", "image": up})
                self.assertEqual(r_up.status_code, 200)
                self.client.post("/design-studio/save/", {"theme_default_genre": "natur", "theme_genre_photos_enabled": "1"})

                req = RequestFactory().get("/")
                req.user = AnonymousUser()
                ctx = theme_context(req)
                self.assertTrue(ctx["active_genre"].get("custom_photo_url", "").startswith("/design-studio/genre-bg/natur/"))

                anon = Client()
                r_bg = anon.get("/design-studio/genre-bg/natur/")
                self.assertEqual(r_bg.status_code, 200)
                self.assertIn("image/", r_bg["Content-Type"])

                from django.template.loader import render_to_string
                rendered_with_bg = render_to_string("design_studio/includes/body_attrs.html", ctx)
                self.assertIn('data-has-bg-photo="1"', rendered_with_bg)
                rendered_no_bg = render_to_string("design_studio/includes/body_attrs.html", {"active_genre": None, "theme_studio": ctx["theme_studio"]})
                self.assertNotIn("data-has-bg-photo", rendered_no_bg)

    def test_explicit_font_and_bg_svg_override_active_genre(self):
        from django.template.loader import render_to_string
        from design_studio.genres import get_genre_definition

        genre = get_genre_definition("meer")
        self.assertIsNotNone(genre)
        # 1. Explicit font_family='rounded' overrides genre font_head; 'auto' keeps it
        head_rounded = render_to_string("design_studio/includes/head.html", {
            "active_genre": genre,
            "theme_studio": {"font_family": "rounded"},
        })
        self.assertNotIn("Playfair Display", head_rounded)
        head_auto = render_to_string("design_studio/includes/head.html", {
            "active_genre": genre,
            "theme_studio": {"font_family": "auto"},
        })
        self.assertIn("Playfair Display", head_auto)

        # 2. bg_svg_mode='none' disables both layers; explicit 'grid' overrides genre svg; 'auto' keeps genre svg
        from django.contrib.auth import get_user_model
        u = get_user_model().objects.create_user(username="svg_u", password="pw")
        bg_none = render_to_string("design_studio/includes/bg_layer.html", {
            "user": u,
            "active_genre": genre,
            "theme_studio": {"bg_svg_mode": "none", "resolved_bg_svg": "none", "genre_photos_enabled": False},
        })
        self.assertNotIn("ds-genre-svg-layer", bg_none)
        self.assertNotIn("app-bg-svg-layer", bg_none)

        bg_grid = render_to_string("design_studio/includes/bg_layer.html", {
            "user": u,
            "active_genre": genre,
            "theme_studio": {"bg_svg_mode": "grid", "resolved_bg_svg": "grid", "genre_photos_enabled": False},
        })
        self.assertIn("app-bg-svg-layer", bg_grid)
        self.assertNotIn("ds-genre-svg-layer", bg_grid)

        bg_auto = render_to_string("design_studio/includes/bg_layer.html", {
            "user": u,
            "active_genre": genre,
            "theme_studio": {"bg_svg_mode": "auto", "resolved_bg_svg": "grid", "genre_photos_enabled": False},
        })
        self.assertIn("ds-genre-svg-layer", bg_auto)
        self.assertNotIn("app-bg-svg-layer", bg_auto)

        # 3. Standard (no genre) supports custom background upload + serving
        import struct, tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        admin2 = get_user_model().objects.create_user(username="std_admin", password="pw", is_staff=True, is_superuser=True)
        self.client.force_login(admin2)
        ihdr = struct.pack(">IIBBBBB", 1280, 720, 8, 2, 0, 0, 0)
        png_bytes = b"\x89PNG\r\n\x1a\n" + struct.pack(">I", len(ihdr)) + b"IHDR" + ihdr + b"\x00\x00\x00\x00"
        with tempfile.TemporaryDirectory() as tmp:
            with self.settings(BASE_DIR=tmp):
                up = SimpleUploadedFile("std.png", png_bytes, content_type="image/png")
                r_up = self.client.post("/design-studio/genre-bg/upload/", {"genre_key": "standard", "image": up})
                self.assertEqual(r_up.status_code, 200)
                self.assertIn("/design-studio/genre-bg/standard/", r_up.json()["url"])

    def test_ui_tokens_pinning_light_dark_separation_and_overwrite_protection(self):
        pinned = {
            "light": {
                "link_color": "#1d4ed8",
                "btn_primary_bg": "#059669",
                "control_active_bg": "#d97706",
                "tab_active_bg": "#eff6ff",
                "tab_active_text": "#1e3a8a",
                "tab_active_accent": "#2563eb",
                "tab_passive_bg": "#e2e8f0",
                "tab_hover_bg": "#dbeafe",
                "page_bg": "#f8fafc",
            },
            "dark": {
                "link_color": "#93c5fd",
                "btn_primary_style": "gradient",
                "tab_active_bg": "#1e293b",
                "tab_active_text": "#f8fafc",
            },
        }
        r = self.client.post("/design-studio/save/", {
            "kpi_ext_present": "1",
            "gradient_start": "#6610f2",
            "gradient_end": "#0d6efd",
            "theme_mood": "modern",
            "theme_bg_mode": "light",
            "theme_ui_tokens": json.dumps(pinned),
        })
        self.assertEqual(r.status_code, 302)
        html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn("--ds-link-color: #1D4ED8;", html)
        self.assertIn("--ds-btn-primary-fill: #059669;", html)
        self.assertIn("--ds-control-active-bg: #D97706;", html)
        self.assertIn("--ds-tab-active-bg: #EFF6FF;", html)
        self.assertIn("--ds-tab-active-text: #1E3A8A;", html)
        self.assertIn("--ds-tab-active-accent: #2563EB;", html)
        self.assertIn("--ds-tab-passive-bg: #E2E8F0;", html)
        self.assertIn("--ds-tab-hover-bg: #DBEAFE;", html)
        self.assertIn("--ds-tab-seamless-active-bg: #EFF6FF;", html)
        self.assertIn("--bs-body-bg: #F8FAFC;", html)

        # Changing base colors & mood must NOT overwrite pinned tokens
        self.client.post("/design-studio/save/", {
            "kpi_ext_present": "1",
            "gradient_start": "#ef4444",
            "gradient_end": "#f59e0b",
            "theme_mood": "serioes",
            "theme_bg_mode": "light",
        })
        html_after_base = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn("--ds-link-color: #1D4ED8;", html_after_base)
        self.assertIn("--ds-btn-primary-fill: #059669;", html_after_base)
        self.assertIn("--ds-tab-active-bg: #EFF6FF;", html_after_base)

        # Applying an app preset WITHOUT reset_pinned_tokens preserves both light & dark pins
        self.client.post("/design-studio/save/", {"app_preset": "neon_dark"})
        html_dark = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn("--ds-link-color: #93C5FD;", html_dark)
        self.assertIn("--ds-tab-active-bg: #1E293B;", html_dark)
        self.assertIn("--ds-tab-active-text: #F8FAFC;", html_dark)
        self.assertIn("--ds-btn-primary-fill: linear-gradient(", html_dark)

        # Export v2 carries ui_tokens for both modes; re-import restores them
        exp = json.loads(self.client.get("/design-studio/export/").content.decode("utf-8"))
        self.assertEqual(exp["version"], 2)
        self.assertEqual(exp["ui_tokens"]["light"]["link_color"], "#1D4ED8")
        self.assertEqual(exp["ui_tokens"]["dark"]["link_color"], "#93C5FD")

        # Applying preset WITH reset_pinned_tokens=1 clears pinned tokens
        self.client.post("/design-studio/save/", {"app_preset": "finanz_serioes", "reset_pinned_tokens": "1"})
        exp_reset = json.loads(self.client.get("/design-studio/export/").content.decode("utf-8"))
        self.assertEqual(exp_reset["ui_tokens"], {"light": {}, "dark": {}})

        # Re-importing saved v2 payload brings pinned tokens back
        imp = self.client.post(
            "/design-studio/import/",
            {"theme_json": json.dumps(exp)},
            HTTP_X_REQUESTED_WITH="XMLHttpRequest",
        )
        self.assertEqual(imp.status_code, 200)
        self.assertEqual(imp.json()["theme_studio"]["ui_tokens"]["light"]["link_color"], "#1D4ED8")

    def test_default_link_contrast_protection_and_genre_page_bg_guard(self):
        from django.template.loader import render_to_string
        from design_studio.engine import compute_theme_palette, contrast_ratio
        from design_studio.genres import GENRE_DEFINITIONS

        # Very pale light-blue primary on light background still gets contrast-safe link_color (>= 4.5:1)
        pal = compute_theme_palette(c1="#93C5FD", c2="#BAE6FD", mood_key="modern", bg_mode="light")
        ratio = contrast_ratio(pal["ui_tokens"]["link_color"], pal["ui_tokens"]["page_bg"])
        self.assertGreaterEqual(ratio, 4.5)

        # Genre bg_light must not override a pinned page_bg
        genre = {**GENRE_DEFINITIONS["poesie"], "key": "poesie"}
        pal_pinned = compute_theme_palette(
            c1="#3B82F6", c2="#10B981", mood_key="modern", bg_mode="light",
            ui_tokens={"light": {"page_bg": "#FFFFFF"}, "dark": {}},
        )
        head_pinned = render_to_string("design_studio/includes/head.html", {
            "active_genre": genre,
            "theme_studio": {"font_family": "sans"},
            "theme_palette": pal_pinned,
        })
        self.assertNotIn(f"background-color: {genre['bg_light']} !important;", head_pinned)
        self.assertIn("--bs-body-bg: #FFFFFF;", head_pinned)

    def test_workbench_preview_renders_active_passive_controls(self):
        html = self.client.get("/design-studio/").content.decode("utf-8")
        for expected in (
            'id="dsLiveStage"',
            'id="dsUiTokensInput"',
            'id="dsTokenAccordion"',
            'id="dsDemoSwOn"',
            'id="dsDemoSwOff"',
            'id="dsDemoRangeActive"',
            'ds-sim-focus',
            'ds-sim-hover',
            'ds-sim-tab-hover',
            'data-ds-pick="tabs"',
            'id="dsContrastTab"',
            'id="dsTokCol-tabs"',
            'ds-preview-footer',
            'id="dsCollapseSemanticStates"',
            'id="studioSwatchGrid"',
            'studio-workbench.js',
        ):
            self.assertIn(expected, html)

    def test_app_theme_palette_omitted_on_public_website(self):
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context
        from django.template.loader import render_to_string

        rf = RequestFactory()
        req_app = rf.get("/design-studio/")
        req_app.user = self.user
        ctx_app = theme_context(req_app)
        self.assertTrue(ctx_app["theme_palette_json"])
        self.assertFalse(ctx_app["ds_is_public_website"])
        head_app = render_to_string("design_studio/includes/head.html", ctx_app, request=req_app)
        self.assertIn("window.APP_THEME_PALETTE", head_app)

        req_pub = rf.get("/")
        req_pub.user = self.user
        req_pub._ds_is_public_website = True
        ctx_pub = theme_context(req_pub)
        self.assertEqual(ctx_pub["theme_palette_json"], "")
        self.assertTrue(ctx_pub["ds_is_public_website"])
        head_pub = render_to_string("design_studio/includes/head.html", ctx_pub, request=req_pub)
        self.assertNotIn("window.APP_THEME_PALETTE", head_pub)

    def test_kpi_url_overrides_and_kpi_card_attributes(self):
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context

        self.client.force_login(self.user)
        resp = self.client.post(
            "/design-studio/save/",
            {
                "kpi_ext_present": "1",
                "kpi_click_navigation": "on",
                "kpi_url_overrides_text": "cockpit.pages = /custom/pages/\nNews-Beiträge = tab:#news-section",
            },
        )
        self.assertEqual(resp.status_code, 302)

        rf = RequestFactory()
        req = rf.get("/design-studio/")
        req.user = self.user
        ctx = theme_context(req)
        self.assertEqual(
            ctx["theme_studio"]["kpi_url_overrides"],
            {"cockpit.pages": "/custom/pages/", "News-Beiträge": "tab:#news-section"},
        )
        attrs = render_to_string("design_studio/includes/body_attrs.html", ctx, request=req)
        self.assertIn("data-kpi-overrides=", attrs)
        self.assertIn("cockpit.pages", attrs)

        card_html = render_to_string(
            "design_studio/components/kpi_card.html",
            {"kpi_id": "cockpit.pages", "title": "Seiten", "value": 9, "target_url": "/site/manage/"},
        )
        self.assertIn('data-kpi-id="cockpit.pages"', card_html)
        self.assertIn('data-target-url="/site/manage/"', card_html)
        self.assertIn("kpi-clickable", card_html)

    def test_oklch_gradient_configurator_2_and_3_colors_linear_radial_conic(self):
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context
        from design_studio.engine import build_gradient_css, parse_import_payload

        # 1. Pure engine unit checks
        self.assertEqual(
            build_gradient_css({"c1": "#112233", "c2": "#445566", "gradient_type": "linear", "gradient_space": "oklch", "gradient_angle": 90}),
            "linear-gradient(90deg in oklch, #112233 0%, #445566 100%)",
        )
        self.assertEqual(
            build_gradient_css({
                "c1": "#112233", "c2": "#445566", "c3": "#ff00aa", "gradient_use_c3": True,
                "gradient_mid_pos": 35, "gradient_type": "radial", "gradient_radial_shape": "circle at top left",
                "gradient_space": "oklch", "gradient_hue_mode": "longer",
            }),
            "radial-gradient(circle at top left in oklch longer hue, #112233 0%, #ff00aa 35%, #445566 100%)",
        )
        self.assertEqual(
            build_gradient_css({"c1": "#112233", "c2": "#445566", "gradient_type": "conic", "gradient_angle": 180, "gradient_space": "srgb"}),
            "conic-gradient(from 180deg, #112233 0%, #445566 100%)",
        )

        # 2. Save via studio POST and verify head.html + admin-theme.css + export/import
        self.client.force_login(self.user)
        resp = self.client.post(
            "/design-studio/save/",
            {
                "gradient_start": "#3b82f6",
                "gradient_end": "#f59e0b",
                "gradient_mid": "#ec4899",
                "gradient_cfg_present": "1",
                "gradient_use_c3": "on",
                "gradient_type": "linear",
                "gradient_space": "oklch",
                "gradient_hue_mode": "shorter",
                "gradient_angle": "120",
                "gradient_mid_pos": "40",
            },
        )
        self.assertEqual(resp.status_code, 302)
        expected_grad = "linear-gradient(120deg in oklch, #3b82f6 0%, #ec4899 40%, #f59e0b 100%)"

        rf = RequestFactory()
        req = rf.get("/design-studio/")
        req.user = self.user
        ctx = theme_context(req)
        self.assertEqual(ctx["theme_studio"]["gradient_css"], expected_grad)

        head_html = render_to_string("design_studio/includes/head.html", ctx, request=req)
        self.assertIn(expected_grad, head_html)

        from django.urls import reverse
        admin_css = self.client.get(reverse("design_studio:admin_css"))
        self.assertEqual(admin_css.status_code, 200)
        self.assertIn(expected_grad, admin_css.content.decode("utf-8"))

        exported = parse_import_payload(ctx["theme_studio"])
        self.assertEqual(exported["gradient_space"], "oklch")
        self.assertTrue(exported["gradient_use_c3"])
        self.assertEqual(exported["gradient_mid_pos"], 40)

    def test_branding_partial_and_next_redirect(self):
        self.client.force_login(self.user)
        r_get = self.client.get("/design-studio/branding/")
        self.assertEqual(r_get.status_code, 200)
        self.assertContains(r_get, 'action="/design-studio/branding/"')
        r_post = self.client.post(
            "/design-studio/branding/",
            {"org_name": "Test Verein", "next": "/accounts/profile/?tab=branding"},
        )
        self.assertEqual(r_post.status_code, 302)
        self.assertEqual(r_post["Location"], "/accounts/profile/?tab=branding")


class MediaHandlingTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.user = User.objects.create_user(username="media_admin", password="pw", is_staff=True, is_superuser=True)
        self.client.force_login(self.user)

    def _make_pil_bytes(self, w, h, fmt="JPEG", color=(40, 120, 200), exif_orientation=None):
        from io import BytesIO
        from PIL import Image

        img = Image.new("RGB", (w, h), color=color)
        buf = BytesIO()
        save_kw = {}
        if exif_orientation is not None:
            exif = img.getexif()
            exif[0x0112] = exif_orientation
            save_kw["exif"] = exif.tobytes()
        img.save(buf, format=fmt, **save_kw)
        return buf.getvalue()

    def test_media_specs_and_card_tier_mapping(self):
        from design_studio.media_specs import MEDIA_PRESETS, get_preset_spec, resolve_card_tier

        self.assertEqual(set(MEDIA_PRESETS.keys()), {"page_bg", "hero", "banner", "cards", "gallery", "profile", "social"})
        self.assertEqual(get_preset_spec("page_bg", "landscape")["width"], 2560)
        self.assertEqual(get_preset_spec("hero", "portrait")["height"], 1350)
        self.assertEqual(get_preset_spec("banner", "landscape")["height"], 600)
        self.assertEqual(get_preset_spec("gallery", "square", "thumb")["width"], 600)
        self.assertEqual(get_preset_spec("profile", "square")["width"], 512)
        self.assertEqual(get_preset_spec("social", "landscape")["width"], 1200)
        self.assertEqual(resolve_card_tier("xs"), "sm")
        self.assertEqual(resolve_card_tier("s"), "sm")
        self.assertEqual(resolve_card_tier("m"), "md")
        self.assertEqual(resolve_card_tier("l"), "md")
        self.assertEqual(resolve_card_tier("xl"), "lg")

    def test_pipeline_cards_multi_tier_no_upscale_and_exif(self):
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from design_studio.media_pipeline import process_and_store_media

        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp, MEDIA_URL="/media/"):
                # 1. Large card image -> generates sm, md, lg WebP variants
                raw = self._make_pil_bytes(2400, 1600, fmt="JPEG")
                asset = process_and_store_media(
                    SimpleUploadedFile("news.jpg", raw, content_type="image/jpeg"),
                    category="cards",
                    orientation="landscape",
                    title="Ausstellung",
                    tags="kunst, vernissage",
                    user=self.user,
                )
                self.assertEqual(asset.mime_type, "image/webp")
                self.assertEqual(set(asset.variants_json.keys()), {"sm", "md", "lg"})
                self.assertEqual((asset.variants_json["sm"]["width"], asset.variants_json["sm"]["height"]), (400, 267))
                self.assertEqual((asset.variants_json["md"]["width"], asset.variants_json["md"]["height"]), (800, 533))
                self.assertEqual((asset.variants_json["lg"]["width"], asset.variants_json["lg"]["height"]), (1200, 800))
                self.assertIn("400w", asset.get_srcset())
                self.assertIn("800w", asset.get_srcset())
                self.assertIn("1200w", asset.get_srcset())

                # 2. Small source image -> never upscaled
                small_raw = self._make_pil_bytes(300, 200, fmt="PNG")
                small_asset = process_and_store_media(
                    SimpleUploadedFile("small.png", small_raw, content_type="image/png"),
                    category="hero",
                    orientation="landscape",
                    auto_portrait=False,
                    user=self.user,
                )
                self.assertLessEqual(small_asset.width, 300)
                self.assertLessEqual(small_asset.height, 200)

                # 3. EXIF rotated smartphone photo (Orientation=6: 90° CW -> 600x1000 becomes 1000x600)
                rot_raw = self._make_pil_bytes(600, 1000, fmt="JPEG", exif_orientation=6)
                rot_asset = process_and_store_media(
                    SimpleUploadedFile("iphone.jpg", rot_raw, content_type="image/jpeg"),
                    category="gallery",
                    orientation="landscape",
                    user=self.user,
                )
                self.assertIn("thumb", rot_asset.variants_json)
                self.assertEqual(rot_asset.variants_json["thumb"]["width"], 600)
                self.assertEqual(rot_asset.variants_json["thumb"]["height"], 600)

                # 4. Hero landscape generates automatic portrait variant for <768px art direction
                hero_raw = self._make_pil_bytes(2000, 1400, fmt="JPEG")
                hero_asset = process_and_store_media(
                    SimpleUploadedFile("hero.jpg", hero_raw, content_type="image/jpeg"),
                    category="hero",
                    orientation="landscape",
                    user=self.user,
                )
                self.assertIsNotNone(hero_asset.get_portrait_variant())

    def test_media_api_and_ds_picture_templatetag(self):
        import tempfile
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.template import Context, Template
        from django.test import override_settings
        from design_studio.models import MediaAsset

        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp, MEDIA_URL="/media/"):
                # Upload via API
                raw = self._make_pil_bytes(1920, 1080, fmt="JPEG")
                resp = self.client.post(
                    "/design-studio/api/media/upload/",
                    {
                        "file": SimpleUploadedFile("stage.jpg", raw, content_type="image/jpeg"),
                        "category": "hero",
                        "orientation": "landscape",
                        "alt_text": "Bühne",
                        "tags": "buehne, event",
                    },
                )
                self.assertEqual(resp.status_code, 201)
                data = resp.json()
                self.assertTrue(data["ok"])
                asset_id = data["asset"]["id"]
                self.assertTrue(data["asset"]["has_portrait"])

                # Filter via API (exact match & relaxed)
                r_exact = self.client.get("/design-studio/api/media/?category=hero&orientation=landscape&q=buehne")
                self.assertEqual(r_exact.status_code, 200)
                self.assertEqual(r_exact.json()["count"], 1)

                r_miss = self.client.get("/design-studio/api/media/?category=banner&orientation=portrait")
                self.assertEqual(r_miss.json()["count"], 0)

                r_relax = self.client.get("/design-studio/api/media/?category=banner&orientation=portrait&relaxed=1")
                self.assertEqual(r_relax.json()["count"], 1)

                # Render {% ds_picture %} for Hero (<picture> + fetchpriority="high" + width/height)
                asset = MediaAsset.objects.get(pk=asset_id)
                tpl = Template('{% load design_studio_media %}{% ds_picture asset category="hero" alt="Bühne" %}')
                html = tpl.render(Context({"asset": asset}))
                self.assertIn("<picture", html)
                self.assertIn('media="(max-width: 767.98px)"', html)
                self.assertIn('fetchpriority="high"', html)
                self.assertIn('width="1920"', html)
                self.assertIn('height="1080"', html)

                # Media Library page & Designer-Kit section render cleanly
                r_lib = self.client.get("/design-studio/media/")
                self.assertEqual(r_lib.status_code, 200)
                self.assertIn("Bildformate & Medien-Standards", r_lib.content.decode("utf-8"))

                # Delete via API
                r_del = self.client.post(f"/design-studio/api/media/{asset_id}/delete/")
                self.assertEqual(r_del.status_code, 200)
                self.assertFalse(MediaAsset.objects.filter(pk=asset_id).exists())

    def test_adblock_safe_media_paths_and_keep_aspect(self):
        import tempfile
        from django.core.files.base import ContentFile
        from django.core.files.storage import default_storage
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from design_studio.media_pipeline import process_and_store_media
        from design_studio.models import MediaAsset

        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp, MEDIA_URL="/media/"):
                raw = self._make_pil_bytes(1000, 1500, fmt="JPEG")
                b_asset = process_and_store_media(
                    SimpleUploadedFile("aktion.jpg", raw, content_type="image/jpeg"),
                    category="banner",
                    orientation="landscape",
                    keep_aspect=True,
                )
                self.assertIn("design_studio/media/img/img_", b_asset.file.name)
                self.assertNotIn("banner", b_asset.file.name.lower())
                # keep_aspect=True preserves portrait ratio (2:3) instead of cropping to 16:5
                self.assertLess(b_asset.width, b_asset.height)

                s_asset = process_and_store_media(
                    SimpleUploadedFile("og.jpg", raw, content_type="image/jpeg"),
                    category="social",
                    orientation="landscape",
                )
                self.assertNotIn("social", s_asset.file.name.lower())

                # Legacy /banner/ file gets migrated cleanly by management command
                legacy_path = default_storage.save(
                    "design_studio/media/banner/banner_landscape_std_100x50_deadbeef.webp",
                    ContentFile(raw),
                )
                legacy_asset = MediaAsset.objects.create(
                    title="Legacy",
                    category="banner",
                    orientation="landscape",
                    file=legacy_path,
                    width=100,
                    height=50,
                    variants_json={"std": {"path": legacy_path, "url": default_storage.url(legacy_path), "width": 100, "height": 50}},
                )
                call_command("design_studio_migrate_media_paths", verbosity=0)
                legacy_asset.refresh_from_db()
                self.assertNotIn("banner", legacy_asset.file.name.lower())
                self.assertIn("design_studio/media/img/img_", legacy_asset.file.name)
                self.assertTrue(default_storage.exists(legacy_asset.file.name))

    def test_upload_api_applies_normalized_crop_box(self):
        import io
        import json as _json
        import tempfile
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from design_studio.models import MediaAsset

        # Create 400x200 image: left half pure red, right half pure blue
        img = Image.new("RGB", (400, 200), (220, 20, 20))
        img.paste(Image.new("RGB", (200, 200), (20, 40, 230)), (200, 0))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        raw = buf.getvalue()

        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp, MEDIA_URL="/media/"):
                resp = self.client.post(
                    "/design-studio/api/media/upload/",
                    {
                        "file": SimpleUploadedFile("split.png", raw, content_type="image/png"),
                        "category": "profile",
                        "orientation": "square",
                        "crop_box": _json.dumps({"x": 0.5, "y": 0.0, "w": 0.5, "h": 1.0}),
                    },
                )
                self.assertEqual(resp.status_code, 201)
                asset = MediaAsset.objects.get(pk=resp.json()["asset"]["id"])
                self.assertEqual(asset.width, 200)
                self.assertEqual(asset.height, 200)
                with Image.open(asset.file.path) as out:
                    r, g, b = out.convert("RGB").getpixel((100, 100))
                self.assertGreater(b, 180)
                self.assertLess(r, 80)

    def test_dashboard_role_layout_switcher_and_resolution(self):
        from django.contrib.auth.models import Group
        from django.template.loader import render_to_string
        from django.test import RequestFactory
        from design_studio.context_processors import theme_context

        User = get_user_model()
        role_group = Group.objects.create(name="Dozenten")
        member = User.objects.create_user(username="dozent_u", password="pw", is_staff=False)
        member.groups.add(role_group)

        # Admin saves site default
        resp_site = self.client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({
                "page_key": "home",
                "scope": "site",
                "layout": {"kpi_card_size": "compact", "hidden_kpis": ["kpi_a"]},
            }),
            content_type="application/json",
        )
        self.assertEqual(resp_site.status_code, 200)
        self.assertTrue(resp_site.json()["ok"])

        # Admin saves role layout for Dozenten
        resp_role = self.client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({
                "page_key": "home",
                "scope": "role",
                "role": "Dozenten",
                "layout": {"kpi_card_size": "pill", "hidden_kpis": ["kpi_b"], "widget_spans": {"w1": "12"}},
            }),
            content_type="application/json",
        )
        self.assertEqual(resp_role.status_code, 200)
        self.assertEqual(resp_role.json()["role"], "Dozenten")

        # Unknown role -> 400
        resp_bad = self.client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({"page_key": "home", "scope": "role", "role": "NichtVorhanden", "layout": {}}),
            content_type="application/json",
        )
        self.assertEqual(resp_bad.status_code, 400)

        # Non-admin cannot save role layout -> 403
        member_client = Client()
        member_client.force_login(member)
        resp_forbid = member_client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({"page_key": "home", "scope": "role", "role": "Dozenten", "layout": {}}),
            content_type="application/json",
        )
        self.assertEqual(resp_forbid.status_code, 403)

        # Member resolves role layout over site default
        rf = RequestFactory()
        req_m = rf.get("/")
        req_m.user = member
        ctx_m = theme_context(req_m)
        m_layouts = json.loads(ctx_m["ds_dashboard_layouts_json"])
        self.assertEqual(m_layouts["home"]["kpi_card_size"], "pill")
        self.assertEqual(m_layouts["home"]["hidden_kpis"], ["kpi_b"])
        self.assertEqual(ctx_m["ds_dashboard_roles"], [])
        html_m = render_to_string("design_studio/layouts/dashboard.html", ctx_m, request=req_m)
        self.assertNotIn("dsDashTargetRole", html_m)

        # Admin sees role switcher & role layouts in context and template
        req_a = rf.get("/")
        req_a.user = self.user
        ctx_a = theme_context(req_a)
        self.assertIn("Dozenten", ctx_a["ds_dashboard_roles"])
        a_role_layouts = json.loads(ctx_a["ds_dashboard_role_layouts_json"])
        self.assertEqual(a_role_layouts["Dozenten"]["home"]["kpi_card_size"], "pill")
        html_a = render_to_string("design_studio/layouts/dashboard.html", ctx_a, request=req_a)
        self.assertIn("dsDashTargetRole", html_a)
        self.assertIn("Dozenten", html_a)

        # Member personal override takes precedence over role layout
        resp_personal = member_client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({"page_key": "home", "scope": "user", "layout": {"kpi_card_size": "large"}}),
            content_type="application/json",
        )
        self.assertEqual(resp_personal.status_code, 200)
        ctx_m2 = theme_context(req_m)
        self.assertEqual(json.loads(ctx_m2["ds_dashboard_layouts_json"])["home"]["kpi_card_size"], "large")

        # Admin resets role layout -> removed from dashboard_role_layouts
        resp_reset = self.client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({"page_key": "home", "scope": "role", "role": "Dozenten", "reset": True}),
            content_type="application/json",
        )
        self.assertEqual(resp_reset.status_code, 200)
        ctx_a2 = theme_context(req_a)
        self.assertEqual(json.loads(ctx_a2["ds_dashboard_role_layouts_json"]), {})

    def test_server_side_role_preview_middleware_and_css_fix(self):
        from pathlib import Path
        from django.contrib.auth.models import Group

        User = get_user_model()
        Group.objects.get_or_create(name="Dozenten")
        non_admin = User.objects.create_user(username="plain_u", password="pw", is_staff=False)

        # Non-admin rejected from preview-role endpoint
        c_plain = Client()
        c_plain.force_login(non_admin)
        r_forbid = c_plain.post(
            "/design-studio/preview-role/",
            data=json.dumps({"role": "Dozenten"}),
            content_type="application/json",
        )
        self.assertEqual(r_forbid.status_code, 403)

        # Unknown role rejected with 400
        r_bad = self.client.post(
            "/design-studio/preview-role/",
            data=json.dumps({"role": "Unbekannt"}),
            content_type="application/json",
        )
        self.assertEqual(r_bad.status_code, 400)

        # Admin activates role preview for Dozenten
        r_on = self.client.post(
            "/design-studio/preview-role/",
            data=json.dumps({"role": "Dozenten"}),
            content_type="application/json",
        )
        self.assertEqual(r_on.status_code, 200)
        self.assertEqual(r_on.json()["role"], "Dozenten")

        # App view sees proxied user as non-staff Dozenten (and ORM query succeeds)
        r_json = self.client.get("/test-dash/?json=1")
        self.assertEqual(r_json.status_code, 200)
        data = r_json.json()
        self.assertFalse(data["is_staff"])
        self.assertFalse(data["is_superuser"])
        self.assertEqual(data["groups"], ["Dozenten"])
        self.assertTrue(data["has_offerings"])
        self.assertFalse(data["has_finance"])

        # Rendered dashboard shows preview banner & admin role switcher
        r_html = self.client.get("/test-dash/")
        self.assertEqual(r_html.status_code, 200)
        html = r_html.content.decode("utf-8")
        self.assertIn("Rollen-Vorschau aktiv: Dozenten", html)
        self.assertIn("dsDashTargetRole", html)
        self.assertIn('data-ds-preview-role="Dozenten"', html)

        # Admin can still save role layout while preview is active
        r_save = self.client.post(
            "/design-studio/dashboard-layout/",
            data=json.dumps({
                "page_key": "test_dash",
                "scope": "role",
                "role": "Dozenten",
                "layout": {"kpi_card_size": "pill"},
            }),
            content_type="application/json",
        )
        self.assertEqual(r_save.status_code, 200)
        self.assertTrue(r_save.json()["ok"])

        # Exit preview mode via form POST -> back to real admin
        r_off = self.client.post("/design-studio/preview-role/", {"role": "", "next": "/test-dash/"})
        self.assertEqual(r_off.status_code, 302)
        r_admin = self.client.get("/test-dash/?json=1").json()
        self.assertTrue(r_admin["is_staff"])

        # CSS prevents flex-wrap pill buttons inside h-100 card-body from stretching vertically
        css = (Path(BASE_DIR) / "design_studio" / "static" / "design_studio" / "css" / "design-studio.css").read_text(encoding="utf-8")
        self.assertIn(".card-body.d-flex.flex-wrap", css)
        self.assertIn("align-content: flex-start;", css)

    def test_kpi_card_header_actions_style_cascade_and_studio_preview(self):
        from pathlib import Path
        from django.template.loader import render_to_string
        from django.test import RequestFactory

        rf = RequestFactory()
        req = rf.get("/")
        req.user = self.user

        # kpi_card.html groups icon in .kpi-header-actions and sets WCAG contrast token
        card_html = render_to_string(
            "design_studio/components/kpi_card.html",
            {"title": "Beiträge", "value": "27", "icon": "bi-people", "state": 3, "target_url": "/beitraege/"},
            request=req,
        )
        self.assertIn("kpi-header-actions", card_html)
        self.assertIn("--card-text: var(--theme-state-3-contrast", card_html)

        # Studio page renders --theme-state-1-contrast and live KPI preview cards in #dsLiveStage
        studio_html = self.client.get("/design-studio/").content.decode("utf-8")
        self.assertIn("--theme-state-1-contrast:", studio_html)
        self.assertIn("ds-preview-kpi-grid", studio_html)
        self.assertIn("metric-card", studio_html)

        # CSS cascade: data-kpi-style rules appear AFTER data-card-surface .metric-card rules with (0,4,1) specificity
        css = (Path(BASE_DIR) / "design_studio" / "static" / "design_studio" / "css" / "design-studio.css").read_text(encoding="utf-8")
        idx_surface = css.index('body[data-card-surface="brutal"] .metric-card')
        idx_accent_left = css.index('body[data-card-surface][data-kpi-style="accent_left"] .card.metric-card')
        idx_minimal = css.index('body[data-card-surface][data-kpi-style="minimal"] .card.metric-card')
        idx_filled = css.index('body[data-card-surface][data-kpi-style="filled"] .card.metric-card')
        self.assertGreater(idx_accent_left, idx_surface)
        self.assertGreater(idx_minimal, idx_surface)
        self.assertGreater(idx_filled, idx_surface)

    def test_nav_sliding_pill_cascade_reduced_motion_and_js(self):
        from pathlib import Path

        css = (Path(BASE_DIR) / "design_studio" / "static" / "design_studio" / "css" / "design-studio.css").read_text(encoding="utf-8")
        js = (Path(BASE_DIR) / "design_studio" / "static" / "design_studio" / "js" / "design-studio.js").read_text(encoding="utf-8")

        # Webnav gradient pill rule must come AFTER app glass rule and have higher specificity
        idx_app_glass = css.index('body[data-menu-style="glass"] .nav-sliding-pill')
        idx_web_grad = css.index('body .app-navbar.site-webnav-style-gradient .nav-sliding-pill')
        self.assertGreater(idx_web_grad, idx_app_glass)

        # prefers-reduced-motion must NOT hide .nav-sliding-pill with display: none
        self.assertNotIn('.nav-sliding-pill { display: none !important; }', css)
        self.assertIn('.nav-sliding-pill { transition: none !important; }', css)

        # Burger menu transparent item override & active pill integration
        self.assertIn('#navbarContent .nav-pill-track.ds-pill-ready .nav-item', css)
        self.assertIn('ds-pill-has-active', css)

        # JS uses mouseover/mouseleave, active resting pill, collapse reposition & readyState guard
        self.assertIn("track.addEventListener('mouseover'", js)
        self.assertIn("track.addEventListener('mouseleave'", js)
        self.assertIn("shown.bs.collapse", js)
        self.assertIn("ds-pill-has-active", js)
        self.assertIn("document.readyState === 'loading'", js)

    def test_card_header_button_contrast_safety_net_and_doctor_guard(self):
        import tempfile
        from io import StringIO
        from pathlib import Path
        from django.core.management import call_command
        from django.core.management.base import CommandError
        from django.test import override_settings

        css = (Path(BASE_DIR) / "design_studio" / "static" / "design_studio" / "css" / "design-studio.css").read_text(encoding="utf-8")
        self.assertIn('body[data-card-surface="liquid"] .card-header .btn-outline-light', css)
        self.assertIn('body:not([data-card-surface="liquid"]) .card:not(.metric-card) > .card-header:not(.bg-white):not(.bg-light):not(.bg-transparent):not(.bg-body-tertiary) .btn-outline-danger', css)

        with tempfile.TemporaryDirectory() as tmp:
            tpl_dir = Path(tmp) / "templates"
            tpl_dir.mkdir()
            (tpl_dir / "bad.html").write_text(
                '<div class="card-header"><button class="btn btn-outline-light">Bad</button></div>',
                encoding="utf-8",
            )
            with override_settings(BASE_DIR=Path(tmp)):
                with self.assertRaises(CommandError):
                    call_command("design_studio_doctor", "--strict", stdout=StringIO())

    def test_security_guard_open_redirect_headers_methods_and_login_rate_limit(self):
        from django.contrib.auth.models import AnonymousUser
        from django.core.cache import cache
        from django.http import HttpResponse, HttpResponseRedirect
        from django.test import RequestFactory, override_settings
        from design_studio.middleware import RolePreviewMiddleware, SecurityGuardMiddleware
        from design_studio.security import allow_external_redirect, safe_redirect

        cache.clear()
        rf = RequestFactory()

        # 1. Open redirect blocked in enforce mode (via RolePreviewMiddleware zero-touch hook)
        mw = RolePreviewMiddleware(lambda req: HttpResponseRedirect("https://evil.example/phish"))
        req = rf.get("/any/", HTTP_HOST="app.example.org")
        req.user = AnonymousUser()
        req.session = {}
        resp = mw(req)
        self.assertEqual(resp.status_code, 302)
        self.assertEqual(resp["Location"], "/")
        self.assertEqual(resp["X-Content-Type-Options"], "nosniff")
        self.assertEqual(resp["X-Frame-Options"], "SAMEORIGIN")
        self.assertEqual(resp["Referrer-Policy"], "strict-origin-when-cross-origin")

        # 2. Protocol-relative & backslash redirect tricks blocked
        for bad_target in ("//evil.example/x", r"/\evil.example/x"):
            mw_bad = SecurityGuardMiddleware(lambda req, t=bad_target: HttpResponseRedirect(t))
            r_bad = mw_bad(rf.get("/x/", HTTP_HOST="app.example.org"))
            self.assertEqual(r_bad["Location"], "/")

        # 3. Relative redirect, allowed host, and explicit opt-out remain intact
        mw_rel = SecurityGuardMiddleware(lambda req: HttpResponseRedirect("/intern/ok/"))
        self.assertEqual(mw_rel(rf.get("/x/", HTTP_HOST="app.example.org"))["Location"], "/intern/ok/")

        with override_settings(DS_ALLOWED_REDIRECT_HOSTS=["checkout.stripe.com"]):
            mw_wl = SecurityGuardMiddleware(lambda req: HttpResponseRedirect("https://checkout.stripe.com/pay"))
            self.assertEqual(mw_wl(rf.get("/x/", HTTP_HOST="app.example.org"))["Location"], "https://checkout.stripe.com/pay")

        mw_opt = SecurityGuardMiddleware(lambda req: allow_external_redirect(HttpResponseRedirect("https://partner.example/go")))
        self.assertEqual(mw_opt(rf.get("/x/", HTTP_HOST="app.example.org"))["Location"], "https://partner.example/go")

        # 4. report_only does not rewrite Location
        with override_settings(DS_OPEN_REDIRECT_MODE="report_only"):
            mw_ro = SecurityGuardMiddleware(lambda req: HttpResponseRedirect("https://evil.example/ro"))
            self.assertEqual(mw_ro(rf.get("/x/", HTTP_HOST="app.example.org"))["Location"], "https://evil.example/ro")

        # 5. safe_redirect helper
        r_sr = safe_redirect(rf.get("/x/", HTTP_HOST="app.example.org"), "https://evil.example", fallback="/home/")
        self.assertEqual(r_sr["Location"], "/home/")

        # 6. TRACE method blocked with 405
        mw_ok = SecurityGuardMiddleware(lambda req: HttpResponse("ok"))
        r_trace = mw_ok(rf.generic("TRACE", "/x/", HTTP_HOST="app.example.org"))
        self.assertEqual(r_trace.status_code, 405)

        # 7. Login POST brute-force rate limit (X-Forwarded-For aware)
        cache.clear()
        with override_settings(DS_LOGIN_RATE_LIMIT_MAX_ATTEMPTS=2):
            mw_fail_login = SecurityGuardMiddleware(lambda req: HttpResponse("invalid", status=200))
            for _ in range(2):
                req_l = rf.post("/accounts/login/", HTTP_X_FORWARDED_FOR="198.51.100.7, 10.0.0.1")
                req_l.user = AnonymousUser()
                self.assertEqual(mw_fail_login(req_l).status_code, 200)
            req_blocked = rf.post("/accounts/login/", HTTP_X_FORWARDED_FOR="198.51.100.7, 10.0.0.1")
            req_blocked.user = AnonymousUser()
            r_429 = mw_fail_login(req_blocked)
            self.assertEqual(r_429.status_code, 429)
            self.assertIn("Retry-After", r_429)

    def test_ds_security_audit_scanner(self):
        import tempfile
        from io import StringIO
        from pathlib import Path
        from django.core.management import call_command

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "views.py").write_text(
                "from django.shortcuts import redirect\n"
                "@csrf_exempt\n"
                "def bad_view(request):\n"
                "    nxt = request.POST.get('next')\n"
                "    return redirect(nxt)\n"
                "def ok_view(request):\n"
                "    nxt = request.POST.get('next')\n"
                "    return safe_redirect(request, nxt)\n"
                "def cmd():\n"
                "    subprocess.run('ls', shell=True)\n",
                encoding="utf-8",
            )
            (p / "tpl.html").write_text("<div>{{ user_html|safe }}</div>\n", encoding="utf-8")

            out = StringIO()
            call_command("ds_security_audit", "--path", str(p), "--json", stdout=out)
            report = json.loads(out.getvalue())
            rules = {f["rule"] for f in report["findings"]}
            self.assertIn("open_redirect", rules)
            self.assertIn("csrf_exempt", rules)
            self.assertIn("subprocess_shell_true", rules)
            self.assertIn("template_safe_filter", rules)
            # Only the unsafe redirect (line 5) should be flagged, not ok_view (line 8)
            or_lines = [f["line"] for f in report["findings"] if f["rule"] == "open_redirect"]
            self.assertEqual(or_lines, [5])

    def test_gedenken_erinnerung_preset_applies_light_earth_serif_and_high_contrast(self):
        from design_studio.engine import APP_PRESETS, DEFAULT_SETTINGS, compute_theme_palette, contrast_ratio
        from design_studio.presets import apply_theme_preset

        self.assertIn("gedenken_erinnerung", APP_PRESETS)
        merged, label = apply_theme_preset(DEFAULT_SETTINGS, "gedenken_erinnerung", reset_pinned_tokens=True, is_admin=True)
        self.assertEqual(str(label), "Gedenken & Erinnerung")
        self.assertEqual(merged["mood"], "earth")
        self.assertEqual(merged["bg_mode"], "light")
        self.assertEqual(merged["font_family"], "serif")
        self.assertEqual(merged["contrast_mode"], "strict")
        pal = compute_theme_palette(
            c1=merged["c1"], c2=merged["c2"], mood_key=merged["mood"],
            bg_mode=merged["bg_mode"], contrast_mode=merged["contrast_mode"],
        )
        self.assertGreaterEqual(contrast_ratio(pal["ui_tokens"]["text_color"], pal["ui_tokens"]["page_bg"]), 4.5)
        self.assertGreaterEqual(contrast_ratio(pal["ui_tokens"]["link_color"], pal["ui_tokens"]["page_bg"]), 4.5)
        self.assertEqual(pal["ui_tokens"]["input_bg"], pal["ui_tokens"]["page_bg"])

    def test_menu_default_parent_id_and_auto_inject_flag(self):
        from django.test import override_settings
        from design_studio.menu import resolve_user_menu

        items = [
            {"id": "shop", "url": "/shop/", "default_label": "Shop", "icon": "bi-shop", "zone": "main", "order": 1},
            {"id": "finder", "url": "/finder/", "default_label": "Finder", "icon": "bi-compass", "zone": "main", "parent_id": "shop", "order": 2},
        ]
        with override_settings(DESIGN_STUDIO_MENU_ITEMS=items, DESIGN_STUDIO_AUTO_INJECT_KIT_MENUS=False):
            menu = resolve_user_menu(self.user)
            self.assertEqual([m["id"] for m in menu["main_items"]], ["shop"])
            self.assertEqual([c["id"] for c in menu["main_items"][0]["children"]], ["finder"])
            # Explicit user override with empty parent_id promotes child back to top level
            menu_ov = resolve_user_menu(self.user, saved_menu_config=[{"id": "finder", "parent_id": ""}])
            self.assertEqual([m["id"] for m in menu_ov["main_items"]], ["shop", "finder"])


if __name__ == "__main__":
    from django.test.runner import DiscoverRunner
    call_command("migrate", verbosity=0)
    runner = DiscoverRunner(verbosity=2)
    failures = runner.run_tests(["tests.test_design_studio"])
    sys.exit(bool(failures))
