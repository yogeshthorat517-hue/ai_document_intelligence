from django.urls import path
from .views import (
    DocumentUploadView,
    DocumentListView,
    DocumentDetailView,
    DocumentStatusUpdateView
)

urlpatterns = [
    path(
        'documents/upload/',
        DocumentUploadView.as_view(),
        name='document-upload'
    ),
    path(
        'documents/',
        DocumentListView.as_view(),
        name='document-list'
    ),
    path(
        'documents/<int:document_id>/',
        DocumentDetailView.as_view(),
        name='document-detail'
    ),
    path(
        'documents/<int:document_id>/status/',
        DocumentStatusUpdateView.as_view(),
        name='document-status-update'
    ),
]
