from django.db import models

from apps.organisation.models import Organisation


# Category Colour Choices
CATEGORY_COLOUR_CHOICES = [
    ("primary", "Blue"),
    ("success", "Green"),
    ("danger", "Red"),
    ("warning", "Yellow"),
    ("info", "Light Blue"),
    ("secondary", "Grey"),
    ("dark", "Black"),
]


class Category(models.Model):
    """
    Represents a document category.

    Examples:
        Human Resources
        Finance
        ICT
        Legal
        Supply Chain
    """

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="categories",
    )

    name = models.CharField(
        max_length=100,
        help_text="Enter the category name.",
    )

    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate.",
    )

    description = models.TextField(
        blank=True,
    )

    colour = models.CharField(
        max_length=20,
        choices=CATEGORY_COLOUR_CHOICES,
        default="primary",
    )

    is_active = models.BooleanField(
        default=True,
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    updated_at = models.DateTimeField(
        auto_now=True,
    )

    class Meta:
        db_table = "categories"
        verbose_name = "Category"
        verbose_name_plural = "Categories"
        ordering = ["organisation", "name"]

    def save(self, *args, **kwargs):
        """
        Auto-generate the category code if left blank.
        """

        if not self.code:
            if self.pk:
                self.code = f"CAT{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"CAT{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)

    def __str__(self):
        return self.name