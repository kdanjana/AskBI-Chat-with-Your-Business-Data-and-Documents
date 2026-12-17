# AskBI — Chat with Your Business Data and Documents

AskBI is a Business Intelligence chatbot. Ask a question in plain English and a multi-agent pipeline decides where to look: a **live PostgreSQL database**, your **uploaded documents** (PDF/DOCX), or **both**. It then writes a single answer and tells you which source it came from.

> "Who are our top 5 customers by revenue?" → answered from the database
> "What is agentic AI?" → answered from an uploaded knowledge base
> "Which products sell best, and what does our documentation say about automation?" → answered from both

## How it works

```
                     ┌──────────────┐
   Question ───────► │  Supervisor  │── OUT_OF_SCOPE ──► polite refusal
                     └──────┬───────┘
                            │ DATABASE / DOCUMENTS / BOTH
                            ▼
                     ┌──────────────┐     text-to-SQL (GPT-4o)
                     │  SQL Agent   │───► PostgreSQL (customers, products,
                     └──────┬───────┘                 orders, order_items)
                            ▼
                     ┌──────────────┐     semantic search
                     │  Doc Agent   │───► ChromaDB (document chunks)
                     └──────┬───────┘
                            ▼
                     ┌──────────────┐
                     │    Writer    │───► Final answer with sources
                     └──────────────┘
```

| Stage | What it does |
|-------|--------------|
| **Supervisor** | An LLM router that classifies each question as `DATABASE`, `DOCUMENTS`, `BOTH` or `OUT_OF_SCOPE`. |
| **SQL Agent** | Reads the table schema, generates a `SELECT` query with GPT-4o, checks it, runs it, and returns up to 50 rows. |
| **Doc Agent** | Embeds the question and retrieves the 5 most similar document chunks from ChromaDB. |
| **Writer** | Combines the results into one clear answer and states whether it came from the database, documents, or both. |

The pipeline is built with **LangGraph**, so each stage is a node in a state graph.

### Document ingestion

1. Upload a PDF or DOCX.
2. Text is extracted with `pypdf` / `python-docx`.
3. Text is split into 512-character chunks with 64 characters of overlap.
4. Chunks are embedded with OpenAI `text-embedding-ada-002` and stored in a local ChromaDB collection (cosine similarity).

## Tech stack

- **Backend:** Python 3.11, Django 5.2, Django REST Framework
- **Agents / LLM:** LangGraph, LangChain, OpenAI GPT-4o
- **Vector store:** ChromaDB (persistent, local)
- **Database:** PostgreSQL 16 (via the `pgvector/pgvector` image) + SQLAlchemy for agent queries
- **Frontend:** Django templates + Tailwind CSS
- **Infra:** Docker & Docker Compose

## Getting started

### Prerequisites

- Docker and Docker Compose
- An [OpenAI API key](https://platform.openai.com/api-keys)

### 1. Clone the repo

```bash
git clone https://github.com/<your-username>/askbi.git
cd askbi
```

### 2. Configure environment variables

Create `.env` (local runs) and `.env.docker` (Docker runs) in the project root:

```env
DB_NAME=bi_assistant
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=db            # use "localhost" for .env, "db" for .env.docker
DB_PORT=5432
OPENAI_API_KEY=sk-...
```

Make sure `DB_USER`, `DB_PASSWORD` and `DB_NAME` match `POSTGRES_USER`, `POSTGRES_PASSWORD` and `POSTGRES_DB` in `docker-compose.yml`.

### 3. Start the app

```bash
docker-compose up --build
```

### 4. Set up the database and demo data

In a second terminal:

```bash
docker-compose exec web python manage.py migrate
docker-compose exec web python seed_data.py
```

`seed_data.py` creates the demo e-commerce tables (`customers`, `products`, `orders`, `order_items`) and fills them with sample data. **It drops those four tables first**, so don't run it against real data.

### 5. Open it

- Chat UI: http://localhost:8000/
- Document manager: http://localhost:8000/documents/

Upload a PDF or DOCX, then start asking questions.

## API

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/research/` | Ask a question. Body: `{"question": "..."}` |
| `GET`  | `/api/research/<job_id>/` | Fetch a past question, its answer and duration |
| `POST` | `/api/documents/upload/` | Upload a PDF/DOCX (multipart, field `file`) |
| `GET`  | `/api/documents/` | List uploaded documents and their status |
| `POST` | `/api/documents/search/` | Raw semantic search. Body: `{"query": "..."}` |

Example:

```bash
curl -X POST http://localhost:8000/api/research/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Who are our top 5 customers by revenue?"}'
```

## Project structure

```
├── agents/        # LangGraph pipeline (graph.py) and text-to-SQL agent (sql_agent.py)
├── documents/     # Upload, text extraction, chunking, ChromaDB storage and search
├── research/      # Question API and ResearchJob tracking
├── users/         # Reserved for authentication (not implemented yet)
├── core/          # Django settings, URLs, Celery config
├── templates/     # Chat UI
├── seed_data.py   # Demo e-commerce data
└── docker-compose.yml
```

## Testing

The `test_*.py` files in the root are manual scripts that run sample questions through the supervisor, SQL agent and full pipeline:

```bash
docker-compose exec web python test_pipeline.py
```

## Known limitations and roadmap

This is a development-stage project. Before deploying it anywhere public:

- [ ] **Add authentication.** The API is currently open and CSRF-exempt.
- [ ] **Use a read-only database user** for the SQL agent. The keyword-based query filter is a safeguard, not a guarantee.
- [ ] Move `SECRET_KEY`, `DEBUG` and `ALLOWED_HOSTS` to environment variables.
- [ ] Remove the leftover `pgvector` import in `documents/models.py` (or add `pgvector` to `requirements.txt`).
- [ ] Run embedding in the background with Celery + Redis (scaffolded but disabled).
- [ ] Skip the SQL agent when the supervisor routes to documents only.
- [ ] Replace the manual test scripts with real automated tests.
- [ ] Add source citations and conversation memory.

## License

Add a license of your choice (for example, [MIT](https://choosealicense.com/licenses/mit/)).
