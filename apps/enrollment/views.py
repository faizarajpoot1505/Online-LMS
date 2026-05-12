from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from .models import Enrollment, LessonProgress
from .serializers import (
    EnrollmentSerializer,
    EnrollSerializer,
    LessonProgressSerializer
)
from apps.courses.models import Course, Lesson



class EnrollView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = EnrollSerializer(data=request.data)

        if serializer.is_valid():
            course_id = serializer.validated_data['course_id']
            course = Course.objects.get(pk=course_id)
            if Enrollment.objects.filter(student=request.user,course=course).exists():
                return Response(
                    {"error": "Aap pehle se enrolled hain!"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            enrollment = Enrollment.objects.create(student=request.user,course=course)
            lessons = course.lessons.all()
            for lesson in lessons:
                LessonProgress.objects.create(enrollment=enrollment,lesson=lesson )

            return Response({
                "message": f"'{course.title}' mein enroll ho gaye!",
                "enrollment_id": enrollment.id
            }, status=status.HTTP_201_CREATED)

        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )




class MyEnrollmentsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        enrollments = Enrollment.objects.filter(student=request.user).select_related('course')
        serializer = EnrollmentSerializer(enrollments, many=True)

        return Response({
            "total_enrollments": enrollments.count(),
            "enrollments": serializer.data
        })




class EnrollmentDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, pk):
        try:
            enrollment = Enrollment.objects.get(pk=pk,student=request.user)
        except Enrollment.DoesNotExist:
            return Response(
                {"error": "Enrollment nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = EnrollmentSerializer(enrollment)
        return Response(serializer.data)




class CompleteLessonView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, lesson_id):
        try:
            lesson = Lesson.objects.get(pk=lesson_id)
        except Lesson.DoesNotExist:
            return Response({"error": "Lesson nahi mila!"},status=status.HTTP_404_NOT_FOUND)

        try:
            enrollment = Enrollment.objects.get(student=request.user,course=lesson.course)
        except Enrollment.DoesNotExist:
            return Response(
                {"error": "Pehle course mein enroll karo!"},
                status=status.HTTP_400_BAD_REQUEST
            )
        lesson_progress, created = LessonProgress.objects.get_or_create(enrollment=enrollment,lesson=lesson)
        if lesson_progress.is_completed:
            return Response({
                "message": "Ye lesson pehle se complete hai!",
                "progress": enrollment.progress_percentage
            })

        lesson_progress.is_completed = True
        lesson_progress.completed_at = timezone.now()
        lesson_progress.save()
        progress = enrollment.progress_percentage

        if enrollment.is_course_completed:
            enrollment.status = Enrollment.COMPLETED
            enrollment.completed_at = timezone.now()
            enrollment.save()

            return Response({
                "message": "Congratulation! Course complete ho gaya! 🎉",
                "progress": 100,
                "course_completed": True,
                "enrollment_id": enrollment.id
            })
        return Response({
            "message": f"Lesson complete! Progress: {progress}%",
            "progress": progress,
            "course_completed": False
        })



class MyProgressView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, enrollment_id):
        try:
            enrollment = Enrollment.objects.get(pk=enrollment_id,student=request.user)
        except Enrollment.DoesNotExist:
            return Response(
                {"error": "Enrollment nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        all_progress = LessonProgress.objects.filter(enrollment=enrollment).select_related('lesson')
        progress_data = LessonProgressSerializer(all_progress,many=True).data

        return Response({
            "course": enrollment.course.title,
            "progress_percentage": enrollment.progress_percentage,
            "status": enrollment.status,
            "total_lessons": enrollment.course.total_lessons,
            "completed_lessons": all_progress.filter(
                is_completed=True
            ).count(),
            "lessons": progress_data
        })
        
        
        
        