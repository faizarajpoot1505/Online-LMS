from rest_framework import serializers
from .models import Enrollment, LessonProgress
from apps.courses.models import Course, Lesson



class LessonProgressSerializer(serializers.ModelSerializer):
    lesson_title = serializers.CharField(source='lesson.title',read_only=True)
    lesson_type = serializers.CharField(source='lesson.lesson_type',read_only=True)

    class Meta:
        model = LessonProgress
        fields = [
            'id',
            'lesson',
            'lesson_title',
            'lesson_type',
            'is_completed',
            'completed_at'
        ]
        read_only_fields = ['completed_at']



class EnrollmentSerializer(serializers.ModelSerializer):
    course_title = serializers.CharField(
         source='course.title',
        read_only=True
    )
    course_thumbnail = serializers.ImageField(
        source='course.thumbnail',
        read_only=True
    )
    student_name = serializers.CharField(
        source='student.username',
        read_only=True
    )
    progress_percentage = serializers.IntegerField(read_only=True)
    is_course_completed = serializers.BooleanField(read_only=True)
    lesson_progress = LessonProgressSerializer(many=True, read_only=True)

    class Meta:
        model = Enrollment
        fields = [
            'id',
            'student_name',
            'course',
            'course_title',
            'course_thumbnail',
            'status',
            'enrolled_at',
            'completed_at',
            'progress_percentage',
            'is_course_completed',
            'lesson_progress'
        ]
        read_only_fields = [
            'student_name',
            'status',
            'enrolled_at',
            'completed_at',
            'progress_percentage',
            'is_course_completed'
        ]





class EnrollSerializer(serializers.Serializer):
    course_id = serializers.IntegerField()

    def validate_course_id(self, value):
        
        try:
            course = Course.objects.get(pk=value, is_published=True)
        except Course.DoesNotExist:
            raise serializers.ValidationError(
                "Course nahi mila ya published nahi hai!"
            )
        return value
    
    
    