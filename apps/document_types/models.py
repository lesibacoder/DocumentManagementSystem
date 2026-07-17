from django.db import models

from apps.organisation.models import Organisation


class DocumentType(models.Model):
    """
    Represents a business document type.

    Examples:
        Policy
        Contract
        Invoice
        Report
        Minutes
    """

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="document_types"
    )

    name = models.CharField(
        max_length=100,
        help_text="Enter the document type name."
    )

    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate."
    )

    description = models.TextField(
        blank=True
    )

    retention_period = models.PositiveIntegerField(
        default=0,
        help_text="Retention period in years. 0 = Permanent."
    )

    requires_approval = models.BooleanField(
        default=False
    )

    version_control = models.BooleanField(
        default=True
    )

    is_active = models.BooleanField(
        default=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        db_table = "document_types"
        verbose_name = "Document Type"
        verbose_name_plural = "Document Types"
        ordering = ["organisation", "name"]

    def save(self, *args, **kwargs):
        """
        Auto-generate the document type code if left blank.
        """

        if not self.code:
            if self.pk:
                self.code = f"DTP{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"DTP{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name