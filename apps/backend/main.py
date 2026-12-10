
from datetime import datetime
from typing import Annotated

from fastapi import FastAPI, UploadFile, File, HTTPException, Depends
from models.models import Conversation, Message
from rag import create_rag_chain
from pydantic import BaseModel, ConfigDict, Field
import shutil
import tempfile
from database import Base, SessionLocal, engine
from sqlalchemy.orm import Session


from ingestion import ingest_pdf

app = FastAPI(
    title="MyndVault API"
)

Base.metadata.create_all(bind=engine)

chain = create_rag_chain()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


db_deps = Annotated[Session, Depends(get_db)]


class AskRequest(BaseModel):
    question: str = Field(min_length=2, max_length=200)


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    role: str
    content: str
    created_at: datetime


class ChatResponse(BaseModel):
    conversation_id: int | None
    messages: list[MessageResponse]


@app.post("/ask")
def get_answer(db: db_deps, ask_request: AskRequest):
    conversation = db.query(Conversation).order_by(Conversation.id).first()
    if conversation is None:
        conversation = Conversation()
        db.add(conversation)

    result = chain.invoke({"question": ask_request.question})

    db.add_all(
        [
            Message(
                conversation=conversation,
                role="user",
                content=ask_request.question,
            ),
            Message(
                conversation=conversation,
                role="assistant",
                content=result,
            ),
        ]
    )
    db.commit()

    return {"answer": result}


@app.get("/chat", response_model=ChatResponse)
def get_chat(db: db_deps):
    conversation = db.query(Conversation).order_by(Conversation.id).first()
    if conversation is None:
        return ChatResponse(conversation_id=None, messages=[])

    return ChatResponse(
        conversation_id=conversation.id,
        messages=conversation.messages,
    )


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






