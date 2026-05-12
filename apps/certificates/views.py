from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.http import HttpResponse
from django.core.files.base import ContentFile
from django.utils import timezone
from .models import Certificate
from .serializers import CertificateSerializer
from .pdf_generator import generate_certificate_pdf
from apps.enrollment.models import Enrollment


# Create your views here.
class GenerateCertificateView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, enrollment_id):
        try:
            enrollment = Enrollment.objects.get(pk=enrollment_id,student=request.user)
        except Enrollment.DoesNotExist:
            return Response(
                {"error": "Enrollment nahi mili!"},
                status=status.HTTP_404_NOT_FOUND
            )
        if not enrollment.is_course_completed:
            return Response({
                "error": "Pehle course complete karo!",
                "current_progress": f"{enrollment.progress_percentage}%",
                "message": "100% complete hone ke baad certificate milega"
            }, status=status.HTTP_400_BAD_REQUEST)

        existing = Certificate.objects.filter(
            student=request.user,
            course=enrollment.course
        ).first()

        if existing:
            serializer = CertificateSerializer(existing)
            return Response({
                "message": "Certificate pehle se bana hua hai!",
                "certificate": serializer.data
            })
        pdf_buffer = generate_certificate_pdf(
            student_name=request.user.get_full_name() or request.user.username,
            course_name=enrollment.course.title,
            certificate_number=str(Certificate().certificate_number)[:8].upper(),
            issued_date=timezone.now()
        )
        certificate = Certificate.objects.create(student=request.user,course=enrollment.course)
        file_name = f"certificate_{certificate.certificate_id}.pdf"
        certificate.pdf_file.save(file_name,ContentFile(pdf_buffer.read()))
        serializer = CertificateSerializer(certificate)
        return Response({
            "message": "Certificate ban gaya! 🎓",
            "certificate": serializer.data
        }, status=status.HTTP_201_CREATED)





class DownloadCertificateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, certificate_id):
        try:
            certificate = Certificate.objects.get(pk=certificate_id,student=request.user)
        except Certificate.DoesNotExist:
            return Response(
                {"error": "Certificate nahi mila!"},
                status=status.HTTP_404_NOT_FOUND
            )
        pdf_buffer = generate_certificate_pdf(
            student_name=request.user.get_full_name() or request.user.username,
            course_name=certificate.course.title,
            certificate_number=certificate.certificate_id,
            issued_date=certificate.issued_at
        )
        response = HttpResponse(
            pdf_buffer.read(),
            content_type='application/pdf'
        )
        response['Content-Disposition'] = (
            f'attachment; filename="certificate_{certificate.certificate_id}.pdf"'
        )
        return response




class MyCertificatesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        certificates = Certificate.objects.filter(
            student=request.user
        ).select_related('course')
        serializer = CertificateSerializer(certificates, many=True)
        return Response({
            "total_certificates": certificates.count(),
            "certificates": serializer.data
        })




class VerifyCertificateView(APIView):
    permission_classes = []

    def get(self, request, certificate_number):
        try:
            certificate = Certificate.objects.get(certificate_number=certificate_number)
            return Response({
                "valid": True,
                "student": certificate.student.username,
                "course": certificate.course.title,
                "issued_at": certificate.issued_at
            })
        except Certificate.DoesNotExist:
            return Response({
                "valid": False,
                "message": "Ye certificate valid nahi hai!"
            })
            
            
            
            