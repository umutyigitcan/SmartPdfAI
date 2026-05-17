from typing import List, Optional

from pydantic import BaseModel
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


class Section(BaseModel):
    heading: Optional[str] = None
    body: Optional[str] = None


class PDFRequest(BaseModel):
    title: Optional[str] = None
    subtitle: Optional[str] = None
    client_name: Optional[str] = None
    sections: List[Section] = []
    footer: Optional[str] = None


def generate_pdf(data: PDFRequest, filename: str) -> str:
    doc = SimpleDocTemplate(
        filename,
        pagesize=A4,
        leftMargin=40,
        rightMargin=40,
        topMargin=60,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontName="Helvetica-Bold",
        fontSize=22,
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "SubtitleCustom",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=11,
        textColor="#666666",
        spaceAfter=20,
    )

    section_heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=14,
        spaceBefore=12,
        spaceAfter=4,
    )

    body_style = ParagraphStyle(
        "Body",
        parent=styles["Normal"],
        fontSize=11,
        leading=14,
        spaceAfter=6,
    )

    footer_style = ParagraphStyle(
        "Footer",
        parent=styles["Normal"],
        alignment=TA_RIGHT,
        fontSize=9,
        textColor="#888888",
        spaceBefore=20,
    )

    story = []

    if data.title:
        story.append(Paragraph(data.title, title_style))

    if data.subtitle:
        story.append(Paragraph(data.subtitle, subtitle_style))

    if data.client_name:
        story.append(Paragraph(f"Client: <b>{data.client_name}</b>", styles["Normal"]))
        story.append(Spacer(1, 12))

    for section in data.sections:
        if section.heading:
            story.append(Paragraph(section.heading, section_heading_style))
        if section.body:
            story.append(Paragraph(section.body, body_style))
            story.append(Spacer(1, 4))

    if data.footer:
        story.append(Spacer(1, 12))
        story.append(Paragraph(data.footer, footer_style))

    doc.build(story)

    return filename
