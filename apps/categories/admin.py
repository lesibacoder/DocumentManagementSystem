from django.contrib import admin

from .models import Category


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """
    Admin configuration for Categories.
    """

    list_display = (
        "name",
        "organisation",
        "code",
        "colour",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "organisation__name",
    )

    list_filter = (
        "organisation",
        "colour",
        "is_active",
    )

    ordering = (
        "organisation",
        "name",
    )

    list_per_page = 20

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Category Information",
            {
                "fields": (
                    "organisation",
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