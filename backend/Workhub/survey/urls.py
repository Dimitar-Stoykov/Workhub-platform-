from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TemplateViewSet, SubmissionViewSet

router = DefaultRouter()
router.register(r"templates", TemplateViewSet, basename="templates")
router.register(r"submissions", SubmissionViewSet, basename="submissions")

urlpatterns = (
    path("", include(router.urls)),

)
