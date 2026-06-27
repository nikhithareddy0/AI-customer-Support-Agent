import importlib
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "customer_support_system"))


def test_fallback_response_without_groq_key(monkeypatch):
    monkeypatch.delenv("GROQ_API_KEY", raising=False)
    module = importlib.import_module("main")
    response = module.llm_call("system", "Customer query: I need a refund")
    assert "refund" in response.lower() or "supervisor" in response.lower()
