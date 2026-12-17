from django.urls import path
from .views import SubmitResearchView, GetResearchJobView

urlpatterns = [
    path('research/', SubmitResearchView.as_view(), name='submit-research'),
    path('research/<uuid:job_id>/', GetResearchJobView.as_view(), name='get-research-job'),
]