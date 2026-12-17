from django.contrib import admin
from .models import ResearchJob

@admin.register(ResearchJob)
class ResearchJobAdmin(admin.ModelAdmin):
    list_display = ['id', 'question', 'status', 'cost_usd', 'duration_s', 'created_at']
    list_filter = ['status']
    readonly_fields = ['id', 'created_at', 'updated_at']