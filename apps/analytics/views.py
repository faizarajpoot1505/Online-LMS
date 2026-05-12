from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Count, Sum, Avg
from django.utils import timezone
from apps.courses.models import Course, Lesson
from apps.enrollment.models import Enrollment, LessonProgress
from apps.users.models import User
from apps.payments.models import Payment, UserSubscription




class IsInstructorMixin:
    def check_instructor(self, request):
        if request.user.role != 'instructor':
            return False
        return True


 
class IsAdminMixin:
    def check_admin(self, request):
        if not request.user.is_staff and request.user.role != 'admin':
            return False
        return True




class InstructorDashboardView(IsInstructorMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not self.check_instructor(request):
            return Response(
                {"error": "Sirf instructor dekh sakta hai!"},
                status=403
            )
        my_courses = Course.objects.filter(
            instructor=request.user
        )
        total_students = Enrollment.objects.filter(
            course__in=my_courses
        ).values('student').distinct().count()
        total_revenue = Payment.objects.filter(
            user__enrollments__course__in=my_courses,
            status='success'
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        course_stats = []
        for course in my_courses:

            enrolled = Enrollment.objects.filter(course=course).count()
            completed = Enrollment.objects.filter(course=course,status='completed').count()
            completion_rate = 0
            if enrolled > 0:
                completion_rate = int((completed / enrolled) * 100)

            course_stats.append({
                "course_id": course.id,
                "course_title": course.title,
                "total_lessons": course.total_lessons,
                "enrolled_students": enrolled,
                "completed_students": completed,
                "completion_rate": f"{completion_rate}%",
                "is_published": course.is_published,
            })

        popular_courses = Course.objects.filter(
            instructor=request.user
        ).annotate(
            enrollment_count=Count('enrollments')
        ).order_by('-enrollment_count')[:3]

        popular_list = []
        for course in popular_courses:
            popular_list.append({
                "title": course.title,
                "enrolled": course.enrollment_count
            })

        recent_enrollments = Enrollment.objects.filter(
            course__in=my_courses
        ).select_related(
            'student', 'course'
        ).order_by('-enrolled_at')[:5]

        recent_list = []
        for enrollment in recent_enrollments:
            recent_list.append({
                "student": enrollment.student.username,
                "course": enrollment.course.title,
                "enrolled_at": enrollment.enrolled_at,
                "progress": f"{enrollment.progress_percentage}%"
            })

        return Response({
            "instructor": request.user.username,

            "summary": {
                "total_courses": my_courses.count(),
                "published_courses": my_courses.filter(
                    is_published=True
                ).count(),
                "total_students": total_students,
                "total_revenue": f"Rs. {total_revenue}",
            },

            "course_stats": course_stats,
            "popular_courses": popular_list,
            "recent_enrollments": recent_list,
        })




class AdminDashboardView(IsAdminMixin, APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        if not self.check_admin(request):
            return Response({"error": "Sirf admin dekh sakta hai!"},status=403)

        total_users = User.objects.count()
        total_students = User.objects.filter(role='student').count()
        total_instructors = User.objects.filter(role='instructor').count()
        total_courses = Course.objects.count()
        published_courses = Course.objects.filter(is_published=True).count()
        total_enrollments = Enrollment.objects.count()
        completed_enrollments = Enrollment.objects.filter(status='completed').count()
        total_revenue = Payment.objects.filter(
            status='success'
        ).aggregate(
            total=Sum('amount')
        )['total'] or 0

        active_subscriptions = UserSubscription.objects.filter(status='active').count()
        free_users = UserSubscription.objects.filter(plan__name='free').count()
        basic_users = UserSubscription.objects.filter(plan__name='basic').count()
        pro_users = UserSubscription.objects.filter(plan__name='pro').count()
        top_courses = Course.objects.annotate(enrollment_count=Count('enrollments')).order_by('-enrollment_count')[:5]
        top_courses_list = []
        for course in top_courses:
            top_courses_list.append({
                "title": course.title,
                "instructor": course.instructor.username,
                "enrolled": course.enrollment_count,
                "is_published": course.is_published
            })

        top_instructors = User.objects.filter(
            role='instructor'
        ).annotate(
            student_count=Count('courses__enrollments')
        ).order_by('-student_count')[:5]

        top_instructors_list = []
        for instructor in top_instructors:
            top_instructors_list.append({
                "username": instructor.username,
                "total_courses": instructor.courses.count(),
                "total_students": instructor.student_count
            })

        recent_users = User.objects.order_by('-date_joined')[:5]

        recent_users_list = []
        for user in recent_users:
            recent_users_list.append({
                "username": user.username,
                "role": user.role,
                "joined": user.date_joined
            })

        return Response({
            "admin": request.user.username,
            "users": {
                "total": total_users,
                "students": total_students,
                "instructors": total_instructors,
                "recent": recent_users_list
            },
            "courses": {
                "total": total_courses,
                "published": published_courses,
                "unpublished": total_courses - published_courses,
                "top_courses": top_courses_list
            },
            "enrollments": {
                "total": total_enrollments,
                "completed": completed_enrollments,
                "in_progress": total_enrollments - completed_enrollments,
                "completion_rate": f"{int((completed_enrollments / total_enrollments * 100) if total_enrollments > 0 else 0)}%"
            },
            "revenue": {
                "total": f"Rs. {total_revenue}",
                "active_subscriptions": active_subscriptions,
                "plans": {
                    "free": free_users,
                    "basic": basic_users,
                    "pro": pro_users
                }
            },
            "top_instructors": top_instructors_list,
        })





class StudentDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        enrollments = Enrollment.objects.filter(
            student=request.user
        ).select_related('course')

        total_enrolled = enrollments.count()
        completed = enrollments.filter(
            status='completed'
        ).count()
        in_progress = enrollments.filter(
            status='active'
        ).count()
        courses_progress = []
        for enrollment in enrollments:
            courses_progress.append({
                "course_id": enrollment.course.id,
                "course_title": enrollment.course.title,
                "progress": f"{enrollment.progress_percentage}%",
                "status": enrollment.status,
                "enrolled_at": enrollment.enrolled_at,
            })

    
        from apps.certificates.models import Certificate
        certificates = Certificate.objects.filter(
            student=request.user
        ).count()
        try:
            subscription = UserSubscription.objects.get(user=request.user)
            sub_info = {
                "plan": subscription.plan.name,
                "status": subscription.status
            }
        except UserSubscription.DoesNotExist:
            sub_info = {
                "plan": "free",
                "status": "no subscription"
            }

        return Response({
            "student": request.user.username,
            "summary": {
                "total_enrolled": total_enrolled,
                "completed_courses": completed,
                "in_progress": in_progress,
                "certificates_earned": certificates,
            },
            "subscription": sub_info,
            "my_courses": courses_progress,
        })
        
        
        
        