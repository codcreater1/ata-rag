<div align="center">

# ATA RAG

**Answers questions about a university in four languages, links its sources, and says so when it finds nothing.**

[![CI](https://github.com/codcreater1/ata-rag/actions/workflows/ci.yml/badge.svg)](https://github.com/codcreater1/ata-rag/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-257de0)](LICENSE)
![Python 3.12](https://img.shields.io/badge/python-3.12-257de0)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme-hero-dark.svg">
  <img src="docs/images/readme-hero-light.svg" alt="A question searches a field of pages. Pages found by meaning are blue, by exact word orange, by both green and ranked first. A gate asks whether the match is sure enough before an answer with its source appears." width="100%">
</picture>

<sub>Illustration of one question: two searches, one ranking, one gate.</sub>

</div>

Visitors of [akademiata.pl](https://akademiata.pl) want to know what a programme costs or how to apply. A wrong
tuition figure is worse than "I don't know", so this assistant is built around the moment **before** the
model answers: is there anything in the sources that supports an answer?

| **4 languages** | **2 searches** | **gate at 0.60** | **answers are reused** |
|:---:|:---:|:---:|:---:|
| English, Polish, Ukrainian, Turkish, over one shared index | meaning (pgvector) and exact words (BM25), fused by rank | weaker matches are declined | a question that was already answered, even rephrased, needs no new model answer |

<img src="docs/screenshots/chat.png" alt="The chat: an answer with linked sources and a confidence score" width="100%">

## The gate was measured, not guessed

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/readme-gate-dark.svg">
  <img src="docs/images/readme-gate-light.svg" alt="Best similarity score of a question. Questions the site cannot answer score 0.521 to 0.579, questions it can answer 0.613 to 0.781. The gate sits between them at 0.60." width="100%">
</picture>

The project's specification suggested a threshold of 0.65. On this index that would have refused a real
question: "Erasmus exchange programme" scores 0.613 with this embedding model. The two groups leave a gap, and
0.60 sits inside it ([config.py](backend/app/core/config.py)). The value belongs to this embedding model and has
to be measured again when the model changes.

## Two more decisions worth a look

- **Tuition does not come from the pages.** The programme pages only link to a calculator that loads its
  numbers with JavaScript, so no crawler sees them. The indexer reads that data source directly and turns each
  programme into a fact card. The most common question is answered from data, not from scraped text.
- **Every service runs on a free tier, so running out is normal.** When the answering model is out of credit,
  another provider takes over. When the embedding quota is gone, exact-word search still works.

## How it works

Pages, PDFs and tuition data are indexed every night. A question first meets the cache, then both searches, then
the gate, and only then the model, which sees numbered passages and must answer from them.

<details>
<summary><b>The whole flow as a diagram</b></summary>

```mermaid
flowchart TD
    SM["akademiata.pl sitemaps + linked PDFs"]
    GAS["Google Apps Script — tuition JSON"]
    SM --> EX["crawl · trafilatura + PDF extraction"]
    GAS --> FC["structured fee cards — PLN / EUR"]
    EX --> CH["heading-aware chunking"]
    FC --> CH
    CH --> EMB["Gemini embeddings · 768-dim"]
    EMB --> DB[("Postgres + pgvector · Neon")]

    Q(["question"]) --> C{"semantic cache hit?"}
    DB -. lookup .-> C
    C -- hit --> A["stored answer · 0 model credit"]
    C -- miss --> H["hybrid search<br/>vector + BM25 · RRF"]
    DB -. search .-> H
    H --> G{"confidence gate"}
    G -- weak --> RF["declines — 'could not find it'"]
    G -- ok --> LLM["grounded LLM<br/>Groq → Gemini fallback"]
    LLM --> OUT["answer + citations + confidence"]
    OUT -. cache + log .-> DB

    classDef ingest fill:#e6f0ff,stroke:#4285F4,color:#1a1a1a;
    classDef store fill:#eae6ff,stroke:#6b4fbb,color:#1a1a1a;
    classDef query fill:#fff0e6,stroke:#f5682c,color:#1a1a1a;
    class SM,GAS,EX,FC,CH,EMB ingest;
    class DB store;
    class Q,C,A,H,G,RF,LLM,OUT query;
```

</details>

Every step, the components and all settings: **[docs/details.md](docs/details.md)**

## How it is tested

| What | Needs keys | Where |
|---|---|---|
| 20 unit tests: language detection, search query, chunk sizes, cache keys, the checks themselves | no, runs in CI | [backend/tests](backend/tests) |
| 26 golden questions: tuition, languages, scope, prompt injection, refusals | yes | [backend/eval](backend/eval) |
| 102 questions against the deployed service: 96 as expected on 25 December 2026, [every miss explained](https://github.com/codcreater1/AI-Evaluation/blob/main/docs/results.md) | no | [AI-Evaluation](https://github.com/codcreater1/AI-Evaluation) |

**What this does not show:** the questions and the expected answers were written for this project, and the checks
look at facts, language and refusals. Whether every sentence is supported by its source is not measured yet.

<details>
<summary><b>The dashboard: what people ask and what the site cannot answer</b></summary>

<br>
<img src="docs/screenshots/dashboard.png" alt="Dashboard with usage, knowledge gaps, retrieval quality and cache savings" width="100%">

Unanswered questions and answers marked as unhelpful become a ranked list that can be exported as CSV: a to-do
list for the people who maintain the website.

</details>

## Run it

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # GOOGLE_API_KEY, LLM_API_KEY, DATABASE_URL
python -m app.ingest.indexer  # pages, PDFs and tuition into pgvector
uvicorn app.main:app --reload
```

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5174
```

Tests without any key: `cd backend && pytest -q tests`

## License

[MIT](LICENSE)
