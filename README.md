# SmartPdfAI

SmartPdfAI is a FastAPI-based proposal PDF generator that creates professional project proposal PDFs from job post details and freelancer inputs.

The system receives structured project information such as client name, project title, job post text, freelancer name, budget, timeline, tech stack, and value points. It then generates a clean PDF proposal using ReportLab.

## Features

- FastAPI-based REST API
- Proposal PDF generation endpoint
- Structured request validation with Pydantic
- Dynamic proposal sections
- Client-specific PDF output
- Timeline and budget section
- Optional extra notes section
- Automatic PDF file generation
- Downloadable PDF response
- ReportLab-based PDF formatting

## Tech Stack

- Python
- FastAPI
- Pydantic
- ReportLab
- Uvicorn

## Project Structure

SmartPdfAI/
- main.py
- pdf_generator.py
- requirements.txt
- .gitignore
- README.md

## API Endpoint

POST /proposal-pdf

This endpoint accepts project and proposal details, generates a professional PDF file, and returns it as a downloadable response.

## Root Endpoint

GET /

Returns a simple status message confirming that the backend is running.
