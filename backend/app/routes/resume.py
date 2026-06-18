"""
Lets users upload a resume as a PDF instead of pasting plain text.
Makes the demo feel more like a real product.
"""
from fastapi import APIRouter, UploadFile, HTTPException
from pypdf import PdfReader
import io

router = APIRouter(prefix="/api/resume", tags=["resume"])


@router.post("/extract-text")
async def extract_resume_text(file: UploadFile):
    if file.content_type != "application/pdf":
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    contents = await file.read()
    try:
        reader = PdfReader(io.BytesIO(contents))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this PDF. Try pasting the text instead.")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No extractable text found — the PDF may be a scanned image.")

    return {"text": text}
