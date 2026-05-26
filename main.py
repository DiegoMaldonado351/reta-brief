"""
FastAPI backend — POST /briefs/generate

Start with:
    uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from reta.extractor import extract_brief
from reta.models import Brief
from reta.prompts import PROMPT_VERSION
from reta.storage import save_brief

app = FastAPI(title="RETA Brief API", version="1.0.0")


class GenerateRequest(BaseModel):
    transcript: str


class GenerateResponse(BaseModel):
    brief: Brief
    brief_id: str | None = None
    prompt_version: str


@app.post("/briefs/generate", response_model=GenerateResponse)
def generate_brief(request: GenerateRequest) -> GenerateResponse:
    if not request.transcript.strip():
        raise HTTPException(status_code=422, detail="transcript must not be empty")

    brief = extract_brief(request.transcript)
    brief_id = save_brief(request.transcript, brief, PROMPT_VERSION)

    return GenerateResponse(
        brief=brief,
        brief_id=brief_id,
        prompt_version=PROMPT_VERSION,
    )
