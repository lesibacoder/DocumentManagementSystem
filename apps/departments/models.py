from django.db import models
from apps.organisation.models import Organisation


class Department(models.Model):
    """
    Represents a department within an organisation.
    """

    # Organisation that owns this department
    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="departments"
    )

    # Department name
    name = models.CharField(
        max_length=150
    )

    # # Department code
    # code = models.CharField(
    #     max_length=20
    # )

    # code = models.CharField(
    #     max_length=20,
    #     unique=False,
    #     editable=True
    # )

    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate. You may edit it if required."
    )

    # Description
    description = models.TextField(
        blank=True
    )

    # Contact details
    email = models.EmailField(
        blank=True
    )

    phone = models.CharField(
        max_length=30,
        blank=True
    )

    # Office location
    location = models.CharField(
        max_length=255,
        blank=True
    )

    # Status
    is_active = models.BooleanField(
        default=True
    )

    # Audit fields
    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "departments"
        ordering = ["organisation", "name"]
        verbose_name = "Department"
        verbose_name_plural = "Departments"

        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "name"],
                name="unique_department_name_per_organisation",
            ),
            models.UniqueConstraint(
                fields=["organisation", "code"],
                name="unique_department_code_per_organisation",
            ),
        ]

    def __str__(self):
        return f"{self.organisation.name} - {self.name}"
    
    def save(self, *args, **kwargs):
        """
        Automatically generate the department code if one
        has not been provided.
        """

        if not self.code:
            if self.pk:
                self.code = f"DEP{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"DEP{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)

        