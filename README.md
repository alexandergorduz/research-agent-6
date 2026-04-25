# Multi-Agent Research System

A CLI application built with **LangChain** and **LangGraph**. A supervisor agent coordinates specialized agents (planning, research, critique) and can save the final report as Markdown. Before a report is saved, **Human-in-the-Loop** approval is required: you can approve, edit, or reject the `write_report` action.

## Features

- **Supervisor orchestration** via tools: `plan`, `research`, `critique`, `write_report`.
- **Research capabilities**: web search (DuckDuckGo), URL content extraction (trafilatura), and local knowledge base search.
- **RAG pipeline**: PDFs from `data/` are indexed into FAISS; retrieval uses a hybrid **semantic + BM25** strategy, then **cross-encoder reranking** (`BAAI/bge-reranker-base` via Hugging Face).
- **Report output** is saved to `output/` after your approval (or with your edits/rejection reason).

## Requirements

- Python **3.10+** (3.11 recommended).
- **OpenAI API key** and access to your selected chat and embedding models.
- On first run, the reranker model is downloaded from Hugging Face (internet connection and disk space required).

## Quick Start

### 1. Clone and create a virtual environment

```powershell
cd research-agent-6
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure environment variables

Copy the example file and fill in values:

```powershell
copy .env.example .env
```

In `.env`:

| Variable | Description |
|----------|-------------|
| `OPENAI_API_KEY` | Your OpenAI API key |
| `REGULAR_MODEL_NAME` | Chat model for agents (e.g. `gpt-4o-mini`) |
| `EMBEDDING_MODEL_NAME` | Embedding model (e.g. `text-embedding-3-small`) |

### 3. Prepare data and build the index

1. Put PDF files into **`data/`** (subdirectories are scanned recursively).
2. Build the FAISS index and `chunks.json`:

```powershell
python ingest.py
```

This creates:

- `data/index/` - FAISS vector index;
- `data/chunks/chunks.json` - chunk store used by BM25 retrieval.

> If `ingest.py` has not been run successfully, importing tools that initialize the retriever may fail because the index does not exist yet.

### 4. Start the chat CLI

```powershell
python app.py
```

- Enter a **thread ID** (any string to isolate conversation state within the current process session).
- Ask in Ukrainian or English; type `exit`, `quit`, or `bye` to stop.

When the supervisor calls **`write_report`**, execution pauses and asks for: **approve** / **edit** (with feedback) / **reject** (with a reason).

## Project Structure

| Path | Description |
|------|-------------|
| `app.py` | Entry point: input loop, streamed responses, HITL flow for `write_report` |
| `config.py` | Settings from `.env` and runtime constants (chunks, top-k, directories) |
| `ingest.py` | PDF loading -> splitting -> FAISS + `chunks.json` generation |
| `utils/retriever.py` | Ensemble retriever + reranking pipeline |
| `agents/supervisor/` | Supervisor setup and tool wrappers around sub-agents |
| `agents/planner_agent/`, `research_agent/`, `critic_agent/` | Specialized sub-agents |
| `agents/common/tools.py` | `web_search`, `read_url`, `knowledge_search` tools |
| `tests/` | Test suite (`pytest` + `deepeval`) |
| `tests/test_planner.py`, `test_researcher.py`, `test_critic.py` | Quality checks for planner, researcher, and critic |
| `tests/test_tools.py` | Tool-usage correctness checks |
| `tests/test_e2e.py` | End-to-end checks using `tests/golden_dataset.json` |
| `data/` | Input PDFs |
| `output/` | Saved reports (`.md`) |

## Tuning Without Code Changes

You can adjust core behavior in `config.py`, including: `CHUNK_SIZE`, `CHUNK_OVERLAP`, `RETRIEVAL_TOP_K`, `RERANK_TOP_N`, `MAX_SEARCH_RESULTS`, and `RECURSION_LIMIT` (LangGraph step limit).

## Testing

This project includes a `pytest` + `deepeval` test suite:

- `tests/test_planner.py` - planner quality checks with deepeval metrics.
- `tests/test_researcher.py` - researcher output quality checks with deepeval metrics.
- `tests/test_critic.py` - critic behavior checks with deepeval metrics.
- `tests/test_tools.py` - tool-usage correctness for planner/researcher/supervisor tools.
- `tests/test_e2e.py` - end-to-end flow on `tests/golden_dataset.json`.

Run all tests:

```powershell
deepeval test run tests
```

Run a specific test file:

```powershell
deepeval test run tests/test_e2e.py
```

> Note: tests use LLM-based evaluation (`deepeval`) and your configured model from `.env`, so make sure `OPENAI_API_KEY` and model variables are set before running tests.

## License and Dependencies

Dependencies are listed in `requirements.txt`. No explicit project license file is currently included; add one if needed.
