from rest_framework import serializers
from .models import (
    Document,
    ExtractedField,
    FraudResult,
    Decision,
    AuditLog
)

# =========================
# DOCUMENT UPLOAD SERIALIZER
# =========================

class DocumentUploadSerializer(serializers.ModelSerializer):
    """
    Used only for uploading documents.
    """
    class Meta:
        model = Document
        fields = [
            'id',
            'document_type',   # optional (AI can override)
            'file'
        ]
        read_only_fields = ['id']


# =========================
# EXTRACTED FIELD SERIALIZER
# =========================

class ExtractedFieldSerializer(serializers.ModelSerializer):
    """
    Serializer for AI extracted fields.
    """
    class Meta:
        model = ExtractedField
        fields = [
            'field_name',
            'field_value',
            'confidence',
            'model_version',
            'created_at'
        ]


# =========================
# FRAUD RESULT SERIALIZER
# =========================

class FraudResultSerializer(serializers.ModelSerializer):
    """
    Serializer for fraud detection output.
    """
    class Meta:
        model = FraudResult
        fields = [
            'fraud_score',
            'fraud_flags',
            'is_suspected',
            'model_version',
            'created_at'
        ]


# =========================
# FINAL DECISION SERIALIZER
# =========================

class DecisionSerializer(serializers.ModelSerializer):
    """
    Serializer for final approval/rejection.
    """
    class Meta:
        model = Decision
        fields = [
            'final_status',
            'remarks',
            'decided_by',
            'decided_at'
        ]


# =========================
# DOCUMENT DETAIL SERIALIZER
# =========================

class DocumentDetailSerializer(serializers.ModelSerializer):
    """
    Full document view with AI results.
    """
    extracted_fields = ExtractedFieldSerializer(many=True, read_only=True)
    fraud_result = FraudResultSerializer(read_only=True)
    decision = DecisionSerializer(read_only=True)

    class Meta:
        model = Document
        fields = [
            'id',
            'document_type',
            'status',
            'uploaded_at',
            'processed_at',
            'extracted_fields',
            'fraud_result',
            'decision'
        ]


# =========================
# AUDIT LOG SERIALIZER
# =========================

class AuditLogSerializer(serializers.ModelSerializer):
    """
    Serializer for audit trail.
    """
    performed_by = serializers.StringRelatedField()

    class Meta:
        model = AuditLog
        fields = [
            'action',
            'entity',
            'entity_id',
            'performed_by',
            'metadata',
            'timestamp'
        ]
