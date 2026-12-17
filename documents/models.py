import uuid
from django.db import models
from pgvector.django import VectorField

class Document(models.Model):
    STATUS_CHOICES = [
        ('processing', 'Processing'),
        ('ready', 'Ready'),
        ('failed', 'Failed'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='documents/')
    raw_text = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='processing')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


# class DocumentChunk(models.Model):
#     id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
#     document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
#     text = models.TextField()
#     embedding = VectorField(dimensions=1536)
#     chunk_index = models.IntegerField()
#     created_at = models.DateTimeField(auto_now_add=True)

#     class Meta:
#         ordering = ['chunk_index']

#     def __str__(self):
#         return f"{self.document.name} — chunk {self.chunk_index}"