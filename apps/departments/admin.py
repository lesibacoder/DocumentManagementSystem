from django.contrib import admin
from .models import Department


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Department.
    """

    # Columns displayed in the list view
    list_display = (
        "name",
        "organisation",
        "code",
        "email",
        "phone",
        "is_active",
    )

    # Search fields
    search_fields = (
        "name",
        "code",
        "organisation__name",
        "email",
    )

    # Filters
    list_filter = (
        "organisation",
        "is_active",
    )

    # Default ordering
    ordering = (
        "organisation",
        "name",
    )

    # Records per page
    list_per_page = 20

    # Read-only fields
    readonly_fields = (
        "created_at",
        "updated_at",
    )

    # Form layout
    fieldsets = (
        (
            "Department Information",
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
            "Contact Information",
            {
                "fields": (
                    "email",
                    "phone",
                    "location",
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