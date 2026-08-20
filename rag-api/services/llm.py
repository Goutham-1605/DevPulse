import os
import requests

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")


def build_prompt(question: str, events: list) -> str:
    if not events:
        evidence = "No matching events were found for this question."
    else:
        evidence = "\n".join(
            f"- [{e['occurred_at']}] {e['service']}/{e['event_type']} ({e['severity']}): {e['message']}"
            for e in events
        )

    return f"""You are an incident investigation assistant. Answer the question using ONLY the evidence below.
If the evidence doesn't contain the answer, say so honestly instead of guessing.

Evidence:
{evidence}

Question: {question}

Answer concisely, referencing specific evidence where relevant:"""


def ask_llm(question: str, events: list) -> str:
    prompt = build_prompt(question, events)

    response = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": OLLAMA_MODEL, "prompt": prompt, "stream": False},
        timeout=120,
    )
    response.raise_for_status()
    return response.json()["response"].strip()