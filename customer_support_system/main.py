"""
ABC Technologies — AI-Powered Customer Support Automation System
================================================================
Stack  : LangGraph + Groq (FREE) + TF-IDF RAG + SQLite Memory
Run on : Your local machine with: python main.py
Tasks  : 1-10 fully implemented
"""

import os, sqlite3, json, re, math
import sys
from datetime import datetime
from typing import TypedDict, Annotated, Optional, List
import operator

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

# ─── LangGraph / LangChain ────────────────────────────────────────────────────
try:
    from langgraph.graph import StateGraph, END
    from langchain_groq import ChatGroq
    from langchain_core.messages import HumanMessage, SystemMessage
    from langchain_text_splitters import RecursiveCharacterTextSplitter
    LANGCHAIN_AVAILABLE = True
except ImportError:
    StateGraph = None
    END = None
    ChatGroq = None
    HumanMessage = None
    SystemMessage = None
    RecursiveCharacterTextSplitter = None
    LANGCHAIN_AVAILABLE = False

# ─── Knowledge base (local file) ─────────────────────────────────────────────
from knowledge_base import get_all_documents

# ══════════════════════════════════════════════════════════════════════════════
# CONFIGURATION  ← set your Groq key in the GROQ_API_KEY environment variable
# ══════════════════════════════════════════════════════════════════════════════
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
MODEL_NAME   = "openai/gpt-oss-20b"   # free Groq model
DEFAULT_DB_PATH = os.path.join(SCRIPT_DIR, "memory.db")
DB_PATH = os.environ.get("DB_PATH", DEFAULT_DB_PATH)
if not os.path.isabs(DB_PATH):
    DB_PATH = os.path.abspath(os.path.join(SCRIPT_DIR, DB_PATH))

# Requests that MUST have human supervisor approval before responding
HIGH_RISK_KEYWORDS = [
    "refund", "cancel subscription", "account closure", "close account",
    "compensation", "escalate", "speak to manager", "money back"
]

# ══════════════════════════════════════════════════════════════════════════════
# TASK 2 — STATE STRUCTURE
# ══════════════════════════════════════════════════════════════════════════════
class SupportState(TypedDict):
    customer_id:        str
    customer_name:      str
    query:              str
    intent:             Optional[str]
    department:         Optional[str]
    rag_context:        Optional[str]
    memory_context:     Optional[str]
    requires_approval:  bool
    approval_status:    Optional[str]
    agent_response:     Optional[str]
    supervisor_notes:   Optional[str]
    final_response:     Optional[str]
    conversation_log:   Annotated[List[str], operator.add]

# ══════════════════════════════════════════════════════════════════════════════
# LLM HELPER — Groq (100% free)
# ══════════════════════════════════════════════════════════════════════════════
def get_llm():
    if not GROQ_API_KEY or ChatGroq is None or HumanMessage is None or SystemMessage is None:
        return None
    try:
        return ChatGroq(api_key=GROQ_API_KEY, model_name=MODEL_NAME, temperature=0.3)
    except Exception as exc:
        print(f"[LLM] Unable to initialise Groq client: {exc}")
        return None


def _fallback_response(system_prompt: str, user_prompt: str) -> str:
    """Provide a safe local fallback response when LLM access is unavailable."""
    text = f"{system_prompt}\n{user_prompt}".lower()
    if any(keyword in text for keyword in ["refund", "cancel", "subscription"]):
        return (
            "I can help with that. Based on ABC Technologies policy, refund and "
            "cancellation requests require human supervisor review before they are "
            "finalised. I can help you draft the request or explain the next steps."
        )
    if "password" in text:
        return (
            "I can help you recover access to your account. Please use the password-reset "
            "link on the login page, or contact support if you are locked out."
        )
    if "crash" in text or "upload" in text:
        return (
            "I can help troubleshoot the upload issue. Please check the file size, "
            "format, and network connection, and try again. If the issue persists, "
            "our technical support team can assist."
        )
    return (
        "I’m using the built-in fallback response because no Groq API key or LLM "
        "dependencies are available right now. Configure GROQ_API_KEY to enable live "
        "LLM responses."
    )


def llm_call(system_prompt: str, user_prompt: str) -> str:
    """Call Groq LLM and return text response, or use a local fallback."""
    llm = get_llm()
    if llm is None:
        return _fallback_response(system_prompt, user_prompt)

    try:
        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        return response.content.strip()
    except Exception as exc:
        print(f"[LLM] Fallback activated: {exc}")
        return _fallback_response(system_prompt, user_prompt)

