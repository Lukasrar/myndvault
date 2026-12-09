import hashlib
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import ingestion


def test_pdf_has_text_returns_true_when_any_page_contains_text(tmp_path, monkeypatch):
    pdf_path = tmp_path / "document.pdf"
    pdf_path.write_bytes(b"not parsed by the mocked reader")
    pdf_reader = Mock()
    pdf_reader.return_value.pages = [
        Mock(extract_text=Mock(return_value=" \n")),
        Mock(extract_text=Mock(return_value="Resume content")),
    ]
    monkeypatch.setattr(ingestion, "PdfReader", pdf_reader)

    assert ingestion.pdf_has_text(str(pdf_path)) is True


def test_pdf_has_text_returns_false_when_pages_contain_no_text(
    tmp_path,
    monkeypatch,
):
    pdf_path = tmp_path / "document.pdf"
    pdf_path.write_bytes(b"not parsed by the mocked reader")
    pdf_reader = Mock()
    pdf_reader.return_value.pages = [
        Mock(extract_text=Mock(return_value=None)),
        Mock(extract_text=Mock(return_value=" \n")),
    ]
    monkeypatch.setattr(ingestion, "PdfReader", pdf_reader)

    assert ingestion.pdf_has_text(str(pdf_path)) is False


def test_generate_chunk_id_is_deterministic_and_changes_with_content_or_index():
    first_id = ingestion.generate_chunk_id("chunk content", 0)

    assert first_id == ingestion.generate_chunk_id("chunk content", 0)
    assert len(first_id) == hashlib.sha256().digest_size * 2
    assert first_id != ingestion.generate_chunk_id("other content", 0)
    assert first_id != ingestion.generate_chunk_id("chunk content", 1)


def test_ingest_pdf_stores_chunks_with_metadata_and_deterministic_ids(
    monkeypatch,
):
    chunks = [
        SimpleNamespace(page_content="first chunk", metadata={}),
        SimpleNamespace(page_content="second chunk", metadata={}),
    ]
    existing_store = Mock()
    new_store = Mock()
    loader_class = Mock()
    loader_class.return_value.load.return_value = chunks
    splitter_class = Mock()
    splitter_class.return_value.split_documents.return_value = chunks
    embeddings_class = Mock()
    chroma_class = Mock(side_effect=[existing_store, new_store])

    monkeypatch.setattr(ingestion, "pdf_has_text", Mock(return_value=True))
    monkeypatch.setattr(ingestion, "UnstructuredLoader", loader_class)
    monkeypatch.setattr(
        ingestion,
        "RecursiveCharacterTextSplitter",
        splitter_class,
    )
    monkeypatch.setattr(ingestion, "OllamaEmbeddings", embeddings_class)
    monkeypatch.setattr(ingestion, "Chroma", chroma_class)
    monkeypatch.setenv("OLLAMA_EMBEDDING_MODEL", "test-embedding-model")
    monkeypatch.setenv("OLLAMA_BASE_URL", "http://ollama.test")

    result = ingestion.ingest_pdf("resume.pdf")

    assert result == 2
    loader_class.assert_called_once_with(
        file_path="resume.pdf",
        chunking_strategy="basic",
        max_characters=1_000_000,
    )
    splitter_class.assert_called_once_with(
        chunk_size=900,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True,
    )
    embeddings_class.assert_called_once_with(
        model="test-embedding-model",
        base_url="http://ollama.test",
    )

    for index, chunk in enumerate(chunks):
        assert chunk.metadata == {
            "source": ingestion.SOURCE,
            "document_type": "resume",
            "chunk_index": index,
        }

    existing_store.delete_collection.assert_called_once_with()
    assert chroma_class.call_count == 2
    added_documents = new_store.add_documents.call_args.kwargs
    assert added_documents["documents"] == chunks
    assert added_documents["ids"] == [
        ingestion.generate_chunk_id(chunk.page_content, index)
        for index, chunk in enumerate(chunks)
    ]


def test_ingest_pdf_rejects_pdf_without_text_before_loading_or_storing(
    monkeypatch,
):
    loader_class = Mock()
    embeddings_class = Mock()
    chroma_class = Mock()
    monkeypatch.setattr(ingestion, "pdf_has_text", Mock(return_value=False))
    monkeypatch.setattr(ingestion, "UnstructuredLoader", loader_class)
    monkeypatch.setattr(ingestion, "OllamaEmbeddings", embeddings_class)
    monkeypatch.setattr(ingestion, "Chroma", chroma_class)

    with pytest.raises(
        ValueError,
        match="There's no content to be extracted.",
    ):
        ingestion.ingest_pdf("empty.pdf")

    loader_class.return_value.load.assert_not_called()
    embeddings_class.assert_not_called()
    chroma_class.assert_not_called()
