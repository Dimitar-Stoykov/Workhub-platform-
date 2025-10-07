from rest_framework import serializers
from .models import Template, Questions, Submission, Answer
from django.db import transaction


class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Questions
        fields = ["id", "order", "text", "required"]


class TemplateWriteSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True)

    class Meta:
        model = Template
        fields = ["id", "name", "published", "questions"]

    def validate_questions(self, value):
        # value will be [] (or not present) if omitted
        if value is None:
            return []
        orders = [q.get("order") for q in value if "order" in q]
        if len(orders) != len(set(orders)):
            raise serializers.ValidationError("Question 'order' values must be unique per template.")
        return value

    @transaction.atomic
    def create(self, validated_data):
        question_data = validated_data.pop("questions", [])
        template = Template.objects.create(**validated_data)

        Questions.objects.bulk_create([
            Questions(template=template, **q) for q in question_data
        ])

        return template

    @transaction.atomic
    def update(self, instance, validated_data):
        question_data = validated_data.pop("questions", None)
        instance.name = validated_data.get("name", instance.name)
        instance.published = validated_data.get("published", instance.published)
        instance.save()

        if question_data is not None:
            instance.questions.all().delete()
            Questions.objects.bulk_create([Questions(template=instance, **q) for q in question_data])

        return instance


class TemplateReadSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    x=1
    class Meta:
        model = Template
        fields = ["id", "name", "published", "created_at", "questions"]


class AnswerWriteItem(serializers.ModelSerializer):
    question_id = serializers.IntegerField()
    text = serializers.CharField(allow_blank=True)

    class Meta:
        model = Answer
        fields = "__all__"

class AnswerReadSerializer(serializers.ModelSerializer):
    question_id = serializers.IntegerField(source="question.id", read_only=True)

    class Meta:
        model = Answer
        fields = ["question_id", "question_text_snapshot", "text"]


class SubmissionWriteSerializer(serializers.ModelSerializer):
    answers = AnswerWriteItem(many=True, write_only=True)

    class Meta:
        model = Submission
        fields = ["id", "template", "answers"]

    def validate(self, attrs):
        template = attrs.get("template")
        if not template or not template.published:
            raise serializers.ValidationError("Template not found or not published.")

        return attrs

    def create(self, validated_data):
        template = validated_data['template']
        answers_in = self.initial_data.get("answers", [])
        qmap = {q.id: q for q in template.questions.all()}

        missing = []

        for item in answers_in:
            q = qmap.get(item["questionId"])
            if q and q.required and (item.get("text", "").strip() == ""):
                missing.append(q.order)
            if missing:
                raise serializers.ValidationError({"answers": [f"Missing required: Q{', Q'.join(map(str, missing))}"]})

            sub = Submission.objects.create(template=template)
            Answer.objects.bulk_create([
                Answer(
                    submission=sub,
                    question=qmap[item["questionId"]],
                    text=item.get("text", "").strip(),
                    question_text_snapshot=qmap[item["questionId"]].text,
                )
                for item in answers_in
                if item["questionId"] in qmap
            ])
            return sub


class SubmissionReadSerializer(serializers.ModelSerializer):
    answers = AnswerReadSerializer(many=True, read_only=True)

    class Meta:
        model = Submission
        fields = ["id", "template", "submitted_at", "reviewed", "answers"]





