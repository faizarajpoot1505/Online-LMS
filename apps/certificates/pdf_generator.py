from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import inch, cm
from reportlab.pdfgen import canvas
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph
import io
from django.utils import timezone


def generate_certificate_pdf(student_name, course_name, certificate_number, issued_date):
    buffer = io.BytesIO()

    page_width, page_height = landscape(A4)
    c = canvas.Canvas(buffer, pagesize=landscape(A4))
    c.setFillColor(colors.HexColor('#FFFEF7'))
    c.rect(0, 0, page_width, page_height, fill=True, stroke=False)
    c.setStrokeColor(colors.HexColor('#B8860B'))
    c.setLineWidth(4)
    c.rect(20, 20, page_width - 40, page_height - 40, fill=False)
    c.setStrokeColor(colors.HexColor('#DAA520'))
    c.setLineWidth(1.5)
    c.rect(35, 35, page_width - 70, page_height - 70, fill=False)
    c.setFont("Helvetica-Bold", 36)
    c.setFillColor(colors.HexColor('#1a1a2e'))
    title = "CERTIFICATE OF COMPLETION"
    title_width = c.stringWidth(title, "Helvetica-Bold", 36)
    c.drawString(
        (page_width - title_width) / 2,  
        page_height - 120,
        title
    )
    c.setStrokeColor(colors.HexColor('#DAA520'))
    c.setLineWidth(2)
    c.line(
        page_width * 0.2,
        page_height - 140,
        page_width * 0.8,
        page_height - 140
    )
    c.setFont("Helvetica", 18)
    c.setFillColor(colors.HexColor('#555555'))
    text = "This is to certify that"
    text_width = c.stringWidth(text, "Helvetica", 18)
    c.drawString(
        (page_width - text_width) / 2,
        page_height - 190,
        text
    )
    c.setFont("Helvetica-Bold", 48)
    c.setFillColor(colors.HexColor('#16213e'))
    name_width = c.stringWidth(student_name, "Helvetica-Bold", 48)
    c.drawString(
        (page_width - name_width) / 2,
        page_height - 260,
        student_name
    )
    name_line_start = (page_width - name_width) / 2
    c.setStrokeColor(colors.HexColor('#B8860B'))
    c.setLineWidth(1)
    c.line(
        name_line_start,
        page_height - 270,
        name_line_start + name_width,
        page_height - 270
    )
    c.setFont("Helvetica", 18)
    c.setFillColor(colors.HexColor('#555555'))
    text2 = "has successfully completed the course"
    text2_width = c.stringWidth(text2, "Helvetica", 18)
    c.drawString(
        (page_width - text2_width) / 2,
        page_height - 310,
        text2
    )
    c.setFont("Helvetica-Bold", 32)
    c.setFillColor(colors.HexColor('#0f3460'))
    course_width = c.stringWidth(course_name, "Helvetica-Bold", 32)
    
    if course_width > page_width - 100:
        c.setFont("Helvetica-Bold", 16)
        course_width = c.stringWidth(course_name, "Helvetica-Bold", 24)

    c.drawString(
        (page_width - course_width) / 2,
        page_height - 370,
        course_name
    )
    date_str = issued_date.strftime("%B %d, %Y")  
    c.setFont("Helvetica", 14)
    c.setFillColor(colors.HexColor('#777777'))
    date_text = f"Issued on: {date_str}"
    date_width = c.stringWidth(date_text, "Helvetica", 14)
    c.drawString(
        (page_width - date_width) / 2,
        page_height - 420,
        date_text
    )
    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor('#999999'))
    cert_text = f"Certificate ID: {certificate_number}"
    c.drawString(50, 60, cert_text)
    c.setFont("Helvetica-Bold", 14)
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.drawString(page_width - 200, 80, "Online LMS")

    c.setFont("Helvetica", 10)
    c.setFillColor(colors.HexColor('#777777'))
    c.drawString(page_width - 200, 65, "Learning Platform")

    c.setStrokeColor(colors.HexColor('#333333'))
    c.setLineWidth(1)
    c.line(page_width - 220, 90, page_width - 60, 90)
    c.save()

    buffer.seek(0)
    return buffer

