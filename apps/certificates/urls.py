from django.urls import path
from .views import (
    GenerateCertificateView,
    DownloadCertificateView,
    MyCertificatesView,
    VerifyCertificateView
)


urlpatterns = [
    path('generate/<int:enrollment_id>/',GenerateCertificateView.as_view(),name='generate-certificate'),
    path('download/<int:certificate_id>/',DownloadCertificateView.as_view(),name='download-certificate'),
    path('my-certificates/',MyCertificatesView.as_view(),name='my-certificates'),
    path('verify/<uuid:certificate_number>/',VerifyCertificateView.as_view(),name='verify-certificate'),
]