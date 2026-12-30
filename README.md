# Sage: Ask Any Website

Sage crawls a website, saves its page details in Vespa with BGE-M3 embeddings, and answers your questions about it with page links. It is a Retrieval-Augmented Generation (RAG) project.

![Sage website](screenshot.png)

![Sage website, second view](screenshot2.png)

## Features
- Enter a website address and crawl up to 50 of its pages
- Hybrid search: by meaning (BGE-M3) and by keywords (BM25)
- The AI model can use two tools: search saved pages and scrape a live page
- Web interface with a sidebar, saved websites and suggested questions

## How it works
```
Crawl:  Website -> crawler.py -> Vespa (BGE-M3 embeds title and description)
Ask:    Question -> Vespa search -> Groq model (+ scrape tool) -> Answer with links
```

## Built with
| Part | Technology |
|---|---|
| Language | Python |
| Database and search | Vespa (in Docker) |
| Embeddings | BGE-M3, dense vectors, quantized ONNX |
| AI model | `openai/gpt-oss-120b` on Groq |
| Page reading | httpx, BeautifulSoup |
| Interface | HTML, CSS, JavaScript |

## Project files
| File | Purpose |
|---|---|
| `website.py` | Web interface and question answering |
| `crawler.py` | Crawls a site and saves pages |
| `chat.py` | Chat in the terminal |
| `web.py` | Safer page downloading |
| `deploy.py` | Sends the setup to Vespa |
| `app/` | Vespa services and schema |

## Setup (Windows)
You need Python 3.10+, Docker Desktop and a [Groq API key](https://console.groq.com/keys).

```powershell
git clone https://github.com/vu2f2425015-arch/website-rag.git
cd website-rag
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
docker run -d --name vespa -p 8080:8080 -p 19071:19071 vespaengine/vespa
```
Wait a minute or two, then set up the database. The first run downloads the model.
```powershell
.venv\Scripts\python deploy.py
```

## Run
```powershell
docker start vespa
$env:GROQ_API_KEY="your-key"
.venv\Scripts\python website.py
```
Open http://localhost:8000, enter a website address, then ask questions.

## Limitations
- Stores only titles and descriptions (or the opening text) for search
- Pages built with JavaScript and PDF files may be missed
- Runs on your own computer only
- Answers can be wrong, so check the linked page
