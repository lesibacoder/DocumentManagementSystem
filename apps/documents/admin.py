from django.contrib import admin

from .models import (
    Document,
    DocumentVersion,
    DocumentWorkflow,
    DocumentApproval,
)

class DocumentVersionInline(admin.TabularInline):
    """
    Display document versions inside the Document page.
    """

    model = DocumentVersion

    extra = 0

    fields = (
        "version_display",
        "approval_status",
        "uploaded_by",
        "uploaded_at",
        "file",
    )

    readonly_fields = (
        "version_display",
        "uploaded_by",
        "uploaded_at",
    )

    show_change_link = True

    @admin.display(description="Version")
    def version_display(self, obj):
        if obj.pk:
            return obj.version
        return "-"

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """
    Admin configuration for Documents.
    """
    inlines = [
        DocumentVersionInline,
       
    ]

    list_display = (
        "document_number",
        "title",
        "organisation",
        "department",
        "folder",
        "category",
        "document_type",
        "status",
        "is_active",
    )

    search_fields = (
        "document_number",
        "title",
        "description",
        "organisation__name",
        "department__name",
        "folder__name",
        "category__name",
        "document_type__name",
    )

    list_filter = (
        "organisation",
        "department",
        "category",
        "document_type",
        "status",
        "is_active",
        "created_at",
    )

    ordering = (
        "document_number",
    )

    filter_horizontal = (
        "tags",
    )

    list_per_page = 25

    readonly_fields = (
        "document_number",
        "created_at",
        "updated_at",
    )

    fieldsets = (
        (
            "Document Information",
            {
                "fields": (
                    "organisation",
                    "department",
                    "folder",
                    "category",
                    "document_type",
                    "tags",
                )
            },
        ),
        (
            "Document Details",
            {
                "fields": (
                    "document_number",
                    "title",
                    "description",
                    "status",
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

@admin.register(DocumentVersion)
class DocumentVersionAdmin(admin.ModelAdmin):
    """
    Admin configuration for Document Versions.
    """

    list_display = (
        "document",
        "version",
        "uploaded_by",
        "approval_status",
        "file_name",
        "file_extension",
        "file_size",
        "uploaded_at",
    )

    search_fields = (
        "document__document_number",
        "document__title",
        "file_name",
    )

    list_filter = (
        "approval_status",
        "uploaded_at",
    )

    ordering = (
        "-uploaded_at",
    )

    list_per_page = 25

    readonly_fields = (
        "major_version",
        "minor_version",
        "file_name",
        "file_extension",
        "file_size",
        "uploaded_by",
        "uploaded_at",
    )

    fieldsets = (
        (
            "Document Version",
            {
                "fields": (
                    "document",
                    "file",
                    "comments",
                )
            },
        ),
        (
            "Approval",
            {
                "fields": (
                    "approval_status",
                )
            },
        ),
        (
            "System Information",
            {
                "fields": (
                    "major_version",
                    "minor_version",
                    "file_name",
                    "file_extension",
                    "file_size",
                    "uploaded_by",
                    "uploaded_at",
                )
            },
        ),
    )

    def save_model(self, request, obj, form, change):
        """
        Automatically save the logged-in user
        as the uploader.
        """

        if obj.uploaded_by is None:
            obj.uploaded_by = request.user

        super().save_model(request, obj, form, change)

@admin.register(DocumentWorkflow)
class DocumentWorkflowAdmin(admin.ModelAdmin):
    """
    Admin configuration for Document Workflows.
    """

    list_display = (
        "document",
        "action",
        "performed_by",
        "performed_at",
    )

    search_fields = (
        "document__document_number",
        "document__title",
        "performed_by__username",
    )

    list_filter = (
        "action",
        "performed_at",
    )

    ordering = (
        "-performed_at",
    )

    readonly_fields = (
        "performed_at",
    )

    fieldsets = (
        (
            "Workflow Information",
            {
                "fields": (
                    "document",
                    "document_version",
                    "action",
                    "performed_by",
                    "comments",
                    "performed_at",
                )
            },
        ),
    )

class DocumentWorkflowInline(admin.TabularInline):
    """
    Display the workflow history for a document.
    """

    model = DocumentWorkflow

    extra = 0

    can_delete = False

    fields = (
        "action",
        "performed_by",
        "performed_at",
        "comments",
    )

    readonly_fields = (
        "action",
        "performed_by",
        "performed_at",
        "comments",
    )

    ordering = (
        "-performed_at",
    )

    show_change_link = True

@admin.register(DocumentApproval)
class DocumentApprovalAdmin(admin.ModelAdmin):
    """
    Admin configuration for Document Approvals.
    """

    list_display = (
        "document",
        "document_version",
        "approver",
        "decision",
        "decided_at",
    )

    search_fields = (
        "document__document_number",
        "document__title",
        "approver__username",
    )

    list_filter = (
        "decision",
        "decided_at",
    )

    ordering = (
        "-id",
    )

    list_per_page = 25

    actions = [
        "submit_documents",
        "approve_documents",
        "reject_documents",
    ]

    readonly_fields = (
        "decided_at",
    )

    fieldsets = (
        (
            "Approval Information",
            {
                "fields": (
                    "document",
                    "document_version",
                    "approver",
                    "decision",
                    "comments",
                    "decided_at",
                )
            },
        ),
    )

    @admin.action(description="Submit selected documents for approval")
    def submit_documents(self, request, queryset):
        """
        Submit selected documents for approval.
        """
        for approval in queryset:
            approval.submit()

        self.message_user(
            request,
            f"{queryset.count()} document(s) submitted successfully."
        )


    @admin.action(description="Approve selected documents")
    def approve_documents(self, request, queryset):
        """
        Approve selected documents.
        """
        for approval in queryset:
            approval.approve()

        self.message_user(
            request,
            f"{queryset.count()} document(s) approved successfully."
        )


    @admin.action(description="Reject selected documents")
    def reject_documents(self, request, queryset):
        """
        Reject selected documents.
        """
        for approval in queryset:
            approval.reject()

        self.message_user(
            request,
            f"{queryset.count()} document(s) rejected successfully."
        )