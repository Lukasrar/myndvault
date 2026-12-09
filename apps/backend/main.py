
from fastapi import FastAPI, UploadFile, File, HTTPException
from rag import create_rag_chain
from pydantic import BaseModel, Field
import shutil
import tempfile

from ingestion import ingest_pdf

app = FastAPI(
    title="MyndVault API"
)

chain = create_rag_chain()


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=200)

@app.post("/ask")
def get_answer(ask_request: AskRequest):
    result = chain.invoke({"question": ask_request.question})
    return {"answer": result}


@app.post("/add-document")
def add_document(files: list[UploadFile] = File(...)):

    if len(files) != 1:
        raise HTTPException(
            status_code=400,
            detail="Upload just one file at a time",
        )

    file = files[0]
    filename = file.filename or ""

    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid document")

    if not file.file.read(1):
        raise HTTPException(status_code=400, detail="The file is empty")

    file.file.seek(0)

    if file.file.read(5) != b"%PDF-":
        raise HTTPException(status_code=400, detail="Invalid document")

    file.file.seek(0)

    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf") as temp_pdf:
            shutil.copyfileobj(file.file, temp_pdf)
            temp_pdf.flush()
            chunks_count = ingest_pdf(temp_pdf.name)

        return {
            "message": "PDF processado",
            "filename": filename,
            "chunks": chunks_count,
        }
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc






