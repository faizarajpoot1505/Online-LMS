from django.db import models
from apps.users.models import User
from apps.courses.models import Course, Lesson


# Create your models here.
class Enrollment(models.Model):
    ACTIVE = 'active'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (ACTIVE, 'Active'),
        (COMPLETED, 'Completed'),
        (CANCELLED, 'Cancelled'),
    ]
    student = models.ForeignKey(User,on_delete=models.CASCADE,related_name='enrollments')
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name='enrollments')
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default=ACTIVE)
    enrolled_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.username} → {self.course.title}"

    
    @property
    def progress_percentage(self):
        total_lessons = self.course.lessons.count()
        if total_lessons == 0:
            return 0
        completed = self.lesson_progress.filter(is_completed=True).count()
        return int((completed / total_lessons) * 100)


    @property
    def is_course_completed(self):
        return self.progress_percentage == 100



class LessonProgress(models.Model):
    enrollment = models.ForeignKey(Enrollment,on_delete=models.CASCADE,related_name='lesson_progress')
    lesson = models.ForeignKey(Lesson,on_delete=models.CASCADE,related_name='progress')
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ['enrollment', 'lesson']

    def __str__(self):
        status = "✅" if self.is_completed else "⏳"
        return f"{status} {self.enrollment.student.username} - {self.lesson.title}"
    
    
    