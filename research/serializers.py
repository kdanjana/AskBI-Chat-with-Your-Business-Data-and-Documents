from rest_framework import serializers
from .models import ResearchJob

class ResearchJobSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResearchJob
        fields = ['id', 'question', 'status', 'result', 'error_message',
                  'cost_usd', 'duration_s', 'created_at', 'updated_at']
        read_only_fields = ['id', 'status', 'result', 'error_message',
                             'cost_usd', 'duration_s', 'created_at', 'updated_at']