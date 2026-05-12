from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from .models import Course, Lesson, Quiz, QuizQuestion
from .serializers import (
    CourseListSerializer,
    CourseDetailSerializer,
    CourseCreateSerializer,
    LessonSerializer,
    QuizSerializer,
    QuizQuestionSerializer
)
from .permissions import IsInstructor, IsCourseOwner



class CourseListView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]       
        return [IsAuthenticated(), IsInstructor()] 

    def get(self, request):
        courses = Course.objects.filter(is_published=True)
        serializer = CourseListSerializer(courses, many=True)
        return Response(serializer.data)

    def post(self, request):
        serializer = CourseCreateSerializer(
            data=request.data,
            context={'request': request}
        )
        if serializer.is_valid():
            course = serializer.save()
            return Response({
                "message": "Course created!",
                "course": CourseDetailSerializer(course).data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




class CourseDetailView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsCourseOwner()]

    def get_object(self, pk):
        try:
            return Course.objects.get(pk=pk)
        except Course.DoesNotExist:
            return None


    def get(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response(
                {"error": "Course not found in this!"},
                status=status.HTTP_404_NOT_FOUND
            )
        serializer = CourseDetailSerializer(course)
        return Response(serializer.data)


    def put(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response({"error": "Course not found!"}, status=404)
        self.check_object_permissions(request, course)
        serializer = CourseCreateSerializer(
            course,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        if serializer.is_valid():
            serializer.save()
            return Response({"message": "Course updated!"})

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    def delete(self, request, pk):
        course = self.get_object(pk)
        if not course:
            return Response({"error": "Course not found!"}, status=404)

        self.check_object_permissions(request, course)
        course.delete()
        return Response({"message": "Course delete ho gaya!"})




class LessonListView(APIView):

    def get_permissions(self):
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsAuthenticated(), IsInstructor()]

    
    def get(self, request, course_pk):
        lessons = Lesson.objects.filter(course_id=course_pk)
        serializer = LessonSerializer(lessons, many=True)
        return Response(serializer.data)

    
    def post(self, request, course_pk):
        try:
            course = Course.objects.get(pk=course_pk, instructor=request.user)
        except Course.DoesNotExist:
            return Response({"error": "Course nahi mila ya aap owner nahi!"}, status=404)

        serializer = LessonSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(course=course)
            return Response({
                "message": "Lesson created!",
                "lesson": serializer.data
            }, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



class InstructorCoursesView(APIView):
    permission_classes = [IsAuthenticated, IsInstructor]

    def get(self, request):
        courses = Course.objects.filter(instructor=request.user)
        serializer = CourseListSerializer(courses, many=True)
        return Response({
            "total_courses": courses.count(),
            "courses": serializer.data
        })
         
        
        
        
        