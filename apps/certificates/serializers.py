from rest_framework import serializers
from .models import Certificate


class CertificateSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source='student.username',read_only=True)
    course_name = serializers.CharField(source='course.title',read_only=True)
    certificate_id = serializers.CharField(read_only=True)

    class Meta:
        model = Certificate
        fields = [
            'id',
            'student_name',
            'course_name',
            'certificate_id',
            'certificate_number',
            'pdf_file',
            'issued_at'
        ]
        read_only_fields = [
            'certificate_number',
            'issued_at'
        ]
        
        
        