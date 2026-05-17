import os
from uuid import uuid4
from textwrap import dedent

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pydantic import BaseModel

from pdf_generator import PDFRequest, Section, generate_pdf


OUTPUT_DIR = "generated_pdfs"
os.makedirs(OUTPUT_DIR, exist_ok=True)


app = FastAPI(
    title="SmartPdfAI – Proposal PDF Backend",
    description="Job post and project inputs to structured proposal PDF backend",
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


def build_proposal_pdf_request(data: JobProposalRequest) -> PDFRequest:
    intro = dedent(
        f"""
        Hi {data.client_name},

        Thank you for posting the "{data.project_title}" opportunity. After carefully reviewing your job post,
        I'd love to help you build a reliable and scalable solution that fits your workflow instead of adding extra complexity.
        """
    ).strip()

    understanding = dedent(
        f"""
        Based on your job description, you are looking for a developer who can:
        - Understand your business context, not just the tech stack,
        - Implement a clean and maintainable solution,
        - Communicate clearly and deliver on time.

        Below is a summary of how I understand your needs from the job post:

        <i>Job Post Summary:</i><br/>
        {data.job_post_text}
        """
    ).strip()

    solution = dedent(
        f"""
        My approach would be to design the system with a clear separation of concerns and predictable behavior.

        At a high level, I would:
        - Analyze the exact business rules and required user flows,
        - Design a modular backend architecture using: {data.tech_stack},
        - Implement robust error handling, logging, and configuration,
        - Make the system easy to extend later,
        - Provide concise documentation so your team can understand and maintain it.
        """
    ).strip()

    deliverables = dedent(
        """
        The main deliverables for this project would include:

        - Fully working backend for the requested features,
        - Clear API endpoints with example requests and responses,
        - Basic deployment and environment setup instructions,
        - Short walkthrough documentation,
        - Optional handover call to explain the system.
        """
    ).strip()

    timeline_budget = dedent(
        f"""
        Estimated timeline for this project: <b>{data.timeline}</b>.

        Proposed budget range: <b>{data.budget}</b>.

        These estimates are based on the information currently available. If we refine the scope together,
        I can adjust and finalize the estimate more precisely.
        """
    ).strip()

    why_me = dedent(
        f"""
        Why work with me:

        - I focus on building systems that are practical, maintainable, and predictable.
        - I value clear communication and quick feedback loops.
        - I document what I build so the project is not a black box.
        - I am comfortable owning both technical details and solution design.

        My value proposition for you:
        {data.value_points}
        """
    ).strip()

    closing = dedent(
        f"""
        If this approach sounds aligned with what you're looking for, I'd be happy to:
        - Clarify the requirements,
        - Review any existing code or architecture,
        - Suggest a step-by-step implementation plan.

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

    if data.extra_notes:
        sections.append(
            Section(
                heading="Additional Notes",
                body=data.extra_notes.strip(),
            )
        )

    return PDFRequest(
        title=f"{data.project_title} – Project Proposal",
        subtitle="Prepared based on your job post",
        client_name=data.client_name,
        sections=sections,
        footer=f"Prepared by {data.freelancer_name} – SmartPdfAI Proposal Engine",
    )


@app.post("/proposal-pdf")
async def create_proposal_pdf(request: JobProposalRequest):
    try:
        file_id = uuid4().hex
        filename = os.path.join(OUTPUT_DIR, f"proposal_{file_id}.pdf")

        pdf_data = build_proposal_pdf_request(request)
        generate_pdf(pdf_data, filename)

        return FileResponse(
            path=filename,
            media_type="application/pdf",
            filename="proposal.pdf",
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}")


@app.get("/")
async def root():
    return {"message": "SmartPdfAI Proposal Backend is running"}
