from rest_framework import generics, permissions, status
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Document, AuditLog, ExtractedField
from .serializers import (
    DocumentUploadSerializer,
    DocumentDetailSerializer
)

# ✅ Import SERVICE (not pipeline directly)
from .services import process_document


# =========================
# DOCUMENT UPLOAD + AI
# =========================

class DocumentUploadView(generics.CreateAPIView):
    """
    Upload document and run AI (CNN + OCR)
    """
    serializer_class = DocumentUploadSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    parser_classes = (MultiPartParser, FormParser)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        # ✅ Save document
        document = serializer.save(
            user=request.user,
            status="processing"
        )

        # ✅ Audit log
        AuditLog.objects.create(
            action="upload",
            entity="Document",
            entity_id=document.id,
            performed_by=request.user
        )

        try:
            # ✅ CALL SERVICE (not pipeline directly)
            ai_result = process_document(document)

            # Expected ai_result:
            # {
            #   "document_type": "pan",
            #   "text": "INCOME TAX DEPARTMENT ...",
            #   "confidence": 0.92
            # }

            # ✅ Save extracted text
            ExtractedField.objects.create(
                document=document,
                field_name="full_text",
                field_value=ai_result.get("text", ""),
                confidence=ai_result.get("confidence", 0.9),
                model_version="v1"
            )

            # ✅ Update document
            document.document_type = ai_result.get("document_type")
            document.status = "processed"
            document.save()

        except Exception as e:
            document.status = "failed"
            document.save()

            return Response(
                {"error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        return Response(
            {
                "id": document.id,
                "status": document.status,
                "ai_result": ai_result
            },
            status=status.HTTP_201_CREATED
        )


# =========================
# LIST USER DOCUMENTS
# =========================

class DocumentListView(generics.ListAPIView):
    serializer_class = DocumentDetailSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)


# =========================
# DOCUMENT DETAIL
# =========================

class DocumentDetailView(generics.RetrieveAPIView):
    serializer_class = DocumentDetailSerializer
    permission_classes = [permissions.IsAuthenticated]
    lookup_url_kwarg = 'document_id'

    def get_queryset(self):
        return Document.objects.filter(user=self.request.user)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()

        AuditLog.objects.create(
            action='view',
            entity='Document',
            entity_id=instance.id,
            performed_by=request.user
        )

        serializer = self.get_serializer(instance)
        return Response(serializer.data)


# =========================
# MANUAL STATUS UPDATE
# =========================

class DocumentStatusUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, document_id):
        try:
            document = Document.objects.get(id=document_id)
        except Document.DoesNotExist:
            return Response(
                {"error": "Document not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        new_status = request.data.get("status")

        if not new_status:
            return Response(
                {"error": "Status is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        document.status = new_status
        document.save()

        AuditLog.objects.create(
            action='status_update',
            entity='Document',
            entity_id=document.id,
            performed_by=request.user
        )

        return Response(
            {
                "message": "Status updated successfully",
                "status": document.status
            }
        )
