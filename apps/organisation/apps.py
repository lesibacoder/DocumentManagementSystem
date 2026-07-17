from django.apps import AppConfig


class OrganisationsConfig(AppConfig):
    """
    Configuration for the Organisations application.
    """

    default_auto_field = "django.db.models.BigAutoField"

    # This tells Django where the app is located
    name = "apps.organisation"

    # Friendly name shown in Django Admin
    verbose_name = "Organisation"