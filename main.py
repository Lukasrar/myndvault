
from fastapi import FastAPI
from rag import create_rag_chain
from pydantic import BaseModel, Field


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

