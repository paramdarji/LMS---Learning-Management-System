from django.db import models
from accounts.models import User
from courses.models import Course, Lesson


class Enrollment(models.Model):
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='enrollments')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed = models.BooleanField(default=False)

    class Meta:
        unique_together = ('student', 'course')  # student can enroll only once

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"

    def progress_percentage(self):
        total_lessons = Lesson.objects.filter(section__course=self.course).count()
        if total_lessons == 0:
            return 0
        completed_lessons = self.lesson_progress.filter(completed=True).count()
        return int((completed_lessons / total_lessons) * 100)


class LessonProgress(models.Model):
    enrollment = models.ForeignKey(Enrollment, on_delete=models.CASCADE, related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson, on_delete=models.CASCADE)
    completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('enrollment', 'lesson')

    def __str__(self):
        return f"{self.enrollment.student.username} - {self.lesson.title}"