# ABC Technologies — AI Customer Support Automation System
### Built with LangGraph + Groq (FREE) + TF-IDF RAG + SQLite Memory

---

## Overview
This project implements a fully automated AI-powered customer support system for ABC Technologies using **LangGraph**. It classifies customer queries, routes them to specialised agents, retrieves knowledge from a RAG pipeline, maintains conversation memory, and enforces human approval for high-risk requests.

**100% FREE stack** — uses Groq's free API (no credit card needed).

---

## Architecture (Task 1)

```
Customer Query
      │
      ▼
[load_memory] ──────── Loads SQLite conversation history
      │
      ▼
[classify_intent] ──── Groq LLM: Sales / Technical / Billing / Account / Memory
      │
      ├── Memory ──────────────────────────────────────────────────────┐
      │                                                                 │
      └── Sales/Technical/Billing/Account                              │
                  │                                                     │
                  ▼                                                     │
          [rag_retrieval] ──── TF-IDF search over 4 KB documents       │
                  │                                                     │
                  ▼                                                     │
     ┌────────────────────────┐                                        │
     │  sales_agent           │                                        │
     │  technical_agent       │ ◄── Groq LLM + RAG context            │
     │  billing_agent         │                                        │
     │  account_agent         │                                        │
     └──────────┬─────────────┘                                        │
                │                                                       │
                ▼                                                       │
    check_approval_needed                                               │
         │            │                                                 │
    High-risk      Normal                                               │
         │            │                                                 │
         ▼            │                                                 │
  [human_approval]    │                                                 │
    (HITL audit)      │                                                 │
         │            │                                                 │
         └────────────┼──────────────────┐                             │
                      ▼                  │                             │
             [supervisor_agent] ◄────────┘                            │
              QA polish + validate                                      │
                      │                                                 │
                      ▼                                                 │
               [save_result] ◄──────────────────────────────────────── ┘
             SQLite memory write
                      │
                      ▼
                    [END]
                Final response sent
```

---

## Tasks Completed

| Task | Description | Implementation |
|------|-------------|---------------|
| 1 | LangGraph workflow design | `build_graph()` in `main.py` |
| 2 | State structure | `SupportState` TypedDict |
| 3 | Intent classification node | `classify_intent()` |
| 4 | Conditional routing | `route_query()`, `route_after_rag()` |
| 5 | Specialised agents (4×) | `sales_agent`, `technical_agent`, `billing_agent`, `account_agent` |
| 6 | RAG pipeline | `TFIDFRetriever` class (no downloads!) |
| 7 | SQLite memory | `init_db`, `save_to_memory`, `get_memory` |
| 8 | Human-in-the-loop approval | `human_approval()` node |
| 9 | Supervisor/QA agent | `supervisor_agent()` node |
| 10 | Demonstration (5 queries) | `main()` function |

---

## Knowledge Base Documents (Task 6)
Stored in `knowledge_base.py`:
- **Company Policy Document** — Refund, cancellation, data, SLA policies
- **Pricing Guide** — Starter / Professional / Enterprise plans with pricing
- **Technical Manual** — System requirements, error solutions, config steps
- **FAQ Document** — 15 common questions and answers

---

## Human-in-the-Loop Triggers (Task 8)
The following request types **stop and require supervisor approval** before the response is sent:
- Refund requests
- Subscription cancellation
- Account closure
- Compensation requests
- Escalation to management

---

## SQLite Memory Schema (Task 7)

```sql
CREATE TABLE conversation_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   TEXT NOT NULL,
    customer_name TEXT,
    role          TEXT NOT NULL,     -- 'user' or 'assistant'
    message       TEXT NOT NULL,
    intent        TEXT,              -- Sales / Technical / Billing / Account
    department    TEXT,
    timestamp     TEXT NOT NULL      -- ISO 8601
);
```

---

## Setup Instructions

### Step 1 — Get a FREE Groq API key
1. Go to **https://console.groq.com**
2. Sign up (free, no credit card needed)
3. Navigate to **API Keys** → **Create API Key**
4. Copy your key

### Step 2 — Clone / unzip the project
```bash
unzip abc_support_system.zip
cd customer_support_system
```

### Step 3 — Create virtual environment
```bash
python -m venv venv

# Windows:
venv\Scripts\activate

# Mac/Linux:
source venv/bin/activate
```

### Step 4 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 5 — Set your Groq API key
Set the API key as an environment variable:
```bash
# Windows:
set GROQ_API_KEY=your_key_here

# Mac/Linux:
export GROQ_API_KEY=your_key_here
```

If no API key is available, the app will still run in a built-in fallback mode that demonstrates the workflow locally without calling Groq.

### Step 6 — Run the system
```bash
python main.py
```

---

## Expected Output

```
======================================================================
  ABC TECHNOLOGIES — AI Customer Support Automation System
======================================================================
[DB] SQLite memory.db initialised ✓
[RAG] TF-IDF index built: 43 chunks from 4 documents ✓
[System] LangGraph workflow compiled. Starting demo...

████████  QUERY 1: What are the pricing plans...  ████████
[Intent] → Sales
[RAG] Retrieved context...
[Sales Agent] Draft ready
[Supervisor] Final response ready ✓
✅ FINAL RESPONSE — Query 1
  Department : Sales
  Response: Dear David, our plans are...

████████  QUERY 4: I need a refund...  ████████
⚠️  HUMAN SUPERVISOR APPROVAL REQUIRED
  [SUPERVISOR DECISION] → APPROVED
✅ FINAL RESPONSE — Query 4
  Approval: APPROVED
```

---

## File Structure

```
customer_support_system/
├── main.py            # Complete system (Tasks 1-10)
├── knowledge_base.py  # RAG documents (Policy, Pricing, Tech, FAQ)
├── requirements.txt   # Dependencies
├── memory.db          # SQLite file (created on first run)
└── README.md          # This file
```

---

## Why TF-IDF for RAG (not ChromaDB)?
ChromaDB needs to download the `all-MiniLM-L6-v2` model (~90MB) from HuggingFace, which requires internet access and a HuggingFace account. The custom TF-IDF retriever:
- Requires **zero downloads**
- Works **fully offline** after `pip install`
- Has **no external dependencies**
- Performs well for this domain-specific knowledge base

---

## Groq Free Tier Limits
- **6,000 tokens per minute** (plenty for this project)
- **No credit card required**
- Model used: `llama3-8b-8192` (fast, accurate, free)
