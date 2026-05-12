from django.contrib import admin
from .models import Certificate

# Register your models here.
@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = [
        'student',
        'course',
        'certificate_id',
        'issued_at'
    ]
    search_fields = [
        'student__username',
        'course__title'
    ]
    readonly_fields = ['certificate_number', 'issued_at']

    def certificate_id(self, obj):
        return obj.certificate_id
    
    