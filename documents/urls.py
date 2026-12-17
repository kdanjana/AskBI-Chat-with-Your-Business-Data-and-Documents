from django.urls import path
from .views import UploadDocumentView, ListDocumentsView, SearchDocumentsView

urlpatterns = [
    path('documents/upload/', UploadDocumentView.as_view(), name='upload-document'),
    path('documents/', ListDocumentsView.as_view(), name='list-documents'),
    path('documents/search/', SearchDocumentsView.as_view(), name='search-documents'),
]