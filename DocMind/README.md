# DOCMIND

DocMind is a local question-answering app for your PDFs, Word documents, text files, and Markdown files. It indexes documents on your computer, finds relevant passages, and uses a local Ollama model to write answers with source filenames. It does not use cloud APIs.

## What each step does

- **Ingest:** Reads documents from `data/docs`, cleans the text, splits it into overlapping chunks, and stores each chunk in Solr and ChromaDB.
- **Retrieve:** Searches for useful chunks using Solr keyword search and dense-vector similarity, then combines the rankings.
- **Generate:** Sends the question and retrieved passages to Ollama. The prompt asks the model to use only those passages and cite filenames.
- **Serve:** The FastAPI service provides ingestion, question-answering, and health endpoints.
- **Show:** The Streamlit app provides a chat page and a document upload page.

## Tech stack

- Python 3.11
- Apache Solr 9.x for BM25 and dense-vector KNN retrieval
- ChromaDB for a persistent local vector copy
- Ollama with `llama3.2` and `nomic-embed-text` (768 dimensions)
- FastAPI and Streamlit

## Folder structure

```text
DocMind/
├── ingest/
│   ├── extract.py
│   ├── transform.py
│   ├── load.py
│   └── test_ingest.py
├── retrieval/
│   ├── keyword_search.py
│   ├── vector_search.py
│   ├── hybrid.py
│   └── test_retrieval.py
├── generation/
│   ├── prompt.py
│   ├── llm.py
│   └── test_generation.py
├── api/
│   └── main.py
├── pages/
│   ├── 1_Ask_Documents.py
│   └── 2_Upload_Documents.py
├── utils/
│   ├── config.py
│   └── health_check.py
├── sql/
│   └── solr_schema.json
├── .streamlit/
│   └── config.toml
├── data/docs/
│   └── .gitkeep
├── cache/
├── .env.example
├── .gitignore
├── app.py
├── requirements.txt
└── README.md
```

## How retrieval works

The question is searched in two ways. Solr BM25 finds chunks that contain matching words. The local embedding model turns the question into a 768-dimensional vector, and Solr KNN finds chunks with similar meaning. Reciprocal rank fusion combines both result lists, removes duplicate chunks, and returns the five highest-ranked passages with filenames and scores. ChromaDB keeps a persistent local copy of chunk vectors.

## Features

- Reads PDF, DOCX, TXT, and Markdown files.
- Splits cleaned text into about 500-word chunks with a 50-word overlap.
- Uses local Ollama models for embeddings and answer generation.
- Stores document chunks in Solr and ChromaDB.
- Supports repeatable ingestion: re-indexing a file replaces its old chunks.
- Shows the source filenames used to answer a question.
- Includes optional streamed answers in the API and chat page.
- Keeps local settings in `.env` and ignores local indexes and secrets in Git.

## Windows setup

1. Install Python 3.11 and Git.
2. Install [Ollama](https://ollama.com/download) and open a new PowerShell window.
3. Download the two local models:

   ```powershell
   ollama pull llama3.2
   ollama pull nomic-embed-text
   ```

4. Download and extract Apache Solr 9.x. From the extracted Solr folder, start it and create the DocMind core:

   ```powershell
   .\bin\solr.cmd start
   .\bin\solr.cmd create -c docmind
   ```

   Leave Solr running. On first ingestion, DocMind creates the fields in that core from `sql/solr_schema.json`. The vector field must have 768 dimensions.

5. Open a PowerShell window in the `DocMind` folder. Create and activate a virtual environment, then copy the sample settings:

   ```powershell
   py -3.11 -m venv .venv
   .\.venv\Scripts\Activate.ps1
   Copy-Item .env.example .env
   ```

   Change values in `.env` if your local service addresses or paths differ.

6. Install the pinned Python packages:

   ```powershell
   pip install -r requirements.txt
   ```

7. Start the API in one PowerShell window:

   ```powershell
   python -m uvicorn api.main:app --reload
   ```

8. Start the Streamlit app in another PowerShell window with the same virtual environment active:

   ```powershell
   streamlit run app.py
   ```

9. Add files through the Upload Documents page or place them in `data/docs`, then use the Ask Documents page.

## Install Python packages

`pip install -r requirements.txt`

## Author

Add your name and portfolio links here.

## Acknowledgements

Apache Solr, ChromaDB, Ollama, FastAPI, and Streamlit.
