from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape, A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO
from django.core.files.base import ContentFile


def generate_certificate_pdf(certificate):
    buffer = BytesIO()
    width, height = landscape(A4)
    c = canvas.Canvas(buffer, pagesize=landscape(A4))

    # background color
    c.setFillColor(colors.HexColor('#f9f6f0'))
    c.rect(0, 0, width, height, fill=True, stroke=False)

    # outer border
    c.setStrokeColor(colors.HexColor('#c8a951'))
    c.setLineWidth(4)
    c.rect(20, 20, width - 40, height - 40, fill=False, stroke=True)

    # inner border
    c.setLineWidth(1.5)
    c.rect(30, 30, width - 60, height - 60, fill=False, stroke=True)

    # header background strip
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.rect(30, height - 100, width - 60, 70, fill=True, stroke=False)

    # header text
    c.setFillColor(colors.HexColor('#c8a951'))
    c.setFont('Helvetica-Bold', 28)
    c.drawCentredString(width / 2, height - 75, 'LMS PORTAL')

    # certificate of completion title
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.setFont('Helvetica-Bold', 36)
    c.drawCentredString(width / 2, height - 160, 'Certificate of Completion')

    # decorative line
    c.setStrokeColor(colors.HexColor('#c8a951'))
    c.setLineWidth(2)
    c.line(width / 2 - 200, height - 175, width / 2 + 200, height - 175)

    # "This is to certify that"
    c.setFillColor(colors.HexColor('#555555'))
    c.setFont('Helvetica', 16)
    c.drawCentredString(width / 2, height - 215, 'This is to certify that')

    # student name
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.setFont('Helvetica-Bold', 42)
    student_name = certificate.student.get_full_name() or certificate.student.username
    c.drawCentredString(width / 2, height - 270, student_name)

    # underline below name
    c.setStrokeColor(colors.HexColor('#1a1a2e'))
    c.setLineWidth(1)
    c.line(width / 2 - 220, height - 280, width / 2 + 220, height - 280)

    # "has successfully completed"
    c.setFillColor(colors.HexColor('#555555'))
    c.setFont('Helvetica', 16)
    c.drawCentredString(width / 2, height - 310, 'has successfully completed the course')

    # course name
    c.setFillColor(colors.HexColor('#1a1a2e'))
    c.setFont('Helvetica-Bold', 26)
    c.drawCentredString(width / 2, height - 355, certificate.course.title)

    # instructor name
    c.setFillColor(colors.HexColor('#555555'))
    c.setFont('Helvetica', 14)
    instructor_name = certificate.course.instructor.get_full_name() or certificate.course.instructor.username
    c.drawCentredString(width / 2, height - 390, f'Instructor: {instructor_name}')

    # date and verify code
    issued_date = certificate.issued_at.strftime('%d %B %Y')
    c.setFont('Helvetica', 12)
    c.setFillColor(colors.HexColor('#888888'))
    c.drawCentredString(width / 2, height - 430, f'Issued on: {issued_date}')
    c.drawCentredString(width / 2, height - 450,
                        f'Verification Code: {str(certificate.verify_code).upper()}')

    # left signature line
    c.setStrokeColor(colors.HexColor('#1a1a2e'))
    c.setLineWidth(1)
    c.line(100, 90, 280, 90)
    c.setFont('Helvetica', 11)
    c.setFillColor(colors.HexColor('#555555'))
    c.drawCentredString(190, 75, instructor_name)
    c.drawCentredString(190, 60, 'Instructor')

    # right signature line
    c.line(width - 280, 90, width - 100, 90)
    c.drawCentredString(width - 190, 75, 'LMS Portal')
    c.drawCentredString(width - 190, 60, 'Authorized Signature')

    c.save()
    buffer.seek(0)

    filename = f"certificate_{certificate.student.username}_{certificate.course.pk}.pdf"
    certificate.pdf_file.save(filename, ContentFile(buffer.read()), save=True)