import os
from uuid import uuid4
from textwrap import dedent

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

from pdf_generator import PDFRequest, Section, generate_pdf


OUTPUT_DIR = "generated_pdfs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


app = FastAPI(
    title="SmartPDFAI – Proposal PDF Backend",
    description="Job post and project inputs to structured proposal PDF",
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class JobProposalRequest(BaseModel):
    client_name: str
    project_title: str
    job_post_text: str
    freelancer_name: str
    budget: str
    timeline: str
    tech_stack: str
    value_points: str
    extra_notes: str | None = None


def clean_text_for_pdf(text: str) -> str:
    """
    ReportLab Paragraph bazı HTML karakterlerine hassas.
    Bu yüzden metni güvenli hale getiriyoruz.
    """
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace("\n", "<br/>")
    )


def build_proposal_pdf_request(data: JobProposalRequest) -> PDFRequest:
    safe_job_post = clean_text_for_pdf(data.job_post_text)
    safe_value_points = clean_text_for_pdf(data.value_points)
    safe_extra_notes = clean_text_for_pdf(data.extra_notes) if data.extra_notes else None

    intro = dedent(
        f"""
        Hi {data.client_name},

        Thank you for posting the "{data.project_title}" opportunity. After carefully reviewing your job post,
        I would like to help you build a reliable and scalable solution that fits your workflow
        instead of adding unnecessary complexity.
        """
    ).strip()

    understanding = dedent(
        f"""
        Based on your job description, you are looking for a developer who can:<br/>
        - Understand your business context, not just the technical stack,<br/>
        - Implement a clean and maintainable solution,<br/>
        - Communicate clearly and deliver on time.<br/><br/>

        <b>Job Post Summary:</b><br/>
        {safe_job_post}
        """
    ).strip()

    solution = dedent(
        f"""
        My approach would be to design the system with clear structure, predictable behavior,
        and maintainable code.<br/><br/>

        At a high level, I would:<br/>
        - Analyze the exact business rules and required user flows,<br/>
        - Design a modular backend architecture using: {data.tech_stack},<br/>
        - Implement validation, error handling, and clean API responses,<br/>
        - Make the system easy to extend later,<br/>
        - Provide concise documentation for handover.
        """
    ).strip()

    deliverables = dedent(
        """
        The main deliverables for this project would include:<br/><br/>

        - Fully working backend for the requested features,<br/>
        - Clear API endpoints with example requests and responses,<br/>
        - Basic deployment and environment setup instructions,<br/>
        - Clean project structure,<br/>
        - Optional short walkthrough for handover.
        """
    ).strip()

    timeline_budget = dedent(
        f"""
        Estimated timeline for this project: <b>{data.timeline}</b>.<br/><br/>

        Proposed budget range: <b>{data.budget}</b>.<br/><br/>

        These estimates are based on the information currently available. After clarifying the final scope,
        the timeline and budget can be adjusted more precisely.
        """
    ).strip()

    why_me = dedent(
        f"""
        Why work with me:<br/><br/>

        - I focus on building practical and maintainable systems.<br/>
        - I value clear communication and fast feedback loops.<br/>
        - I document what I build so the project is easy to understand later.<br/>
        - I can handle both backend implementation and solution design.<br/><br/>

        <b>Value points:</b><br/>
        {safe_value_points}
        """
    ).strip()

    closing = dedent(
        f"""
        If this approach sounds aligned with what you are looking for, I would be happy to discuss
        the requirements and suggest a clear implementation plan.<br/><br/>

        Best regards,<br/>
        {data.freelancer_name}
        """
    ).strip()

    sections: list[Section] = [
        Section(heading="Introduction", body=intro),
        Section(heading="Understanding Your Needs", body=understanding),
        Section(heading="Proposed Solution", body=solution),
        Section(heading="Deliverables", body=deliverables),
        Section(heading="Timeline & Budget", body=timeline_budget),
        Section(heading="Why Work With Me", body=why_me),
        Section(heading="Next Steps", body=closing),
    ]

    if safe_extra_notes:
        sections.append(
            Section(
                heading="Additional Notes",
                body=safe_extra_notes,
            )
        )

    return PDFRequest(
        title=f"{data.project_title} – Project Proposal",
        subtitle="Prepared based on the project details",
        client_name=data.client_name,
        sections=sections,
        footer=f"Prepared by {data.freelancer_name} – SmartPDFAI Proposal Engine",
    )


@app.post("/proposal-pdf")
async def create_proposal_pdf(request: JobProposalRequest):
    try:
        file_id = uuid4().hex
        filename = os.path.join(OUTPUT_DIR, f"proposal_{file_id}.pdf")

        pdf_data = build_proposal_pdf_request(request)
        generate_pdf(pdf_data, filename)

        with open(filename, "rb") as pdf_file:
            pdf_bytes = pdf_file.read()

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": 'attachment; filename="proposal.pdf"'
            },
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF oluşturulurken hata: {e}")


@app.get("/")
async def root():
    return {"message": "SmartPDFAI Proposal Backend is running"}
