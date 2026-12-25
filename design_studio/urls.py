from django.urls import path

from . import views

app_name = "design_studio"

urlpatterns = [
    path("", views.studio_view, name="studio"),
    path("branding/", views.branding_view, name="branding"),
    path("features/save/", views.features_save_view, name="features_save"),
    path("save/", views.save_studio_view, name="save"),
    path("toggle-night/", views.toggle_night_mode_view, name="toggle_night"),
    path("toggle-menu-layout/", views.toggle_menu_layout_view, name="toggle_menu_layout"),
    path("website-theme/", views.website_theme_action_view, name="website_theme_action"),
    path("export/", views.export_theme_json_view, name="export"),
    path("import/", views.import_theme_json_view, name="import"),
    path("presets/save/", views.save_custom_preset_view, name="preset_save"),
    path("presets/delete/", views.delete_custom_preset_view, name="preset_delete"),
    path("presets/export/", views.export_custom_preset_view, name="preset_export"),
    path("presets/import/", views.import_custom_preset_view, name="preset_import"),
    path("demo-switch/", views.demo_switch_preset_view, name="demo_switch"),
    path("dashboard-layout/", views.save_dashboard_layout_view, name="dashboard_layout"),
    path("preview-role/", views.set_preview_role_view, name="preview_role"),
    path("manifest.webmanifest", views.pwa_manifest_view, name="pwa_manifest"),
    path("pwa-icon.svg", views.pwa_icon_svg_view, name="pwa_icon_svg"),
    path("sw.js", views.pwa_sw_view, name="pwa_sw"),
    path("admin.css", views.admin_theme_css_view, name="admin_css"),
    path("genre-bg/upload/", views.upload_genre_bg_view, name="upload_genre_bg"),
    path("genre-bg/delete/", views.delete_genre_bg_view, name="delete_genre_bg"),
    path("genre-bg/<str:genre_key>/", views.serve_genre_bg_view, name="serve_genre_bg"),
    path("media/", views.media_library_view, name="media_library"),
    path("api/media/", views.media_api_list, name="media_api_list"),
    path("api/media/upload/", views.media_api_upload, name="media_api_upload"),
    path("api/media/preview/", views.media_api_preview, name="media_api_preview"),
    path("api/media/bulk-delete/", views.media_api_bulk_delete, name="media_api_bulk_delete"),
    path("api/media/<uuid:pk>/update/", views.media_api_update, name="media_api_update"),
    path("api/media/<uuid:pk>/delete/", views.media_api_delete, name="media_api_delete"),
]
