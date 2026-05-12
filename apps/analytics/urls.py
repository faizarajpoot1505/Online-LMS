from django.urls import path
from .views import (InstructorDashboardView,AdminDashboardView,StudentDashboardView)

urlpatterns = [
    path('instructor/',InstructorDashboardView.as_view(),name='instructor-dashboard'),
    path('admin/',AdminDashboardView.as_view(),name='admin-dashboard'),
    path('student/',StudentDashboardView.as_view(),name='student-dashboard'),
]