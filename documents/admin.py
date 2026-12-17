from django.contrib import admin
from .models import Document

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'created_at']
    list_filter = ['status']
    search_fields = ['name']
    readonly_fields = ['id', 'created_at']

# @admin.register(DocumentChunk)
# class DocumentChunkAdmin(admin.ModelAdmin):
#     list_display = ['document', 'chunk_index', 'created_at']
#     list_filter = ['document']
#     search_fields = ['text']
#     readonly_fields = ['id', 'embedding', 'created_at']