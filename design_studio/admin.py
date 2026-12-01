from django.contrib import admin

from .models import BrandingProfile, MediaAsset, UserThemePreference


@admin.register(UserThemePreference)
class UserThemePreferenceAdmin(admin.ModelAdmin):
    list_display = ("user", "updated_at")
    search_fields = ("user__username", "user__email")


@admin.register(BrandingProfile)
class BrandingProfileAdmin(admin.ModelAdmin):
    list_display = ("org_name", "email", "updated_at")


@admin.register(MediaAsset)
class MediaAssetAdmin(admin.ModelAdmin):
    list_display = ("title", "category", "orientation", "width", "height", "file_size_display", "created_at")
    list_filter = ("category", "orientation")
    search_fields = ("title", "alt_text", "tags", "original_filename")
    readonly_fields = ("id", "width", "height", "file_size", "mime_type", "variants_json", "created_at", "updated_at")
