import importlib
import sys
from io import BytesIO
from types import ModuleType
from unittest.mock import Mock, call

import pytest
from fastapi import HTTPException, UploadFile
from sqlalchemy import create_engine
from sqlalchemy.orm import Session


@pytest.fixture
def api(monkeypatch):
    database_module = importlib.import_module("database")
    monkeypatch.setattr(database_module, "engine", create_engine("sqlite:///:memory:"))

    rag_module = ModuleType("rag")
    rag_module.create_rag_chain = Mock(return_value=Mock())
    monkeypatch.setitem(sys.modules, "rag", rag_module)
    return importlib.import_module("main")


def test_get_answer_saves_messages_in_one_conversation(api, monkeypatch):
    chain = Mock()
    chain.invoke.side_effect = ["Answer", "Second answer"]
    monkeypatch.setattr(api, "chain", chain)

    with Session(api.engine) as db:
        empty_chat = api.get_chat(db)
        assert empty_chat.conversation_id is None
        assert empty_chat.messages == []

        first_result = api.get_answer(
            db,
            api.AskRequest(question="What is in my resume?"),
        )
        second_result = api.get_answer(
            db,
            api.AskRequest(question="What else is in my resume?"),
        )

        chat = api.get_chat(db)
        assert chat.conversation_id is not None
        assert [
            (message.role, message.content)
            for message in chat.messages
        ] == [
            ("user", "What is in my resume?"),
            ("assistant", "Answer"),
            ("user", "What else is in my resume?"),
            ("assistant", "Second answer"),
        ]

    assert first_result == {"answer": "Answer"}
    assert second_result == {"answer": "Second answer"}
    chain.invoke.assert_has_calls(
        [
            call({"question": "What is in my resume?"}),
            call({"question": "What else is in my resume?"}),
        ]
    )


def make_upload(filename="resume.pdf", content=b"%PDF-1.7\ncontent"):
    return UploadFile(filename=filename, file=BytesIO(content))


@pytest.mark.parametrize("file_count", [0, 2])
def test_add_document_rejects_any_count_other_than_one(api, file_count):
    files = [make_upload() for _ in range(file_count)]

    with pytest.raises(HTTPException) as exc_info:
        api.add_document(files)

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Upload just one file at a time"


@pytest.mark.parametrize(
    ("filename", "content", "detail"),
    [
        ("resume.txt", b"%PDF-1.7\ncontent", "Invalid document"),
        ("resume.pdf", b"", "The file is empty"),
        ("resume.pdf", b"not a pdf", "Invalid document"),
    ],
)
def test_add_document_rejects_invalid_pdf_uploads(api, filename, content, detail):
    with pytest.raises(HTTPException) as exc_info:
        api.add_document([make_upload(filename, content)])

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == detail


def test_add_document_ingests_pdf_and_returns_chunk_count(api, monkeypatch):
    upload = make_upload()
    ingest_pdf = Mock(return_value=3)
    monkeypatch.setattr(api, "ingest_pdf", ingest_pdf)
    ingested_file = {}

    def record_ingested_file(path):
        with open(path, "rb") as pdf_file:
            ingested_file["content"] = pdf_file.read()
        return 3

    ingest_pdf.side_effect = record_ingested_file

    result = api.add_document([upload])

    assert result == {
        "message": "PDF processado",
        "filename": "resume.pdf",
        "chunks": 3,
    }
    assert ingested_file["content"] == b"%PDF-1.7\ncontent"
    ingest_pdf.assert_called_once()


def test_add_document_maps_ingestion_value_error_to_unprocessable_entity(
    api,
    monkeypatch,
):
    monkeypatch.setattr(
        api,
        "ingest_pdf",
        Mock(side_effect=ValueError("There's no content to be extracted.")),
    )

    with pytest.raises(HTTPException) as exc_info:
        api.add_document([make_upload()])

    assert exc_info.value.status_code == 422
    assert exc_info.value.detail == "There's no content to be extracted."
