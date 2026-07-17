from django.db import models
from django.utils import timezone

from apps.organisation.models import Organisation
from apps.departments.models import Department
from apps.folders.models import Folder
from apps.categories.models import Category
from apps.document_types.models import DocumentType
from apps.tags.models import Tag

import hashlib

from django.core.exceptions import ValidationError

import os

from django.contrib.auth import get_user_model

User = get_user_model()


DOCUMENT_STATUS_CHOICES = [
    ("draft", "Draft"),
    ("pending", "Pending Approval"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
    ("archived", "Archived"),
]

APPROVAL_STATUS_CHOICES = [
    ("draft", "Draft"),
    ("pending", "Pending Approval"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
] 

WORKFLOW_ACTION_CHOICES = [
    ("created", "Created"),
    ("submitted", "Submitted for Approval"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
    ("published", "Published"),
    ("archived", "Archived"),
]

APPROVAL_DECISION_CHOICES = [
    ("pending", "Pending"),
    ("approved", "Approved"),
    ("rejected", "Rejected"),
]

class Document(models.Model):
    """
    Represents a business document.

    The uploaded files are stored separately in the
    DocumentVersion model.
    """

    organisation = models.ForeignKey(
        Organisation,
        on_delete=models.CASCADE,
        related_name="documents",
    )

    department = models.ForeignKey(
        Department,
        on_delete=models.PROTECT,
        related_name="documents",
    )

    folder = models.ForeignKey(
        Folder,
        on_delete=models.PROTECT,
        related_name="documents",
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.PROTECT,
        related_name="documents",
    )

    document_type = models.ForeignKey(
        DocumentType,
        on_delete=models.PROTECT,
        related_name="documents",
    )

    tags = models.ManyToManyField(
        Tag,
        blank=True,
        related_name="documents",
    )

    document_number = models.CharField(
        max_length=20,
        blank=True,
        help_text="Automatically generated.",
    )

    title = models.CharField(
        max_length=255,
    )

    description = models.TextField(
        blank=True,
    )

    status = models.CharField(
        max_length=20,
        choices=DOCUMENT_STATUS_CHOICES,
        default="draft",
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
        db_table = "documents"
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ["document_number"]

    def save(self, *args, **kwargs):
        """
        Automatically generate the document number
        if it has not been provided.
        """

        if not self.document_number:
            if self.pk:
                self.document_number = f"DOC{self.pk:08d}"
            else:
                super().save(*args, **kwargs)
                self.document_number = f"DOC{self.pk:08d}"
                return super().save(update_fields=["document_number"])

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.document_number} - {self.title}"

# Generate the upload path for document versions.
def document_upload_path(instance, filename):
    """
    Generate the upload path for document versions.

    Example:

    media/
        documents/
            DOC00000001/
                v1.0/
                    Leave Policy.pdf
    """

    # Get file extension
    extension = os.path.splitext(filename)[1]

    # Clean the document title for use in a filename
    safe_title = instance.document.title.replace("/", "-").strip()

    # Build a friendly filename
    new_filename = f"{safe_title}{extension}"

    # Build the folder structure
    return (
        f"documents/"
        f"{instance.document.document_number}/"
        f"v{instance.major_version}.{instance.minor_version}/"
        f"{new_filename}"
    )


class DocumentVersion(models.Model):
    """
    Stores every uploaded version of a document.
    """

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="versions",
    )

    major_version = models.PositiveIntegerField(
        default=1,
        help_text="Major version number."
    )

    minor_version = models.PositiveIntegerField(
        default=0,
        help_text="Minor version number."
    )

    file = models.FileField(
        upload_to=document_upload_path,
    )

    file_name = models.CharField(
        max_length=255,
        editable=False,
    )

    file_extension = models.CharField(
        max_length=20,
        editable=False,
    )

    file_size = models.BigIntegerField(
        default=0,
        editable=False,
        help_text="File size in bytes."
    )

    checksum = models.CharField(
        max_length=64,
        blank=True,
        editable=False,
    )

    comments = models.TextField(
        blank=True,
    )

    uploaded_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="uploaded_document_versions",
        null=True,
        blank=True,
    )

    approval_status = models.CharField(
        max_length=20,
        choices=APPROVAL_STATUS_CHOICES,
        default="draft",
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        db_table = "document_versions"
        verbose_name = "Document Version"
        verbose_name_plural = "Document Versions"

        ordering = [
            "-major_version",
            "-minor_version",
        ]

        constraints = [
            models.UniqueConstraint(
                fields=[
                    "document",
                    "major_version",
                    "minor_version",
                ],
                name="unique_document_version",
            )
        ]

    @property
    def version(self):
        """
        Returns the version number in display format.
        Example:
            1.0
            1.1
            2.0
        """
        return f"{self.major_version}.{self.minor_version}"

    def save(self, *args, **kwargs):
        """
        Automatically populate file information.
        """

        if self.file:
            self.file_name = self.file.name.split("/")[-1]

            if "." in self.file_name:
                self.file_extension = (
                    self.file_name.split(".")[-1].upper()
                )

            self.file_size = self.file.size

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.document.document_number} - v{self.version}"
    
    def calculate_checksum(self):
        """
        Calculate the SHA-256 checksum of the uploaded file.
        """

        sha256 = hashlib.sha256()

        for chunk in self.file.chunks():
            sha256.update(chunk)

        return sha256.hexdigest()
    

    def save(self, *args, **kwargs):
        """
        Automatically:
        - Generate the next version number.
        - Populate file information.
        - Calculate the file checksum.
        """

        # Generate version number for new records
        if self._state.adding:

            latest = (
                DocumentVersion.objects
                .filter(document=self.document)
                .order_by("-major_version", "-minor_version")
                .first()
            )

            if latest:
                self.major_version = latest.major_version
                self.minor_version = latest.minor_version + 1
            else:
                self.major_version = 1
                self.minor_version = 0

        # Populate file information
        if self.file:

            # Original filename
            self.file_name = self.file.name.split("/")[-1]

            # File extension
            if "." in self.file_name:
                self.file_extension = self.file_name.split(".")[-1].upper()
            else:
                self.file_extension = ""

            # File size (bytes)
            self.file_size = self.file.size

            # SHA-256 checksum
            self.checksum = self.calculate_checksum()

        # Save the record
        super().save(*args, **kwargs)


class DocumentWorkflow(models.Model):
    """
    Stores the workflow history of a document.
    """

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="workflow_history",
    )

    document_version = models.ForeignKey(
        DocumentVersion,
        on_delete=models.CASCADE,
        related_name="workflow_history",
        null=True,
        blank=True,
    )

    action = models.CharField(
        max_length=20,
        choices=WORKFLOW_ACTION_CHOICES,
    )

    performed_by = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
    )

    comments = models.TextField(
        blank=True,
    )

    performed_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        db_table = "document_workflows"
        verbose_name = "Document Workflow"
        verbose_name_plural = "Document Workflows"
        ordering = ["-performed_at"]

    def __str__(self):
        return (
            f"{self.document.document_number} - "
            f"{self.get_action_display()}"
        )
    
