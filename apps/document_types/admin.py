from django.contrib import admin

from .models import DocumentType


@admin.register(DocumentType)
class DocumentTypeAdmin(admin.ModelAdmin):
    """
    Admin configuration for Document Types.
    """

    list_display = (
        "name",
        "organisation",
        "code",
        "retention_period",
        "requires_approval",
        "version_control",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "organisation__name",
    )

    list_filter = (
        "organisation",
        "requires_approval",
        "version_control",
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
            "Document Type Information",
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
            "Configuration",
            {
                "fields": (
                    "retention_period",
                    "requires_approval",
                    "version_control",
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