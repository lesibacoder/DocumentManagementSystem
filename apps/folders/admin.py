from django.contrib import admin

from .models import Folder


@admin.register(Folder)
class FolderAdmin(admin.ModelAdmin):
    """
    Admin configuration for Folder.
    """

    list_display = (
        "folder_path",
        "organisation",
        "code",
        "colour",
        "icon",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "organisation__name",
        "parent__name",
    )

    list_filter = (
        "organisation",
        "colour",
        "is_active",
        "created_at",
    )

    ordering = (
        "organisation",
        "id",
    )

    list_per_page = 25

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Folder Information",
            {
                "fields": (
                    "organisation",
                    "parent",
                    "name",
                    "code",
                    "description",
                )
            },
        ),
        (
            "Appearance",
            {
                "fields": (
                    "colour",
                    "icon",
                )
            },
        ),
        (
            "Status",
            {
                "fields": (
                    "is_active",
                )
            },
        ),
        (
            "Audit Information",
            {
                "fields": (
                    "created_at",
                    "updated_at",
                )
            },
        ),
    )

    @admin.display(description="Folder")
    def folder_path(self, obj):
        """
        Display the full folder path.
        """
        return str(obj)