# hospital_app/utils/pdf_utils.py
import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Flowable
from reportlab.lib import colors
from datetime import datetime

def _format_datetime(dt):
    if not dt:
        return ""
    try:
        return dt.strftime("%Y-%m-%d %H:%M")
    except Exception:
        return str(dt)

def create_appointment_pdf(appointment, prescriptions=None):
    """
    Given an Appointment model instance and optional prescriptions list,
    return a bytes object containing a PDF file.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, leftMargin=20*mm, rightMargin=20*mm, topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    normal = styles["Normal"]
    title_style = ParagraphStyle("title", parent=styles["Heading1"], alignment=1, spaceAfter=6)
    small = ParagraphStyle("small", parent=normal, fontSize=9, spaceAfter=4)
    elements = []

    # Title
    elements.append(Paragraph("Hospital Appointment Details", title_style))
    elements.append(Spacer(1, 6))

    # Appointment summary table
    data = [
        ["Appointment ID:", str(appointment.id)],
        ["Date & Time:", _format_datetime(appointment.date_time)],
        ["Status:", appointment.status or ""],
        ["Patient:", appointment.patient.name if appointment.patient else ""],
        ["Patient Contact:", appointment.patient.contact if appointment.patient else ""],
        ["Doctor:", appointment.doctor.name if appointment.doctor else ""],
        ["Doctor Specialty:", appointment.doctor.specialty if appointment.doctor else ""],
        ["Reason:", appointment.reason or ""],
    ]
    table = Table(data, hAlign="LEFT", colWidths=[90*mm, None])
    table.setStyle(TableStyle([
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("TEXTCOLOR", (0,0), (0,-1), colors.darkblue),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 10))

    # Prescriptions list (if passed)
    elements.append(Paragraph("Prescriptions / Notes", styles["Heading3"]))
    if prescriptions:
        for pr in prescriptions:
            ts = ParagraphStyle("presc", parent=normal, fontSize=10, leftIndent=6, spaceAfter=6)
            header = Paragraph(f"<b>{pr.created_at.strftime('%Y-%m-%d %H:%M')}</b>", small)
            elements.append(header)
            elements.append(Paragraph((pr.notes or "").replace("\n", "<br/>"), ts))
            elements.append(Spacer(1, 6))
    else:
        elements.append(Paragraph("No prescriptions recorded.", small))
    elements.append(Spacer(1, 10))

    # Footer / generated timestamp
    elements.append(Spacer(1, 20))
    footer = Paragraph(f"Generated on {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", ParagraphStyle("footer", parent=small, alignment=2))
    elements.append(footer)

    doc.build(elements)
    buffer.seek(0)
    return buffer.getvalue()