class DocumentApproval(models.Model):
    """
    Stores document approval decisions.
    """

    document = models.ForeignKey(
        Document,
        on_delete=models.CASCADE,
        related_name="approvals",
    )

    document_version = models.ForeignKey(
        DocumentVersion,
        on_delete=models.CASCADE,
        related_name="approvals",
    )

    approver = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name="document_approvals",
    )

    decision = models.CharField(
        max_length=20,
        choices=APPROVAL_DECISION_CHOICES,
        default="pending",
    )

    comments = models.TextField(
        blank=True,
    )

    decided_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "document_approvals"
        verbose_name = "Document Approval"
        verbose_name_plural = "Document Approvals"
        ordering = ["-id"]

    def __str__(self):
        return (
            f"{self.document.document_number} - "
            f"{self.get_decision_display()}"
        )
    
  

    def approve(self):
        """
        Approve the document.
        """

        self.decision = "approved"
        self.decided_at = timezone.now()

        # Update the related document version
        self.document_version.approval_status = "approved"
        self.document_version.save()

        self.save()


    def reject(self):
        """
        Reject the document.
        """

        self.decision = "rejected"
        self.decided_at = timezone.now()

        # Update the related document version
        self.document_version.approval_status = "rejected"
        self.document_version.save()

        self.save()


    def submit(self):
        """
        Submit the document for approval.
        """

        self.decision = "pending"

        # Update the related document version
        self.document_version.approval_status = "pending"
        self.document_version.save()

        self.save()