
import os
import hashlib

from dotenv import load_dotenv
from langchain_unstructured import UnstructuredLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

load_dotenv()

COLLECTION_NAME = "myndvault_documents"
PERSIST_DIRECTORY = "./chroma_db"
SOURCE = "resume.pdf"


def generate_chunk_id(content: str, index: int) -> str:
    """Generate a deterministic ID for each chunk."""
    raw = f"{SOURCE}:{index}:{content}"
    return hashlib.sha256(raw.encode()).hexdigest()


if __name__ == "__main__":
    print("Starting ingestion...")

    # 1. Load document
    loader = UnstructuredLoader(
        file_path=SOURCE,
        chunking_strategy="basic",
        max_characters=1_000_000,
    )

    documents = loader.load()

    print(f"Loaded {len(documents)} document elements")

    # 2. Split documents
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=900,
        chunk_overlap=120,
        separators=["\n\n", "\n", ". ", " ", ""],
        add_start_index=True,
    )

    chunks = text_splitter.split_documents(documents)

    # 3. Enrich metadata
    for index, chunk in enumerate(chunks):
        chunk.metadata.update({
            "source": SOURCE,
            "document_type": "resume",
            "chunk_index": index,
        })

    print(f"Generated {len(chunks)} chunks")

    # 4. Initialize embeddings
    embeddings = OllamaEmbeddings(
        model=os.getenv("OLLAMA_EMBEDDING_MODEL", "nomic-embed-text"),
        base_url=os.getenv(
            "OLLAMA_BASE_URL",
            "http://localhost:11434",
        ),
    )

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        embedding_function=embeddings,
    )

    vector_store.delete_collection()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        embedding_function=embeddings,
    )

    # 6. Store chunks
    ids = [
        generate_chunk_id(chunk.page_content, index)
        for index, chunk in enumerate(chunks)
    ]

    vector_store.add_documents(
        documents=chunks,
        ids=ids,
    )

    print(f"Stored {len(chunks)} chunks")
    print("Ingestion completed!")
