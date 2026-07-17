from django.db import models

# South African Provinces
PROVINCE_CHOICES = [
    ("Eastern Cape", "Eastern Cape"),
    ("Free State", "Free State"),
    ("Gauteng", "Gauteng"),
    ("KwaZulu-Natal", "KwaZulu-Natal"),
    ("Limpopo", "Limpopo"),
    ("Mpumalanga", "Mpumalanga"),
    ("Northern Cape", "Northern Cape"),
    ("North West", "North West"),
    ("Western Cape", "Western Cape"),
]

class Organisation(models.Model):
    """
    Represents an organisation (company) within the
    Document Management System.
    """

    # Organisation name
    name = models.CharField(
        max_length=200,
        unique=True,
        help_text="Enter the organisation name."
    )

    # Short organisation code
    code = models.CharField(
        max_length=20,
        blank=True,
        help_text="Leave blank to auto-generate. You may edit it if required."
    )

    # Company registration number
    registration_number = models.CharField(
        max_length=100,
        blank=True
    )

    # Tax / VAT number
    tax_number = models.CharField(
        max_length=100,
        blank=True
    )

    # Contact details
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=30, blank=True)
    website = models.URLField(blank=True)

    # Organisation logo
    logo = models.ImageField(
        upload_to="organisation_logos/",
        blank=True,
        null=True
    )

    # Physical address
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    
    province = models.CharField(
        max_length=50,
        choices=PROVINCE_CHOICES,
        blank=True,
        help_text="Select the province."
    )

    country = models.CharField(
        max_length=100,
        default="South Africa"
    )
    postal_code = models.CharField(
        max_length=20,
        blank=True
    )

    # Status
    is_active = models.BooleanField(default=True)

    # Audit fields
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "organisations"
        ordering = ["name"]
        verbose_name = "Organisation"
        verbose_name_plural = "Organisations"

    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """
        Automatically generate the organisation code if one
        has not been provided.
        """

        if not self.code:
            if self.pk:
                self.code = f"ORG{self.pk:06d}"
            else:
                super().save(*args, **kwargs)
                self.code = f"ORG{self.pk:06d}"
                return super().save(update_fields=["code"])

        super().save(*args, **kwargs)