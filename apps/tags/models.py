from django.db import models

from apps.organisation.models import Organisation


class Tag(models.Model):
    """
    Represents a searchable document tag.

    Examples:
        HR
        Finance
        Confidential
        Procurement
        Internal
    """

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="tags",
    )

    name = models.CharField(
        max_length=100,
        help_text="Enter the tag name."
    )

    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate."
    )

    description = models.TextField(
        blank=True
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
        db_table = "tags"
        verbose_name = "Tag"
        verbose_name_plural = "Tags"
        ordering = ["organisation", "name"]

        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "name"],
                name="unique_tag_per_organisation",
            )
        ]

    def save(self, *args, **kwargs):
        """
        Auto-generate the tag code if left blank.
        """

        if not self.code:
            if self.pk:
                self.code = f"TAG{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"TAG{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name