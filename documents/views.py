from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.parsers import MultiPartParser
from .models import Document
from .serializers import DocumentSerializer
from .extraction import extract_text
from .tasks import chunk_and_embed
from .search import search_documents


# from .tasks import chunk_and_embed

# class UploadDocumentView(APIView):
#     parser_classes = [MultiPartParser]

#     def post(self, request):
#         file = request.FILES.get('file')
#         if not file:
#             return Response({'error': 'file is required'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             raw_text = extract_text(file, file.name)
#         except ValueError as e:
#             return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

#         doc = Document.objects.create(name=file.name, file=file, raw_text=raw_text)
        
#         # Run synchronously — no Celery needed
#         chunk_and_embed(str(doc.id))

#         return Response(DocumentSerializer(doc).data, status=status.HTTP_201_CREATED)

@method_decorator(csrf_exempt, name='dispatch')
class UploadDocumentView(APIView):
    parser_classes = [MultiPartParser]

    def post(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'error': 'file is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            raw_text = extract_text(file, file.name)
        except ValueError as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

        doc = Document.objects.create(name=file.name, file=file, raw_text=raw_text)
        chunk_and_embed(str(doc.id))

        return Response(DocumentSerializer(doc).data, status=status.HTTP_201_CREATED)


@method_decorator(csrf_exempt, name='dispatch')
class ListDocumentsView(APIView):
    def get(self, request):
        docs = Document.objects.all().order_by('-created_at')
        return Response(DocumentSerializer(docs, many=True).data)


@method_decorator(csrf_exempt, name='dispatch')
class SearchDocumentsView(APIView):
    def post(self, request):
        query = request.data.get('query')
        if not query:
            return Response({'error': 'query is required'}, status=status.HTTP_400_BAD_REQUEST)

        results = search_documents(query)

        return Response({'query': query, 'results': results})