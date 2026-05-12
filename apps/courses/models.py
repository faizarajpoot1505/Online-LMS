from django.db import models
from apps.users.models import User

# Create your models here.
class Course(models.Model):
    BEGINNER = 'beginner'
    INTERMEDIATE = 'intermediate'
    ADVANCED = 'advanced'

    LEVEL_CHOICES = [
        (BEGINNER, 'Beginner'),
        (INTERMEDIATE, 'Intermediate'),
        (ADVANCED, 'Advanced'),
    ]
    instructor = models.ForeignKey(User,on_delete=models.CASCADE,related_name='courses')
    title = models.CharField(max_length=200)
    description = models.TextField()
    thumbnail = models.ImageField(upload_to='course_thumbnails/',blank=True,null=True)
    price = models.DecimalField(max_digits=8,decimal_places=2,default=0.00)
    level = models.CharField(max_length=20,choices=LEVEL_CHOICES,default=BEGINNER)
    is_published = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title


    @property
    def total_lessons(self):
        return self.lessons.count()



class Lesson(models.Model):
    VIDEO = 'video'
    PDF = 'pdf'
    TEXT = 'text'

    TYPE_CHOICES = [
        (VIDEO, 'Video'),
        (PDF, 'PDF'),
        (TEXT, 'Text'),
    ]
    course = models.ForeignKey(Course,on_delete=models.CASCADE,related_name='lessons')
    title = models.CharField(max_length=200)
    lesson_type = models.CharField(max_length=10,choices=TYPE_CHOICES,default=TEXT)
    content = models.TextField(blank=True, null=True)
    video_file = models.FileField(upload_to='videos/',blank=True,null=True)
    pdf_file = models.FileField(upload_to='pdfs/',blank=True,null=True)
    order = models.PositiveIntegerField(default=0) 
    duration_minutes = models.PositiveIntegerField(default=0)
    is_free = models.BooleanField(default=False)  
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.course.title} - {self.title}"



class Quiz(models.Model):
    lesson = models.OneToOneField(Lesson,on_delete=models.CASCADE,related_name='quiz')
    title = models.CharField(max_length=200)
    pass_percentage = models.PositiveIntegerField(default=70)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Quiz: {self.lesson.title}"




class QuizQuestion(models.Model):
    quiz = models.ForeignKey(Quiz,on_delete=models.CASCADE,related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=200)
    option_b = models.CharField(max_length=200)
    option_c = models.CharField(max_length=200, blank=True, null=True)
    option_d = models.CharField(max_length=200, blank=True, null=True)
    OPTION_CHOICES = [
        ('A', 'Option A'),
        ('B', 'Option B'),
        ('C', 'Option C'),
        ('D', 'Option D'),
    ]
    correct_answer = models.CharField(max_length=1,choices=OPTION_CHOICES)

    def __str__(self):
        return f"Q: {self.question_text[:50]}"
    
    
    
    