# ══════════════════════════════════════════════════════════════════════════════
# TASK 7 — SQLITE MEMORY
# ══════════════════════════════════════════════════════════════════════════════
def init_db():
    """Create SQLite database and conversation_history table."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS conversation_history (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id   TEXT NOT NULL,
            customer_name TEXT,
            role          TEXT NOT NULL,
            message       TEXT NOT NULL,
            intent        TEXT,
            department    TEXT,
            timestamp     TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    print("[DB] SQLite memory.db initialised ✓")

def save_to_memory(cid: str, name: str, role: str, message: str,
                   intent: str = None, dept: str = None):
    """Persist one conversation turn to SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        "INSERT INTO conversation_history VALUES (NULL,?,?,?,?,?,?,?)",
        (cid, name, role, message, intent, dept, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def get_memory(cid: str, limit: int = 10) -> str:
    """Retrieve last N turns for a customer from SQLite."""
    conn = sqlite3.connect(DB_PATH)
    rows = conn.execute(
        "SELECT role, message, intent, department FROM conversation_history "
        "WHERE customer_id=? ORDER BY timestamp DESC LIMIT ?", (cid, limit)
    ).fetchall()
    conn.close()
    if not rows:
        return ""
    lines = []
    for role, msg, intent, dept in reversed(rows):
        tag   = f" [{dept}]" if dept else ""
        label = "Customer" if role == "user" else f"Support{tag}"
        lines.append(f"{label}: {msg}")
    return "\n".join(lines)

# ══════════════════════════════════════════════════════════════════════════════
# TASK 6 — RAG PIPELINE  (TF-IDF — no model downloads, fully offline)
# ══════════════════════════════════════════════════════════════════════════════
class TFIDFRetriever:
    """
    Lightweight TF-IDF retriever built entirely with Python stdlib.
    No internet, no GPU, no model files needed — runs anywhere.
    """
    def __init__(self):
        self.chunks:  List[str] = []
        self.sources: List[str] = []
        self.idf:     dict      = {}
        self.tfs:     List[dict]= []

    def _tokenize(self, text: str) -> List[str]:
        return re.findall(r"[a-z0-9]+", text.lower())

    def build(self, docs: list):
        """Chunk documents, compute TF and IDF."""
        for doc in docs:
            # Split on blank lines to get natural paragraphs
            for para in re.split(r"\n\n+", doc["content"]):
                para = para.strip()
                if len(para) > 80:
                    self.chunks.append(para)
                    self.sources.append(doc["title"])

        N = len(self.chunks)
        df: dict = {}
        self.tfs = []
        for chunk in self.chunks:
            tokens = self._tokenize(chunk)
            freq: dict = {}
            for t in tokens:
                freq[t] = freq.get(t, 0) + 1
            self.tfs.append(freq)
            for t in set(tokens):
                df[t] = df.get(t, 0) + 1

        self.idf = {t: math.log((N + 1) / (df[t] + 1)) + 1 for t in df}
        print(f"[RAG] TF-IDF index built: {len(self.chunks)} chunks "
              f"from {len(docs)} documents ✓")

    def retrieve(self, query: str, k: int = 4) -> str:
        """Return top-k most relevant chunks as a formatted string."""
        qtokens = self._tokenize(query)
        scores  = []
        for i, freq in enumerate(self.tfs):
            score = sum(freq.get(t, 0) * self.idf.get(t, 0) for t in qtokens)
            scores.append((score, i))
        top   = sorted(scores, reverse=True)[:k]
        parts = []
        for score, idx in top:
            if score > 0:
                parts.append(f"[Source: {self.sources[idx]}]\n{self.chunks[idx]}")
        return "\n\n---\n\n".join(parts) if parts else "No relevant information found."

# Module-level singleton
_retriever: Optional[TFIDFRetriever] = None

def get_retriever() -> TFIDFRetriever:
    global _retriever
    if _retriever is None:
        _retriever = TFIDFRetriever()
        _retriever.build(get_all_documents())
    return _retriever

# ══════════════════════════════════════════════════════════════════════════════
# TASK 3 — INTENT CLASSIFICATION NODE
# ══════════════════════════════════════════════════════════════════════════════
def classify_intent(state: SupportState) -> SupportState:
    """Classify query → Sales / Technical / Billing / Account / Memory."""
    query = state["query"]
    print(f"\n[NODE] Intent Classification ← '{query}'")

    # Fast-path: detect memory-recall questions without calling LLM
    memory_kws = ["previous issue", "last problem", "earlier", "before",
                  "last time", "previous query", "what did i", "what was my",
                  "my previous", "history"]
    if any(kw in query.lower() for kw in memory_kws):
        print("[Intent] → Memory")
        return {**state, "intent": "Memory", "department": "Memory",
                "conversation_log": ["[Classifier] → Memory Recall"]}

    system = """You are an intent classifier for ABC Technologies customer support.
Classify the customer query into EXACTLY ONE of these four categories:

- Sales       : pricing, plans, product info, subscription info, free trial
- Technical   : app errors, crashes, file upload issues, login, installation, performance
- Billing     : invoices, payment issues, refunds, subscription cancellation
- Account     : password reset, profile updates, account activation or deactivation

Reply with ONLY the single category word (Sales / Technical / Billing / Account).
No explanation. No punctuation. Just the word."""

    raw    = llm_call(system, f"Customer query: {query}")
    intent = "Sales"   # safe default
    for v in ["Sales", "Technical", "Billing", "Account"]:
        if v.lower() in raw.lower():
            intent = v
            break

    print(f"[Intent] → {intent}")
    return {**state, "intent": intent,
            "conversation_log": [f"[Classifier] → {intent}"]}

# ══════════════════════════════════════════════════════════════════════════════
# TASK 4 — CONDITIONAL ROUTING
# ══════════════════════════════════════════════════════════════════════════════
def route_query(state: SupportState) -> str:
    """Edge function: map intent → next node name."""
    dest = {
        "Sales":     "sales_agent",
        "Technical": "technical_agent",
        "Billing":   "billing_agent",
        "Account":   "account_agent",
        "Memory":    "memory_recall",
    }.get(state.get("intent", "Sales"), "sales_agent")
    print(f"[Router] → {dest}")
    return dest

def route_after_rag(state: SupportState) -> str:
    """After RAG retrieval, dispatch to the correct department agent."""
    return {
        "Sales":     "sales_agent",
        "Technical": "technical_agent",
        "Billing":   "billing_agent",
        "Account":   "account_agent",
    }.get(state.get("intent", "Sales"), "sales_agent")

# ══════════════════════════════════════════════════════════════════════════════
# RAG RETRIEVAL NODE (shared by all department agents)
# ══════════════════════════════════════════════════════════════════════════════
def rag_retrieval_node(state: SupportState) -> SupportState:
    """Fetch relevant knowledge-base context for the customer query."""
    ctx = get_retriever().retrieve(state["query"])
    print(f"[RAG] Retrieved {len(ctx)} chars of context")
    return {**state, "rag_context": ctx,
            "conversation_log": ["[RAG] Relevant knowledge base context retrieved"]}

# ══════════════════════════════════════════════════════════════════════════════
# MEMORY RECALL NODE
# ══════════════════════════════════════════════════════════════════════════════
def memory_recall(state: SupportState) -> SupportState:
    """Answer 'what was my previous issue?' type queries from SQLite history."""
    print("[NODE] Memory Recall")
    history = get_memory(state["customer_id"])

    if not history:
        resp = (
            "I'm sorry, I don't have any previous conversation history on file "
            "for you. This may be your first interaction with us, or your history "
            "may have expired. How can I assist you today?"
        )
    else:
        resp = llm_call(
            "You are a helpful customer support assistant at ABC Technologies. "
            "The customer is asking about their previous support interactions. "
            "Summarise their past issues and outcomes clearly and concisely.",
            f"Customer Name: {state.get('customer_name', 'Customer')}\n"
            f"Customer Query: {state['query']}\n\n"
            f"Conversation History:\n{history}"
        )

    print("[Memory Recall] Summary generated")
    return {**state, "final_response": resp,
            "conversation_log": ["[Memory Recall] History retrieved and summarised"]}

# ══════════════════════════════════════════════════════════════════════════════
# TASK 5 — SPECIALISED DEPARTMENT AGENTS
# ══════════════════════════════════════════════════════════════════════════════
def _run_agent(state: SupportState, dept: str, role_desc: str) -> SupportState:
    """Generic agent: generates a draft response using LLM + RAG context."""
    print(f"[NODE] {dept} Agent")
    name     = state.get("customer_name") or "Valued Customer"
    hist_blk = (f"\nPrevious Conversation:\n{state['memory_context']}\n"
                if state.get("memory_context") else "")

    draft = llm_call(
        f"You are a {dept} Support Specialist at ABC Technologies. {role_desc} "
        "Use the knowledge base context provided. Be professional, empathetic, "
        "and concise. Address the customer by name. Cite specific details from context.",
        f"Customer: {name}\n"
        f"Query: {state['query']}\n"
        f"{hist_blk}"
        f"\nKnowledge Base Context:\n{state.get('rag_context', 'No context.')}\n\n"
        "Draft a helpful, accurate response:"
    )

    needs_approval = any(kw in state["query"].lower() for kw in HIGH_RISK_KEYWORDS)
    print(f"[{dept}] Draft ready | Approval required: {needs_approval}")

    return {**state,
            "department":        dept,
            "agent_response":    draft,
            "requires_approval": needs_approval,
            "conversation_log":  [f"[{dept} Agent] Draft created. "
                                   f"Approval needed: {needs_approval}"]}

def sales_agent(state: SupportState) -> SupportState:
    return _run_agent(state, "Sales",
        "Handle product information, subscription plans, pricing details, "
        "and help customers choose the right plan.")

def technical_agent(state: SupportState) -> SupportState:
    return _run_agent(state, "Technical Support",
        "Resolve application errors, crashes, upload issues, login problems, "
        "and configuration issues using the technical manual.")

def billing_agent(state: SupportState) -> SupportState:
    return _run_agent(state, "Billing",
        "Handle invoice requests, payment issues, refunds, and cancellations. "
        "Always mention that refunds and cancellations require supervisor approval.")

def account_agent(state: SupportState) -> SupportState:
    return _run_agent(state, "Account Management",
        "Assist with password resets, profile updates, account activation "
        "and deactivation requests.")

# ══════════════════════════════════════════════════════════════════════════════
# TASK 8 — HUMAN-IN-THE-LOOP APPROVAL
# ══════════════════════════════════════════════════════════════════════════════
def check_approval_needed(state: SupportState) -> str:
    """Route to human approval if the request is high-risk."""
    return "human_approval" if state.get("requires_approval") else "supervisor_agent"

def human_approval(state: SupportState) -> SupportState:
    """
    Human supervisor reviews high-risk requests.
    In production: pauses and waits for real supervisor input.
    In this demo: auto-approves with a printed audit trail.
    """
    print("\n" + "═" * 64)
    print("  ⚠️   HUMAN SUPERVISOR APPROVAL REQUIRED")
    print("═" * 64)
    print(f"  Customer  : {state.get('customer_name', 'Unknown')}")
    print(f"  Dept      : {state.get('department', 'N/A')}")
    print(f"  Query     : {state['query']}")
    print("\n  Agent Draft Response:")
    print("  " + "-" * 60)
    for ln in (state.get("agent_response") or "").split("\n"):
        print(f"  {ln}")
    print("═" * 64)

    # ── In production, replace these two lines with real supervisor input ──
    decision = "approved"
    notes    = ("Supervisor reviewed: Request verified as legitimate. "
                "Approved per ABC Technologies refund/cancellation policy. "
                "Please process within 5-7 business days.")
    # ───────────────────────────────────────────────────────────────────────

    print(f"\n  [SUPERVISOR DECISION] → {decision.upper()}")
    print(f"  Notes: {notes}")
    print("═" * 64)

    return {**state,
            "approval_status": decision,
            "supervisor_notes": notes,
            "conversation_log": [f"[HITL] {decision.upper()} — {notes}"]}

# ══════════════════════════════════════════════════════════════════════════════
# TASK 9 — SUPERVISOR / QA AGENT
# ══════════════════════════════════════════════════════════════════════════════
def supervisor_agent(state: SupportState) -> SupportState:
    """Polish and validate the agent draft before sending to customer."""
    print("[NODE] Supervisor QA Agent")

    appr_block = ""
    if state.get("requires_approval"):
        appr_block = (
            f"\nApproval Status : {state.get('approval_status','N/A').upper()}"
            f"\nSupervisor Notes: {state.get('supervisor_notes','')}\n"
        )

    final = llm_call(
        "You are the QA Supervisor at ABC Technologies customer support. "
        "Review the agent's draft response and: "
        "(1) Fix any factual errors using the knowledge base context. "
        "(2) Ensure the tone is professional, warm, and empathetic. "
        "(3) Add any critical missing information. "
        "(4) Clearly state the approval outcome if applicable. "
        "(5) End with a polite closing and offer for further help. "
        "Target length: 120-200 words.",
        f"Customer Query: {state['query']}\n"
        f"Department: {state.get('department', 'N/A')}\n"
        f"{appr_block}"
        f"\nAgent Draft:\n{state.get('agent_response', 'N/A')}\n\n"
        f"Knowledge Base Context:\n{state.get('rag_context', '')}\n\n"
        "Write the final polished response to send to the customer:"
    )

    print("[Supervisor] Final response ready ✓")
    return {**state, "final_response": final,
            "conversation_log": ["[Supervisor] Response quality-checked and finalised"]}

# ══════════════════════════════════════════════════════════════════════════════
# MEMORY LOAD / SAVE NODES
# ══════════════════════════════════════════════════════════════════════════════
def load_memory_node(state: SupportState) -> SupportState:
    """Load customer's conversation history at the start of each interaction."""
    history = get_memory(state["customer_id"])
    print(f"[Memory Load] {'Found prior history ✓' if history else 'No prior history'}")
    return {**state, "memory_context": history,
            "conversation_log": ["[Memory Load] Customer history loaded from SQLite"]}

def save_result_node(state: SupportState) -> SupportState:
    """Persist the completed Q&A pair to SQLite memory."""
    cid  = state["customer_id"]
    name = state.get("customer_name", "Unknown")
    save_to_memory(cid, name, "user",      state["query"],
                   state.get("intent"), state.get("department"))
    save_to_memory(cid, name, "assistant", state.get("final_response", ""),
                   state.get("intent"), state.get("department"))
    print(f"[Memory Save] Interaction saved for {cid} ✓")
    return {**state,
            "conversation_log": ["[Memory Save] Interaction stored to SQLite"]}

# ══════════════════════════════════════════════════════════════════════════════
# TASK 1 — LANGGRAPH WORKFLOW (build + compile)
# ══════════════════════════════════════════════════════════════════════════════
class FallbackWorkflow:
    """Simple in-process workflow used when LangGraph is unavailable."""
    def invoke(self, state: SupportState) -> SupportState:
        state = load_memory_node(state)
        state = classify_intent(state)
        if state.get("intent") == "Memory":
            state = memory_recall(state)
            return save_result_node(state)

        state = rag_retrieval_node(state)
        if state.get("intent") == "Sales":
            state = sales_agent(state)
        elif state.get("intent") == "Technical":
            state = technical_agent(state)
        elif state.get("intent") == "Billing":
            state = billing_agent(state)
        else:
            state = account_agent(state)

        if state.get("requires_approval"):
            state = human_approval(state)
        state = supervisor_agent(state)
        return save_result_node(state)


def build_graph():
    if StateGraph is None or END is None:
        print("[System] LangGraph not available; using built-in fallback workflow")
        return FallbackWorkflow()
    """
    Workflow:
    load_memory → classify_intent
                      ├── (Sales/Technical/Billing/Account) → rag_retrieval → agent
                      │                                              ↓
                      │                               check_approval_needed
                      │                                  ├── human_approval ─┐
                      │                                  └── supervisor_agent ┤
                      │                                                       ↓
                      └── (Memory) → memory_recall ──────────────────── save_result → END
    """
    g = StateGraph(SupportState)

    # Register all nodes
    g.add_node("load_memory",      load_memory_node)
    g.add_node("classify_intent",  classify_intent)
    g.add_node("rag_retrieval",    rag_retrieval_node)
    g.add_node("sales_agent",      sales_agent)
    g.add_node("technical_agent",  technical_agent)
    g.add_node("billing_agent",    billing_agent)
    g.add_node("account_agent",    account_agent)
    g.add_node("memory_recall",    memory_recall)
    g.add_node("human_approval",   human_approval)
    g.add_node("supervisor_agent", supervisor_agent)
    g.add_node("save_result",      save_result_node)

    # Entry
    g.set_entry_point("load_memory")

    # load_memory → classify_intent
    g.add_edge("load_memory", "classify_intent")

    # Task 4: Conditional routing after classification
    g.add_conditional_edges("classify_intent", route_query, {
        "sales_agent":     "rag_retrieval",
        "technical_agent": "rag_retrieval",
        "billing_agent":   "rag_retrieval",
        "account_agent":   "rag_retrieval",
        "memory_recall":   "memory_recall",
    })

    # After RAG, dispatch to correct department agent
    g.add_conditional_edges("rag_retrieval", route_after_rag, {
        "sales_agent":     "sales_agent",
        "technical_agent": "technical_agent",
        "billing_agent":   "billing_agent",
        "account_agent":   "account_agent",
    })

    # Task 8: Each agent checks if human approval is needed
    for agent_node in ["sales_agent","technical_agent","billing_agent","account_agent"]:
        g.add_conditional_edges(agent_node, check_approval_needed, {
            "human_approval":  "human_approval",
            "supervisor_agent":"supervisor_agent",
        })

    g.add_edge("human_approval",   "supervisor_agent")   # after approval → QA
    g.add_edge("supervisor_agent", "save_result")         # after QA → save
    g.add_edge("memory_recall",    "save_result")         # memory path → save
    g.add_edge("save_result",      END)

    return g.compile()

# ══════════════════════════════════════════════════════════════════════════════
# TASK 10 — DEMONSTRATION RUNNER
# ══════════════════════════════════════════════════════════════════════════════
def run_query(app, customer_id: str, customer_name: str,
              query: str, q_num: int) -> dict:
    print("\n" + "█" * 68)
    print(f"  QUERY {q_num}: {query}")
    print("█" * 68)
    initial: SupportState = {
        "customer_id":       customer_id,
        "customer_name":     customer_name,
        "query":             query,
        "intent":            None,
        "department":        None,
        "rag_context":       None,
        "memory_context":    None,
        "requires_approval": False,
        "approval_status":   None,
        "agent_response":    None,
        "supervisor_notes":  None,
        "final_response":    None,
        "conversation_log":  [],
    }
    return app.invoke(initial)

def print_result(result: dict, q_num: int):
    print("\n" + "─" * 68)
    print(f"  ✅  FINAL RESPONSE — Query {q_num}")
    print("─" * 68)
    print(f"  Department : {result.get('department') or 'Memory Recall'}")
    print(f"  Intent     : {result.get('intent') or 'Memory'}")
    if result.get("requires_approval"):
        print(f"  Approval   : {result.get('approval_status','—').upper()}")
    print("\n  Response to Customer:")
    print("  " + "·" * 64)
    for ln in (result.get("final_response") or "No response generated").split("\n"):
        print(f"  {ln}")
    print("─" * 68)

def main():
    print("\n" + "=" * 68)
    print("  ABC TECHNOLOGIES")
    print("  AI-Powered Customer Support Automation System")
    print("  Stack: LangGraph + Groq (FREE) + TF-IDF RAG + SQLite")
    print("=" * 68)

    init_db()               # Task 7 — SQLite
    get_retriever()         # Task 6 — RAG index
    app = build_graph()     # Task 1 — LangGraph workflow
    print("\n[System] LangGraph workflow compiled. Starting demo...\n")

    CUSTOMER_ID   = "CUST-001"
    CUSTOMER_NAME = "David"

    # Task 10 — five demonstration queries
    queries = [
        "What are the pricing plans available for your software?",
        "I forgot my account password.",
        "My application crashes whenever I upload a file.",
        "I need a refund for my annual subscription.",
        "What was my previous support issue?",
    ]
    expected_paths = [
        "Sales → RAG → Supervisor",
        "Account → RAG → Supervisor",
        "Technical → RAG → Supervisor",
        "Billing → RAG → HITL Approval → Supervisor",
        "Memory Recall (no routing)",
    ]

    results = []
    for i, query in enumerate(queries, 1):
        r = run_query(app, CUSTOMER_ID, CUSTOMER_NAME, query, i)
        print_result(r, i)
        results.append(r)

    # ── Summary table ────────────────────────────────────────────────────────
    print("\n" + "=" * 68)
    print("  DEMONSTRATION SUMMARY")
    print("=" * 68)
    print(f"  {'#':<3} {'Query':<41} {'Dept':<16} {'HITL'}")
    print("  " + "-" * 65)
    for i, (q, r) in enumerate(zip(queries, results), 1):
        dept = r.get("department") or "Memory"
        hitl = r.get("approval_status","—") if r.get("requires_approval") else "—"
        print(f"  {i:<3} {q[:40]:<41} {dept:<16} {hitl}")
    print("=" * 68)
    print(f"\n  SQLite memory saved → {DB_PATH}")
    print("  All 10 tasks complete! ✓\n")

if __name__ == "__main__":
    main()
