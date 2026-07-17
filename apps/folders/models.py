from django.db import models

from apps.organisation.models import Organisation


# Folder Colour Choices
FOLDER_COLOUR_CHOICES = [
    ("blue", "Blue"),
    ("green", "Green"),
    ("red", "Red"),
    ("yellow", "Yellow"),
    ("purple", "Purple"),
    ("orange", "Orange"),
    ("grey", "Grey"),
]


# Folder Icon Choices
FOLDER_ICON_CHOICES = [
    ("folder", "Folder"),
    ("folder-open", "Open Folder"),
    ("archive", "Archive"),
    ("briefcase", "Briefcase"),
    ("building", "Building"),
    ("file", "File"),
]


class Folder(models.Model):
    """
    Represents a document folder.

    A folder belongs to one organisation and
    may contain child folders.
    """

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="folders"
    )

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        blank=True,
        null=True,
        related_name="children",
        help_text="Leave blank to create a root folder."
    )

    name = models.CharField(
        max_length=150
    )

    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate."
    )

    description = models.TextField(
        blank=True
    )

    colour = models.CharField(
        max_length=20,
        choices=FOLDER_COLOUR_CHOICES,
        default="blue"
    )

    icon = models.CharField(
        max_length=30,
        choices=FOLDER_ICON_CHOICES,
        default="folder"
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
        db_table = "folders"
        verbose_name = "Folder"
        verbose_name_plural = "Folders"
        ordering = ["organisation", "name"]

        constraints = [
            models.UniqueConstraint(
                fields=["organisation", "parent", "name"],
                name="unique_folder_name_per_parent",
            )
        ]

    def save(self, *args, **kwargs):
        """
        Auto-generate the folder code if none is supplied.
        """

        if not self.code:
            if self.pk:
                self.code = f"FLD{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"FLD{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)

    def __str__(self):
        """
        Display the full folder path.

        Example:
            Policies
            Policies / HR
            Policies / HR / Leave Policies
        """

        folders = [self.name]

        parent = self.parent

        while parent:
            folders.append(parent.name)
            parent = parent.parent

        return " / ".join(reversed(folders))