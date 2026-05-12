from django.urls import path
from .views import (CourseListView, CourseDetailView, LessonListView, InstructorCoursesView)


urlpatterns = [
    path('', CourseListView.as_view(), name='course-list'),
    path('<int:pk>/', CourseDetailView.as_view(), name='course-detail'),
    path('<int:course_pk>/lessons/', LessonListView.as_view(), name='lesson-list'),
    path('my-courses/', InstructorCoursesView.as_view(), name='my-courses'),
]