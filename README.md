
# AI Supply Chain Risk Manager — **MVP (MySQL + FastAPI + RAG + Streamlit)**

> **Goal:** Deliver early, actionable insight on supply-chain disruptions and their impact on shipments — like “Google Maps for supply chains” (detect → assess → explain).  
> This repository is the **MVP** version (evolved from the prototype). It adds a **MySQL database**, **FastAPI** service layer, and **persistent alerts** — while keeping your **RAG + OpenAI** intelligence.

![Architecture](docs/architecture_mvp.png)

---

## 🧭 What’s in this MVP (vs the prototype)
- ✅ **MySQL** replaces CSV/JSON at runtime (you can query via Workbench)
- ✅ **FastAPI** exposes clean endpoints (events, shipments, alerts)
- ✅ **Alerts are persisted** (with per-shipment impacts)
- ✅ **Streamlit UI** now calls the API (decoupled frontend)
- ✅ RAG (Chroma) still runs locally; you can grow the corpus anytime

**Prototype recap** (for context):
- Used **CSV/JSON** files, no persistence for alerts  
- Pipeline ran inside Streamlit directly  
- Worked great for demos, but not integration-ready  

---

## 🧱 Tech Stack
- **Backend:** FastAPI, SQLAlchemy, Pydantic  
- **Database:** MySQL (via `pymysql`); easy to swap to Postgres later  
- **AI:** OpenAI Chat Completions (classification + explanations)  
- **RAG:** Chroma vector store + OpenAI embeddings  
- **UI:** Streamlit  
- **Packaging:** Conda or venv, `.env` for secrets  

---

## 📁 Folder Structure
```
SUPPLYCHAIN-MVP/
├── api/                  # FastAPI service
│   ├── database.py       # MySQL engine + session
│   ├── models.py         # SQLAlchemy models
│   ├── schemas.py        # Pydantic DTOs
│   ├── deps.py           # API key guard
│   ├── services.py       # Uses orchestrator + persists alerts
│   └── routers/
│       ├── events.py     # /v1/events
│       ├── shipments.py  # /v1/shipments
│       └── alerts.py     # /v1/alerts
├── db/
│   └── seed_db.py        # import CSV/JSON into MySQL
├── rag/
│   ├── load_docs.py      # build chroma_db from data/docs/*.txt
│   └── retriever.py      # semantic retrieval
├── tools/
│   └── score_risk.py     # transparent risk formula
├── data/
│   ├── shipments.csv     # seed only
│   ├── events.json       # seed only
│   └── docs/             # domain knowledge for RAG
├── docs/
│   └── architecture_mvp.png
├── app.py                # Streamlit UI (calls API)
├── requirements.txt
├── .env.example
├── .gitignore
└── postman_collection.json
```

---

## 🛠️ Setup (Step-by-step, Windows-friendly)

### 0) Prerequisites
- Python 3.10 (Conda recommended)  
- MySQL 8+ (Workbench optional)  
- OpenAI API key  

### 1) Create environment & install deps
```bash
conda create -n supplychain-mvp python=3.10 -y
conda activate supplychain-mvp
pip install -r requirements.txt
```

### 2) Create database
Open MySQL Workbench or CLI:
```sql
CREATE DATABASE supplychain_risk;
```

### 3) Configure secrets
Copy `.env.example` → `.env` and fill:
```ini
DB_USER=root
DB_PASS=your_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=supplychain_risk

OPENAI_API_KEY=sk-xxxxxxxx
API_KEY=dev-key
API_BASE=http://localhost:8000
```

### 4) Build the vector store (RAG)
```bash
python rag/load_docs.py
```
This creates `chroma_db/` locally. Add more `.txt` files to `data/docs/` any time and re-run this command.

### 5) Seed MySQL with sample data
```bash
python db/seed_db.py
```

### 6) Run the API
```bash
uvicorn api.main:app --reload --port 8000
```

### 7) Run the UI
```bash
streamlit run app.py
```
Now open http://localhost:8501 to see the end-to-end flow.

---

## 🔌 API Reference (quick)

All endpoints require header: `X-API-Key: dev-key`

### POST `/v1/events`
Create a new event
```json
{
  "title": "Port workers on strike in Chennai",
  "summary": "Ongoing strike expected to delay cargo loading by several days.",
  "date": "2025-09-15"
}
```

### POST `/v1/events/{id}/classify`
Classifies event with OpenAI → `{type, severity, geo_city, confidence}`.

### GET `/v1/shipments?origin_port=Chennai`
Returns shipments filtered by origin.

### POST `/v1/alerts/from_event/{id}`
Runs RAG + risk scoring + generates LLM alert and **persists** it with per-shipment impacts.

### GET `/v1/alerts?limit=10`
List most recent alerts.

👉 Import `postman_collection.json` into Postman; set `BASE_URL` and `API_KEY` variables.

---

## 🧮 Risk Scoring (transparent)
```
risk_score = severity × value_weight × time_weight

value_weight:
  <= ₹200k → 0.7
  ₹200k–₹400k → 1.0
  > ₹400k → 1.3

time_weight (days to ETA):
  <= 5 → 1.5
  <= 14 → 1.2
  > 14 → 0.8
```

---

## 🧠 RAG (Retrieval Augmented Generation)
- Embeddings: OpenAI  
- Vector store: **Chroma** (local on-disk)  
- Add domain knowledge as `.txt` files under `data/docs/` then run `python rag/load_docs.py`  
- Retrieval is semantic; the alert includes evidence snippets for explainability.

---

## 🔐 Security Notes
- Keep secrets in `.env` (never commit it).  
- API protected with simple API Key header (upgrade to JWT/OAuth in future).  
- Dataset is mock; no PII in the repo.

---

## 🧩 Troubleshooting
- **MySQL connection error** → check `.env` credentials; ensure DB exists; MySQL is running.  
- **OpenAI auth error** → verify `OPENAI_API_KEY`; internet access required.  
- **Chroma warnings** → safe to ignore; we’ll migrate to `langchain-chroma` later.  
- **Unicode / Windows path issues** → run in a simple folder (no special chars); use Conda env.

---

## 🗺️ Roadmap
- Notifications (Email/Slack)  
- Multiple event ingestion (RSS → classify queue)  
- Postgres + Alembic migrations  
- JWT auth, RBAC  
- Async workers for classification/alerts (Celery/RQ)  
- Advanced ETA models; policy/contract RAG; multi-tenant SaaS

---

## 🆚 Prototype vs MVP — what changed
| Area | Prototype | MVP |
|---|---|---|
| Data | CSV/JSON | **MySQL** (persistent) |
| API | None | **FastAPI** endpoints |
| Alerts | Ephemeral | **Stored with impacts** |
| UI | Calls local functions | **Calls API** |
| RAG | Chroma local | Chroma local (expandable) |

---

## 🧭 How to publish to GitHub (clean history)
```bash
# inside SUPPLYCHAIN-MVP folder
git init
git add .
git commit -m "feat: MVP (MySQL + FastAPI + RAG + Streamlit)"
git branch -M main
git remote add origin https://github.com/<your-user>/SUPPLYCHAIN-MVP.git
git push -u origin main
```

> **Tip:** Create a release tag like `v0.2.0-mvp` and write release notes (“Changes since prototype…”).

---

## 📜 License


---

## 🙌 Credits
- Ambarish Chakraborty — product idea, prototype, and MVP execution  
- OpenAI, FastAPI, SQLAlchemy, Chroma, Streamlit communities
