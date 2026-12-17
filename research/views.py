from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import render
from .models import ResearchJob
from .serializers import ResearchJobSerializer
from agents.graph import run_pipeline
import time


@method_decorator(csrf_exempt, name='dispatch')
class SubmitResearchView(APIView):
    def post(self, request):
        question = request.data.get('question')
        if not question:
            return Response(
                {'error': 'question is required'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Create job
        job = ResearchJob.objects.create(
            question=question,
            status='running'
        )

        try:
            start = time.time()

            # Run the full LangGraph pipeline
            answer = run_pipeline(question)

            job.result     = answer
            job.status     = 'done'
            job.duration_s = round(time.time() - start, 2)
            job.save()

            return Response({
                'job_id':   str(job.id),
                'status':   job.status,
                'question': job.question,
                'answer':   job.result,
                'duration': job.duration_s,
            })

        except Exception as e:
            job.status        = 'failed'
            job.error_message = str(e)
            job.save()
            return Response(
                {'error': str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class GetResearchJobView(APIView):
    def get(self, request, job_id):
        try:
            job = ResearchJob.objects.get(id=job_id)
        except ResearchJob.DoesNotExist:
            return Response(
                {'error': 'job not found'},
                status=status.HTTP_404_NOT_FOUND
            )
        return Response(ResearchJobSerializer(job).data)


def index_view(request):
    return render(request, 'index.html')


def documents_view(request):
    return render(request, 'documents.html')