from django.contrib import admin
from .models import Organisation


@admin.register(Organisation)
class OrganisationAdmin(admin.ModelAdmin):
    """
    Admin configuration for Organisation.
    """

    list_display = (
        "name",
        "code",
        "email",
        "phone",
        "country",
        "is_active",
    )

    search_fields = (
        "name",
        "code",
        "registration_number",
        "email",
    )

    list_filter = (
        "country",
        "province",
        "is_active",
    )

    ordering = (
        "name",
    )

    list_per_page = 20

    readonly_fields = (
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Organisation Information",
            {
                "fields": (
                    "name",
                    "code",
                    "registration_number",
                    "tax_number",
                    "logo",
                )
            },
        ),
        (
            "Contact Information",
            {
                "fields": (
                    "email",
                    "phone",
                    "website",
                )
            },
        ),
        (
            "Address",
            {
                "fields": (
                    "address",
                    "city",
                    "province",
                    "country",
                    "postal_code",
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