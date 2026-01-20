from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# =========================
# CHOICES
# =========================

DOCUMENT_TYPE_CHOICES = (
    ('aadhaar', 'Aadhaar'),
    ('pan', 'PAN'),
    ('passport', 'Passport'),
    ('invoice', 'Invoice'),
    ('unknown', 'Unknown'),
)

DOCUMENT_STATUS_CHOICES = (
    ('uploaded', 'Uploaded'),
    ('processing', 'Processing'),
    ('processed', 'Processed'),
    ('failed', 'Failed'),
)

DECISION_STATUS_CHOICES = (
    ('approved', 'Approved'),
    ('rejected', 'Rejected'),
    ('manual_review', 'Manual Review'),
)

AUDIT_ACTION_CHOICES = (
    ('upload', 'Upload'),
    ('view', 'View'),
    ('status_update', 'Status Update'),
    ('processed', 'Processed'),
)

# =========================
# DOCUMENT MODEL
# =========================

class Document(models.Model):
    """
    Stores uploaded document metadata.
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    # ✅ AI will predict this later
    document_type = models.CharField(
        max_length=50,
        choices=DOCUMENT_TYPE_CHOICES,
        null=True,
        blank=True
    )

    file = models.FileField(
        upload_to='documents/'
    )

    status = models.CharField(
        max_length=20,
        choices=DOCUMENT_STATUS_CHOICES,
        default='uploaded'
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    # ✅ Set after AI processing
    processed_at = models.DateTimeField(
        null=True,
        blank=True
    )

    def mark_processed(self):
        self.status = "processed"
        self.processed_at = timezone.now()
        self.save()

    def __str__(self):
        return f"Document {self.id} ({self.status})"


# =========================
# AI EXTRACTED FIELD
# =========================

class ExtractedField(models.Model):
    """
    Stores OCR / NLP extracted fields
    """
    document = models.ForeignKey(
        Document,
        related_name='extracted_fields',
        on_delete=models.CASCADE
    )

    field_name = models.CharField(
        max_length=100
    )

    field_value = models.TextField()

    confidence = models.FloatField(
        default=0.0
    )

    model_version = models.CharField(
        max_length=50,
        default="v1"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.field_name} ({self.confidence})"


# =========================
# FRAUD RESULT
# =========================

class FraudResult(models.Model):
    """
    Stores fraud detection output
    """
    document = models.OneToOneField(
        Document,
        related_name="fraud_result",
        on_delete=models.CASCADE
    )

    fraud_score = models.FloatField()

    fraud_flags = models.JSONField(
        default=dict
    )

    is_suspected = models.BooleanField(
        default=False
    )

    model_version = models.CharField(
        max_length=50,
        default="v1"
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"Fraud Score {self.fraud_score}"


# =========================
# FINAL DECISION
# =========================

class Decision(models.Model):
    """
    Final business decision after AI + manual review
    """
    document = models.OneToOneField(
        Document,
        related_name="decision",
        on_delete=models.CASCADE
    )

    final_status = models.CharField(
        max_length=20,
        choices=DECISION_STATUS_CHOICES
    )

    remarks = models.TextField(
        null=True,
        blank=True
    )

    decided_by = models.CharField(
        max_length=50,
        null=True,
        blank=True
    )

    decided_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.document.id} - {self.final_status}"


# =========================
# AUDIT LOG
# =========================

class AuditLog(models.Model):
    """
    Tracks every action for compliance
    """
    action = models.CharField(
        max_length=50,
        choices=AUDIT_ACTION_CHOICES
    )

    entity = models.CharField(
        max_length=100
    )

    entity_id = models.IntegerField()

    performed_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    metadata = models.JSONField(
        null=True,
        blank=True
    )

    timestamp = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return f"{self.action} - {self.entity} ({self.entity_id})"
