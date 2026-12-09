# MyndVault RAG Local MVP

MyndVault is a local personal assistant that uses RAG (Retrieval-Augmented Generation) to answer questions about personal documents. In this MVP, the project indexes a PDF resume and retrieves relevant information before generating an answer with a language model running through Ollama.

The application flow is:

1. `ingestion.py` extracts text from `resume.pdf`.
2. The text is split into smaller chunks with LangChain.
3. Ollama converts the chunks into embeddings.
4. The embeddings are stored locally in ChromaDB under `chroma_db/`.
5. `main.py` retrieves the most relevant chunks for a question.
6. An Ollama model generates the answer using the retrieved context and the prompt from `prompts/personal_assistant.py`.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) for environment and dependency management
- [Ollama](https://ollama.com/) installed and running
- Ollama models for embeddings and inference
- A PDF named `resume.pdf` in the project root
- An operating system compatible with the packages used by the project

The main Python packages declared in `pyproject.toml` are:

- `langchain`
- `langchain-chroma`
- `langchain-ollama`
- `langchain-text-splitters`
- `langchain-unstructured`
- `python-dotenv`
- `unstructured[pdf]`
- `black`
- `isort`

Transitive and reproducible dependencies are recorded in `uv.lock`.

## Installation

Clone the repository and enter the project directory:

```bash
git clone <REPOSITORY_URL>
cd myndvault-rag-local-mvp
```

Install uv if it is not already available:

```bash
# macOS or Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Create the virtual environment and install dependencies:

```bash
uv sync
```

Install and start Ollama. The models configured for the project are:

```bash
ollama pull bge-m3
ollama pull qwen3:4b
ollama serve
```

To use different models, configure them in the `.env` file.

## Configuration

Create a `.env` file in the project root or update the existing file:

```dotenv
OLLAMA_EMBEDDING_MODEL=bge-m3
OLLAMA_LLM_RETRIEVE_MODEL=qwen3:4b
OLLAMA_BASE_URL=http://localhost:11434

# Optional: LangSmith configuration
LANGSMITH_TRACING=false
LANGSMITH_API_KEY=
LANGSMITH_PROJECT=MyndVault
```

Available variables:

- `OLLAMA_EMBEDDING_MODEL`: model used to generate embeddings.
- `OLLAMA_LLM_RETRIEVE_MODEL`: model used to generate answers.
- `OLLAMA_BASE_URL`: Ollama API address.
- `LANGSMITH_TRACING`: enables or disables LangSmith tracing.
- `LANGSMITH_API_KEY`: optional LangSmith API key.
- `LANGSMITH_PROJECT`: LangSmith project name.

The Ollama variables are not required for the default models because the code provides fallback values.

## Add Documents

The ingestion script is configured to read `resume.pdf` in the project root:

```text
myndvault-rag-local-mvp/
├── resume.pdf
├── ingestion.py
├── main.py
└── prompts/
    └── personal_assistant.py
```

Replace `resume.pdf` with the resume or document you want to index.

## Scripts

### Ingest the document

Run ingestion to process the PDF and create or update the local ChromaDB database:

```bash
uv run python ingestion.py
```

The script removes the existing `myndvault_documents` collection and recreates it with the new chunks. The local database is stored in `chroma_db/` and should not be committed.

### Run a query

Run the MVP with the query defined in `main.py`:

```bash
uv run python main.py
```

To change the question, update the `query` variable in `main.py`:

```python
query = "Your question here"
```

To test only the retrieved documents, use the debug block commented out at the end of `main.py`.

### Run unit tests

Run the unit tests with pytest:

```bash
uv run pytest
```

### Format the code

The formatters declared as dependencies can be run separately:

```bash
uv run black .
uv run isort .
```

### Check the syntax

Use Python's compiler to validate all Python files:

```bash
uv run python -m compileall -q main.py ingestion.py prompts
```

## Project Structure

```text
.
├── ingestion.py                 # PDF extraction, splitting, and indexing
├── main.py                      # RAG chain setup and query
├── prompts/
│   └── personal_assistant.py    # Identity and response prompt
├── chroma_db/                   # Local vector database created by ingestion
├── resume.pdf                   # Document used by the MVP
├── pyproject.toml               # Dependencies and Python version
├── uv.lock                      # Dependency lock file
├── .env                         # Local configuration
└── README.md
```

## Notes

- Ollama must be available at `OLLAMA_BASE_URL`.
- The local vector collection is persisted in `chroma_db/`.
- Run `ingestion.py` again whenever the PDF is changed or replaced.
- The project keeps the local database out of Git; `chroma_db/` is listed in `.gitignore`.
