# MyndVault RAG Local MVP

MyndVault is a local personal assistant that uses RAG (Retrieval-Augmented Generation) to answer questions about personal documents. The FastAPI backend indexes PDF documents and retrieves relevant information before generating an answer with a language model running through Ollama. A Vue 3 frontend starter is included.

The application flow is:

1. `apps/backend/ingestion.py` extracts text from `apps/backend/resume.pdf`.
2. The text is split into smaller chunks with LangChain.
3. Ollama converts the chunks into embeddings.
4. The embeddings are stored locally in ChromaDB under `apps/backend/chroma_db/`.
5. `apps/backend/main.py` retrieves the most relevant chunks for a question.
6. An Ollama model generates the answer using the retrieved context and the prompt from `apps/backend/prompts/personal_assistant.py`.

## Requirements

- Python 3.11 or newer
- [uv](https://docs.astral.sh/uv/) for environment and dependency management
- [Ollama](https://ollama.com/) installed and running
- Ollama models for embeddings and inference
- A PDF named `resume.pdf` in `apps/backend/`
- Node.js 22.12 or newer and npm for the frontend
- An operating system compatible with the packages used by the project

The main Python packages declared in `apps/backend/pyproject.toml` are:

- `langchain`
- `langchain-chroma`
- `langchain-ollama`
- `langchain-text-splitters`
- `langchain-unstructured`
- `python-dotenv`
- `unstructured[pdf]`
- `black`
- `isort`

Transitive and reproducible dependencies are recorded in `apps/backend/uv.lock`.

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

Install and sync the backend and frontend dependencies from the repository root:

```bash
npm run sync
```

This creates/updates the backend virtual environment from `apps/backend/pyproject.toml` and installs frontend dependencies from its lockfile. Packages installed manually into the virtual environment but not declared by the project may be removed by the sync.

Install and start Ollama. The recommended models are:

```bash
ollama pull bge-m3
ollama pull qwen3:4b
ollama serve
```

To use different models, configure them in `apps/backend/.env`.

Install the frontend dependencies:

```bash
npm --prefix apps/frontend install
```

## Configuration

Create `apps/backend/.env` or update the existing file:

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

The backend provides fallback model names, but set `OLLAMA_EMBEDDING_MODEL` to the same model when ingesting documents and answering questions. The ingestion script and RAG chain currently have different embedding-model fallbacks, so using the `.env` configuration above avoids indexing and querying with different models.

## Add Documents

The ingestion script is configured to read `resume.pdf` from `apps/backend/`:

```text
myndvault-rag-local-mvp/
└── apps/
    └── backend/
        ├── resume.pdf
        ├── ingestion.py
        ├── main.py
        └── prompts/
            └── personal_assistant.py
```

The command-line ingestion script reads `resume.pdf` from `apps/backend/`. Replace that file with the PDF you want to index before running the script.

You can also upload a PDF through the API's `POST /add-document` endpoint. It accepts one PDF per request and re-indexes the local collection. Open `http://127.0.0.1:8000/docs` to upload a file interactively.

## Scripts

### Ingest the document

Run ingestion from the repository root to process the PDF and create or update the local ChromaDB database:

```bash
uv run --directory apps/backend --project . python ingestion.py
```

The script removes the existing `myndvault_documents` collection and recreates it with the new chunks. The local database is stored in `apps/backend/chroma_db/` and should not be committed.

### Run the backend API

Start the API from the repository root:

```bash
npm run dev
```

This runs the backend API. To start only the frontend, run `npm run dev:frontend` from the repository root.

Open `http://127.0.0.1:8000/docs` to inspect and call the API. `POST /add-document` indexes an uploaded PDF, and `POST /ask` answers a question using the indexed collection. Both endpoints require Ollama; `/ask` also requires an indexed document collection.

Press `Ctrl+C` in the terminal to stop the server.

### Run unit tests

Run the unit tests with pytest:

```bash
uv run --directory apps/backend --project . python -m pytest
```

### Format the code

The formatters declared as dependencies can be run separately:

```bash
uv run --directory apps/backend --project . python -m black .
uv run --directory apps/backend --project . python -m isort .
```

### Check the syntax

Use Python's compiler to validate all Python files:

```bash
uv run --directory apps/backend --project . python -m compileall -q main.py ingestion.py rag.py prompts
```

### Run the frontend

Start the Vue 3 development server from the repository root:

```bash
npm run dev:frontend
```

Create a production build with:

```bash
npm run build:frontend
```

The frontend uses Vite, Vue 3, and PrimeVue with the Aura theme. It is currently a starter page and is not yet connected to the backend API.

## Project Structure

```text
.
├── apps/
│   ├── backend/                 # Python RAG backend
│   │   ├── ingestion.py
│   │   ├── main.py
│   │   ├── rag.py
│   │   ├── prompts/
│   │   ├── tests/
│   │   ├── resume.pdf
│   │   ├── pyproject.toml
│   │   └── uv.lock
│   └── frontend/                # Vue 3 + PrimeVue frontend
│       ├── src/
│       ├── package.json
│       └── package-lock.json
├── package.json                # Monorepo development scripts
└── README.md
```

## Notes

- Ollama must be available at `OLLAMA_BASE_URL`.
- The local vector collection is persisted in `apps/backend/chroma_db/`.
- Run `ingestion.py` again whenever `apps/backend/resume.pdf` is changed or replaced. PDFs uploaded with `POST /add-document` are indexed immediately.
- The project keeps the local database out of Git; `chroma_db/` is listed in the root `.gitignore`.
