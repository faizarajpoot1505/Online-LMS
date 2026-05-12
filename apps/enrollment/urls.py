from django.urls import path
from .views import (
    EnrollView,
    MyEnrollmentsView,
    EnrollmentDetailView,
    CompleteLessonView,
    MyProgressView
)


urlpatterns = [
    path('enroll/', EnrollView.as_view(), name='enroll'),
    path('my-enrollments/', MyEnrollmentsView.as_view(), name='my-enrollments'),
    path('<int:pk>/', EnrollmentDetailView.as_view(), name='enrollment-detail'),
    path('complete-lesson/<int:lesson_id>/', CompleteLessonView.as_view(), name='complete-lesson'),
    path('<int:enrollment_id>/progress/', MyProgressView.as_view(), name='my-progress'),
]