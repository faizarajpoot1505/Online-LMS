from django.db import models
from apps.users.models import User
from apps.courses.models import Course
import uuid

# Create your models here.
class Certificate(models.Model):
    student = models.ForeignKey(User,on_delete=models.CASCADE,related_name='certificates')
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name='certificates')
    certificate_number = models.UUIDField(default=uuid.uuid4,editable=False,unique=True)
    pdf_file = models.FileField(upload_to='certificates/',blank=True,null=True)
    issued_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['student', 'course']

    def __str__(self):
        return f"{self.student.username} - {self.course.title}"

    @property
    def certificate_id(self):
        return str(self.certificate_number).upper()[:8]
    
    
    