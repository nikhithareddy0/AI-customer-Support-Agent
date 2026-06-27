# ABC Technologies Customer Support Automation System

## 1. Project Overview

This project is a customer support automation workflow for ABC Technologies, a SaaS company that receives support requests related to pricing, technical issues, billing, refunds, account management, and previous conversation history.

The system does not simply generate a reply directly. It follows a proper support flow: it identifies the customer intent, routes the query to the correct department, retrieves relevant company information, drafts a response, checks whether human approval is needed, finalises the response through a supervisor node, and stores the full interaction in SQLite for later recall.

Groq is used as the LLM provider because it provides a free developer-friendly option. The model used in this project is `llama-3.3-70b-versatile`.

## 2. Architecture

The workflow is built using LangGraph. Each step is represented as a node, and conditional edges decide where the query should go next.

Basic flow:

```text
load_memory
   ↓
classify_intent
   ↓
rag_retrieval OR memory_recall
   ↓
department_agent
   ↓
human_approval if required
   ↓
supervisor_agent
   ↓
save_result
   ↓
END
```

For normal queries, the system goes through RAG and then reaches the correct department agent. For memory-related queries, it directly uses the stored SQLite conversation history.

## 3. Task Completion Table

| Task | Requirement | Implementation |
|---|---|---|
| Task 1 | Build a LangGraph workflow | `build_graph()` creates the full StateGraph with nodes and edges |
| Task 2 | Define state structure | `SupportState` TypedDict stores query, intent, department, context, approval status, and responses |
| Task 3 | Intent classification | `classify_intent()` classifies queries into Sales, Technical, Billing, Account, or Memory |
| Task 4 | Conditional routing | `route_query()`, `route_after_rag()`, and `check_approval_needed()` handle routing |
| Task 5 | Department agents | Sales, Technical Support, Billing, and Account Management agents are implemented |
| Task 6 | RAG pipeline | `TFIDFRetriever` builds a TF-IDF index over support documents and retrieves relevant context |
| Task 7 | SQLite memory | `init_db()`, `save_to_memory()`, and `get_memory()` store and retrieve conversations |
| Task 8 | Human approval | `human_approval()` pauses high-risk cases for supervisor approve/reject input |
| Task 9 | Supervisor QA | `supervisor_agent()` checks, polishes, and finalises the response |
| Task 10 | Demonstration queries | `main()` runs five demo queries covering routing, RAG, HITL, and memory recall |

## 4. RAG Pipeline

The RAG part uses a lightweight TF-IDF retriever instead of downloading large embedding models. This keeps the project simple and easy to run on a normal laptop.

The knowledge base is stored in `knowledge_base.py` and contains four document groups:

- Pricing Guide
- Technical Manual
- Company Policy
- FAQ

The retriever splits the document content into chunks, tokenizes the text, calculates document frequency and inverse document frequency, then scores each chunk against the customer query. The top matching chunks are passed into the department agent as context.

This is enough for the assignment because the focus is on showing the RAG workflow, not on building a production-grade vector database.

## 5. SQLite Memory

SQLite is used to store customer conversation history locally. Every interaction saves two records: the customer message and the assistant response.

Table used:

```sql
CREATE TABLE IF NOT EXISTS conversation_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   TEXT NOT NULL,
    customer_name TEXT,
    role          TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    message       TEXT NOT NULL,
    intent        TEXT,
    department    TEXT,
    timestamp     TEXT NOT NULL
);
```

This memory is used in Query 5: `What was my previous support issue?` The system loads the earlier interactions for the same customer and summarises them.

## 6. Human-in-the-Loop Approval

Some support cases should not be answered automatically. The project treats the following as high-risk:

- Refund requests
- Subscription cancellation
- Account closure
- Compensation requests
- Escalation or manager requests

When any of these keywords appear, the workflow moves to the human approval node. The supervisor can approve or reject the draft and add comments. After that, the supervisor QA node prepares the final customer-facing response.

## 7. Demo Results

The project includes five demo queries:

| Query | Expected Route | Purpose |
|---|---|---|
| Pricing plans | Sales | Shows sales routing and pricing RAG |
| Forgot password | Account Management | Shows account support flow |
| App crashes during upload | Technical Support | Shows technical troubleshooting |
| Refund request | Billing + Human Approval | Shows HITL approval |
| Previous support issue | Memory Recall | Shows SQLite memory retrieval |

During testing, all five queries should print a final response block. Query 4 should pause for supervisor approval, and Query 5 should recall previous support interactions.

## 8. How to Run

Install dependencies:

```cmd
pip install -r requirements.txt
```

Set the Groq API key:

```cmd
set GROQ_API_KEY=gsk_your_key_here
```

Run the project:

```cmd
python main.py
```

When the refund query appears, enter:

```text
approve
Verified and approved as per refund policy.
```

## 9. GitHub Submission Notes

For GitHub submission, keep the project folder clean:

```text
customer_support_system/
├── main.py
├── knowledge_base.py
├── requirements.txt
├── README.md
├── DOCUMENTATION.md
├── schema.sql
└── screenshots/
```

Do not push your actual Groq API key. Keep it only in the terminal environment variable.

## 10. Conclusion

The project completes the required workflow for a customer support automation system. It demonstrates intent classification, department routing, RAG-based grounding, SQLite memory, human approval for risky cases, and final supervisor quality control. The implementation is simple enough to explain in a viva, but still covers the main ideas expected in the assignment.
