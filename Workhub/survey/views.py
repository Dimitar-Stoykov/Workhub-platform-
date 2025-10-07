from django.shortcuts import render
from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.generics import get_object_or_404
from rest_framework.response import Response

from Workhub.survey.models import Template, Submission
from Workhub.survey.serializers import TemplateWriteSerializer, TemplateReadSerializer, SubmissionReadSerializer, \
    SubmissionWriteSerializer


class TemplateViewSet(viewsets.ModelViewSet):
    queryset = Template.objects.prefetch_related("questions")

    def get_serializer_class(self):
        if self.action in ["create", "update", "partial_update"]:

            return TemplateWriteSerializer

        return TemplateReadSerializer

    @action(detail=True, methods=['get'])
    def submissions(self, request, pk=None):
        template = self.get_object()
        question = template.submissions.prefetch_related("answers__question")
        return Response(SubmissionReadSerializer(question, many=True).data)


class SubmissionViewSet(mixins.CreateModelMixin,
                        mixins.RetrieveModelMixin,
                        mixins.ListModelMixin,
                        viewsets.GenericViewSet):
    queryset = Submission.objects.select_related("template").prefetch_related("answers__question")

    def get_serializer_class(self):
        if self.action == "create":
            return SubmissionWriteSerializer

        return SubmissionReadSerializer

    def create(self, request, *args, **kwargs):
        template_id = request.data.get("template") or request.query_params.get("template")
        template = get_object_or_404(Template, pk=template_id)
        serializer = SubmissionWriteSerializer(data=request.data) | {"template": template.id}
        serializer.inital_data["template"] = template.id
        serializer.is_valid(raise_exception=True)
        serializer.validated_data["template"] = template
        sub = serializer.save()

        return Response(SubmissionReadSerializer(sub).data, status=201)

