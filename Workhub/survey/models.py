from django.db import models


class Template(models.Model):
    MAX_NAME_LENGTH = 200
    name = models.CharField(max_length=MAX_NAME_LENGTH)
    created_at = models.DateTimeField(auto_now_add=True)
    published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.name


class Questions(models.Model):
    template = models.ForeignKey(Template, related_name="questions", on_delete=models.CASCADE)
    order = models.PositiveIntegerField()
    text = models.TextField()
    required = models.BooleanField(default=False)

    class Meta:
        ordering = ["order"]
        unique_together = [("template", "order")]


class Submission(models.Model):
    template = models.ForeignKey(Template, related_name="submissions", on_delete=models.CASCADE)
    submitted_at = models.DateTimeField(auto_now_add=True)
    reviewed = models.BooleanField(default=False)

    class Meta:
        ordering = ["-submitted_at"]


class Answer(models.Model):
    submission = models.ForeignKey(Submission, related_name="answers", on_delete=models.CASCADE)
    question = models.ForeignKey(Questions, on_delete=models.PROTECT)
    text = models.TextField(blank=True)
    question_text_snapshot = models.TextField()

    class Meta:
        unique_together = [("submission", "question")]





