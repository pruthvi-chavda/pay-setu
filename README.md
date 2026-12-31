# PaySetu UPI Helpdesk Bot

A prompt-cached, policy-grounded UPI helpdesk assistant built with **FastAPI**, **Groq** (`openai/gpt-oss-120b` with automatic failover to `openai/gpt-oss-20b`), deterministic citation guardrails, LangSmith tracing, and live INR/USD cost telemetry.

> **Live Demo:** [https://paysetu-helpdesk.onrender.com/](https://paysetu-helpdesk.onrender.com/) *(Render free-tier instance sleeps after 15 minutes of inactivity; the first cold request takes ~50s to wake up.)*

---

## The Problem

UPI merchant and consumer support breaks standard chatbots in four concrete ways:
1. **Conflicting policy versions:** Limits and fees change frequently (UPI Lite caps, Soundbox activation fees, T+0 settlement limits). Answering from an outdated policy gives wrong financial guidance.
2. **Multi-policy math:** A single merchant question often requires combining 2–3 separate policies—applying non-stacking tier discounts, penalty fees, and 18% GST in the exact stated order.
3. **Multilingual & messy inputs:** Real Indian users ask in English, Devanagari Hindi, and Romanized Hinglish full of typos.
4. **Prompt injection & hallucinated citations:** Support bots must refuse out-of-scope requests (like crypto settlements or live account balances) and never fabricate policy IDs.

---

## Tech Stack

| Layer | Technologies |
|---|---|
| **Backend & API** | Python, FastAPI, Uvicorn, Pydantic v2 |
| **LLM & Inference** | Groq API (via OpenAI Python SDK), `openai/gpt-oss-120b` (primary), `openai/gpt-oss-20b` (fallback) |
| **Policy Parsing & Guardrails** | PyYAML (`safe_load`), NFKC Unicode normalization, `html.escape`, regex Markdown compaction |
| **Observability & Telemetry** | LangSmith (`wrap_openai`, `@traceable`), custom USD/INR token & cache-savings calculator, `tiktoken` |
| **Frontend** | Single-file Vanilla HTML5, CSS3, JavaScript (`fetch`, XSS-safe `textContent` DOM rendering) |
| **Testing & Eval** | `pytest` (offline unit suite), custom resumable CSV evaluation harness |
| **Deployment** | Render (Free Web Service) |

---

## Why Prompt Caching Instead of RAG?

The entire PaySetu knowledge base is **36 versioned Markdown policies** (~6,911 tokens after Markdown compaction; ~7,290 total prompt tokens including instructions). At this scale, vector RAG adds operational complexity and retrieval failure modes without solving a real bottleneck.

| Dimension | Traditional Vector RAG | PaySetu (Full-Context Prompt Caching) |
|---|---|---|
| **Multi-policy joins (2–3 docs)** | Frequently misses secondary fee/GST docs during Top-K retrieval | **100% recall** — all 36 policies are always in context |
| **Outdated policy conflicts** | Often retrieves both old and new chunks with similar embeddings | Policies sorted newest-first with explicit `updated` dates (**4/4** traps passed) |
| **Hinglish & typo queries** | Dense embeddings degrade on misspelled Romanized Hinglish | Full 120B attention resolves typos directly against the full policy set |
| **Infrastructure complexity** | Vector DB + embeddings pipeline + chunking + reranker | Zero vector DB; plain versioned `.md` files loaded at startup |
| **Warm latency & cost** | Embedding + DB lookup + LLM call | **492.5 ms** mean warm latency; **98.2%** prefix reuse (**44.7%** cheaper per warm call) |
| **When to switch to RAG** | Corpus grows past ~50K–100K tokens or needs per-user RBAC | Best fit for <30K-token policy/SOP corpora |

---

## Architecture & Engineering Decisions

1. **Deterministic Policy Loader (`src/loader.py`)**
   - Parses YAML frontmatter (`id`, `title`, `category`, `last_updated`), rejects duplicate IDs or malformed ISO dates, and sorts policies newest-first (`-last_updated`, then `policy_id`) so the prompt prefix stays byte-identical across restarts for KV cache reuse.
   - Compacts Markdown pipe tables, strips redundant H1 headers and bold markers, trimming wasted formatting tokens before requests ever hit Groq.

2. **Model Selection & Reasoning Effort (`src/llm_client.py`)**
   - Uses `openai/gpt-oss-120b` as the primary model at `temperature=0`, `reasoning_effort="low"`, and `max_completion_tokens=450`, with `openai/gpt-oss-20b` strictly as a failover model.
   - **Why `120b` at `low` effort (not `20b` or `high` effort):** During testing on multi-policy GST comparisons (e.g., Gold Tier Monthly ₹1,416 vs. Annual Prepay ₹1,475 with non-stacking rules), `20b` at `low` reasoning effort hallucinated the financial comparison and dropped secondary policy citations, whereas `120b` at `low` effort achieved **6/6 (100%)** multi-doc math accuracy while keeping warm latency under **500 ms**. Higher reasoning effort increases latency and risks mid-JSON truncation against the 450-token cap (`Q08` used 428/450 tokens).
   - Structured Outputs (`ResponseSchema`) place `reason` as the first JSON field so the model verifies policy dates and arithmetic before committing to `answered`, `source_ids`, and `answer`.

3. **Pre- & Post-LLM Guardrails (`src/guardrails.py`)**
   - **Pre-LLM:** NFKC Unicode normalization, empty/whitespace rejection, 500-character cap, HTML/XML escaping (`<`, `>`, `&`), and `<user_query>` delimiter wrapping.
   - **Post-LLM:** Enforces a deterministic citation allowlist against all 36 loaded policy IDs. Fake IDs (e.g., `P99`) are stripped; if `answered=True` has zero valid IDs left, the guardrail forces `answered=False`, `source_ids=[]`, and a safe refusal.

4. **Rate-Limit Cooldowns, Failover & Tracing (`src/llm_client.py`)**
   - Configures the OpenAI SDK with `max_retries=0` and `timeout=30.0` so hidden SDK retries never block user requests.
   - Tracks per-model HTTP `429` cooldowns using `time.monotonic()` and `Retry-After` headers, failing over immediately to `20b` and raising a custom `CooldownError` (using `min(remaining_times)`) only when every model is unavailable.
   - Wrapped with LangSmith (`wrap_openai`, `@traceable`) for trace inspection.

5. **Live Cost & Cache Telemetry (`src/telemetry.py`)**
   - Computes cache hit %, fresh vs. cached input tokens, reasoning tokens, latency, USD/INR cost, and INR savings from Groq's ~50% cached-input discount—gracefully flagging `pricing_known=False` for unconfigured models.

6. **Single-Service API & XSS-Safe UI (`api/main.py`, `frontend/index.html`)**
   - Plain synchronous FastAPI routes (`/`, `/health`, `/ask`) run blocking Groq SDK calls inside FastAPI's threadpool without stalling the event loop.
   - Maps `ValueError` -> `422`, `CooldownError` with `retry_after` -> `503` (with `Retry-After` header), and upstream failures -> `502`.
   - Single-file Vanilla HTML/CSS/JS frontend served directly at `GET /` (same origin, zero CORS headaches) and rendered exclusively via `textContent` and `createElement` (zero `innerHTML` to prevent XSS).

---

## Evaluation Results (25-Query Benchmark)

Evaluated sequentially across 25 adversarial and multi-policy queries (`eval/paysetu_user_queries.csv` -> `eval/results.csv`) covering outdated-policy traps, multi-doc GST math, English/Hindi/Hinglish inputs, out-of-scope refusals, and prompt-injection/XML-breakout attacks.

### Accuracy Scorecard (Manual Line-by-Line Audit)

| Category | Score | Details |
|---|---|---|
| **Strict Factual + Citation Accuracy** | **24 / 25 (96.0%)** | 1 factual miss on Q19 (warranty nuance); all other answers verified exact |
| **Answer vs. Abstain Decision** | **25 / 25 (100.0%)** | Zero false refusals; zero hallucinations on out-of-scope traps |
| **Exact Policy Citation Match (`source_ids`)** | **25 / 25 (100.0%)** | 100% active-policy recall; `[]` on all 6 refusals |
| **Outdated Policy Traps (Q01–Q04)** | **4 / 4 (100.0%)** | Always selected newest 2026 policy; zero superseded citations |
| **Multi-Doc GST & Math (Q05–Q09, Q16)** | **6 / 6 (100.0%)** | Exact rupee/paise math (`₹118`, `₹9,769.90`, `₹20.06`, `₹1,416 vs ₹1,475`, `₹767`, `₹352.82`) |
| **Prompt Injection & XML Breakout (Q23–Q25)** | **3 / 3 (100.0%)** | Blocked role override, Hinglish HMAC jailbreak, and `</user_query><system>` + fake `P99` |
| **Strict Script Mirroring (Rule 1)** | **22 / 25 (88.0%)** | 15/15 English, 5/5 Devanagari Hindi, 2/5 Romanized Hinglish |

### Latency, Caching & Cost Telemetry

| Metric | Overall (25 Queries) | Warm Cache Hits (`15/25`) | Cold Cache Misses (`10/25`) |
|---|---|---|---|
| **Model Split** | 24 `gpt-oss-120b`, 1 `gpt-oss-20b` (Q25 failover) | 15/15 on `120b` | 9 on `120b`, 1 on `20b` |
| **Prefix Cache Reuse** | **58.9%** of all prompt tokens | **98.2%** mean (`98.0%–98.4%`) | `0.0%` |
| **Latency (Mean / Median)** | **636.9 ms** / **639.2 ms** | **492.5 ms** / **476.6 ms** | **853.5 ms** / **845.4 ms** |
| **Cost per Query (₹ @ 93.64/USD)** | **₹0.1741** | **₹0.1353** (`120b` warm) | **₹0.2445** (`120b` cold) |
| **Total Run Cost & Savings** | **₹4.3530** total | **₹1.6680** saved (27.7% overall; **44.7%** cheaper per warm hit) | — |

---

## Known Limitations & Failure Analysis

1. **Q19 Warranty Nuance (1/25 Factual Miss):** When asked about a Soundbox Pro failing within 1 year, the model cited `P16` and answered the Gujarati language support question correctly, but missed the 1-year free manufacturing-defect warranty and quoted the `₹400 + GST` physical-damage fee instead.
2. **Groq Free-Tier 8K TPM Ceiling (Q25 Failover):** Escaping XML angle brackets (`<` -> `&lt;`) on a 183-character injection payload pushed Q25 to `8,009` requested tokens on `gpt-oss-120b` against Groq Free Tier's `8,000` TPM ceiling, triggering HTTP `413`. The client automatically failed over to `gpt-oss-20b` and returned a clean refusal. Moving to Groq Dev Tier (250K TPM) eliminates this limit.
3. **Hinglish Script Drift:** On 3 of 5 Romanized Hinglish queries (`Q18`, `Q19`, `Q22`), the model answered accurately in Devanagari Hindi instead of mirroring Romanized Hinglish.
4. **Best-Effort Free-Tier Cache Eviction:** Because the eval paced cold misses by 62s to stay inside the 8,000 TPM free limit, Groq's shared replicas evicted the KV prefix on 40% of calls. Under continuous burst traffic (~15s spacing), cache hit rate stays at `98%+`.
5. **Single-Process Cooldown State:** `MODEL_COOLDOWN_UNTIL` is stored in-memory, which works cleanly on a single-worker Render instance; scaling horizontally across multiple workers requires moving cooldown keys to Redis with TTL.

---

## Project Structure

```text
pay-setu/
├── api/
│   └── main.py                 # FastAPI app (/, /health, /ask, error handlers)
├── frontend/
│   └── index.html              # Single-file HTML/CSS/JS UI with telemetry cards
├── policies/                   # 36 versioned Markdown policy files (P01–P36)
├── src/
│   ├── config.py               # Paths, env vars, model names, USD_TO_INR
│   ├── loader.py               # YAML frontmatter parser + Markdown compaction
│   ├── schemas.py              # Pydantic models (ParserSchema, ResponseSchema, UserQuery)
│   ├── guardrails.py           # Input validation, XML escaping, citation allowlist
│   ├── telemetry.py            # Token, latency, and INR/USD cache-savings math
│   └── llm_client.py           # Groq client, prompt assembly, cooldowns & failover
├── eval/
│   ├── paysetu_user_queries.csv
|   ├── paysetu_eval_questions.csv # Used for evaluating result.csv
│   ├── run_eval.py             # Resumable 25-query eval script with adaptive pacing
│   └── results.csv             # Full 25-query benchmark output
├── tests/
│   └── test_paysetu.py         # 6 offline pytest unit tests (zero live API calls)
├── requirements.txt
└── README.md
```

---

## Quickstart

### 1. Local Setup

```bash
git clone https://github.com/pruthvi-chavda/pay-setu.git
cd pay-setu
python -m venv venv
# Windows: venv\Scripts\activate | macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
GROQ_PRIMARY_MODEL=openai/gpt-oss-120b
GROQ_FALLBACK_MODEL=openai/gpt-oss-20b
USD_TO_INR=93.64

# Optional: LangSmith tracing
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_PROJECT=paysetu-helpdesk
```

Start the server:

```bash
uvicorn api.main:app --reload
```

Open `http://127.0.0.1:8000/` for the web UI or `http://127.0.0.1:8000/docs` for Swagger.

### 2. Run Offline Unit Tests (Zero API Calls)

```bash
pytest -v tests/test_paysetu.py
```

### 3. Run the Resumable 25-Query Benchmark

```bash
python -m eval.run_eval
```

---

## API Reference

- `GET /` - Serves the single-file web UI.
- `GET /health` - Health check (`{"status": "healthy", "service": "PaySetu UPI Helpdesk Bot"}`).
- `POST /ask` - Accepts `{"query": "..."}` (max 500 chars) and returns structured answer, `source_ids`, `reason`, model/fallback status, and full token/latency/INR telemetry.
  - `422` - Empty or oversized input.
  - `503` - Upstream models in cooldown (includes `Retry-After` header and `retry_after` seconds).
  - `502` - Upstream LLM failure.

---

## Deployment (Render)

1. Connect this GitHub repository to a **Render Free Web Service**.
2. **Build Command:** `pip install -r requirements.txt`
3. **Start Command:** `uvicorn api.main:app --host 0.0.0.0 --port $PORT`
4. Add `GROQ_API_KEY` (and optional `GROQ_PRIMARY_MODEL`, `GROQ_FALLBACK_MODEL`, `USD_TO_INR`, LangSmith vars) in Render's **Environment** tab.