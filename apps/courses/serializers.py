from rest_framework import serializers
from .models import Course, Lesson, Quiz, QuizQuestion


class QuizQuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = QuizQuestion
        fields = ['id','question_text','option_a','option_b','option_c','option_d','correct_answer']



class QuizSerializer(serializers.ModelSerializer):
    questions = QuizQuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = ['id', 'title', 'pass_percentage', 'questions']



class LessonSerializer(serializers.ModelSerializer):
    quiz = QuizSerializer(read_only=True) 

    class Meta:
        model = Lesson
        fields = ['id','title','lesson_type','content','video_file','pdf_file','order','duration_minutes','is_free','quiz']




class CourseListSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(
        source='instructor.username',
        read_only=True
    )
    total_lessons = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'description',
            'thumbnail',
            'price',
            'level',
            'is_published',
            'instructor_name',
            'total_lessons'
        ]



class CourseDetailSerializer(serializers.ModelSerializer):
    instructor_name = serializers.CharField(
        source='instructor.username',
        read_only=True
    )
    lessons = LessonSerializer(many=True, read_only=True)
    total_lessons = serializers.IntegerField(read_only=True)

    class Meta:
        model = Course
        fields = [
            'id',
            'title',
            'description',
            'thumbnail',
            'price',
            'level',
            'is_published',
            'instructor_name',
            'lessons',
            'total_lessons',
            'created_at'
        ]




class CourseCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Course
        fields = [
            'title',
            'description',
            'thumbnail',
            'price',
            'level',
            'is_published'
        ]

    def create(self, validated_data):
        instructor = self.context['request'].user
        course = Course.objects.create(instructor=instructor,**validated_data)
        return course
    
    
    