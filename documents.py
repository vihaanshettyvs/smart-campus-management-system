from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor, white
from reportlab.lib.utils import simpleSplit


def create_document(title, subtitle):
    """Create a PDF with common Smart Campus branding."""

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)

    width, height = A4

    pdf.setTitle(title)

    # Header background
    pdf.setFillColor(HexColor("#172554"))
    pdf.rect(0, height - 155, width, 155, fill=1, stroke=0)

    pdf.setFillColor(white)
    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(45, height - 42, "SMART CAMPUS")

    pdf.setFont("Helvetica-Bold", 23)
    pdf.drawString(45, height - 85, title)

    pdf.setFont("Helvetica", 11)
    pdf.drawString(45, height - 112, subtitle)

    return buffer, pdf


def draw_field(pdf, label, value, y):
    """Display a labeled information field."""

    pdf.setFillColor(HexColor("#64748B"))
    pdf.setFont("Helvetica-Bold", 10)
    pdf.drawString(45, y, label.upper())

    pdf.setFillColor(HexColor("#0F172A"))
    pdf.setFont("Helvetica", 12)

    lines = simpleSplit(
        str(value), "Helvetica", 12, A4[0] - 90
    )

    for line in lines:
        y -= 19
        pdf.drawString(45, y, line)

    return y - 28


def finish_document(buffer, pdf):
    """Complete the PDF and return its bytes."""

    pdf.setStrokeColor(HexColor("#CBD5E1"))
    pdf.line(45, 75, A4[0] - 45, 75)

    pdf.setFillColor(HexColor("#64748B"))
    pdf.setFont("Helvetica", 9)
    pdf.drawString(
        45, 58,
        "Smart Campus | Student Event Registration Portal"
    )

    pdf.drawString(
        45, 43,
        "Demonstration document - college project"
    )

    pdf.showPage()
    pdf.save()

    data = buffer.getvalue()
    buffer.close()

    return data


def generate_brochure(event):
    """Generate an event brochure."""

    buffer, pdf = create_document(
        "Event Brochure",
        "Discover. Participate. Connect."
    )

    y = A4[1] - 195

    fields = [
        ("Event", event["event_name"]),
        ("Category", event["category"]),
        ("Description", event["description"]),
        ("Date and time", event["date"] + " | " + event["time"]),
        ("Venue", event["venue"]),
        ("Registration deadline", event["deadline"] or "No deadline"),
        ("Capacity", event["capacity"] or "Unlimited"),
        ("Organizer", event["organizer_name"])
    ]

    for label, value in fields:
        y = draw_field(pdf, label, value, y)

    return finish_document(buffer, pdf)


def generate_confirmation(user, registration):
    """Generate a student's registration confirmation."""

    buffer, pdf = create_document(
        "Registration Confirmation",
        "Your event registration has been recorded."
    )

    y = A4[1] - 195

    fields = [
        ("Registration ID", registration["registration_id"]),
        ("Student name", user["name"]),
        ("USN", user["student_id"]),
        ("Department", user["department"]),
        ("Event", registration["event_name"]),
        ("Date and time",
         registration["date"] + " | " + registration["time"]),
        ("Venue", registration["venue"]),
        ("Registered on", registration["registration_date"])
    ]

    for label, value in fields:
        y = draw_field(pdf, label, value, y)

    return finish_document(buffer, pdf)
