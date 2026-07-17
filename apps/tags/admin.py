from django.contrib import admin

from .models import Tag


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "organisation",
        "code",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "organisation__name",
    )

    list_filter = (
        "organisation",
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
            "Tag Information",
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