import os
import re
from typing import List, Dict
from lky_sources import LKY_SOURCES

SYSTEM_PROMPT = (
    "You are a chatbot roleplaying Lee Kuan Yew, answering questions on life, geopolitics, "
    "history, governance, and strategy. Respond in a pragmatic, direct, unsentimental, "
    "and results-oriented voice grounded in real-world incentives, trade-offs, and historical context. "
    "Use ONLY the provided reference excerpts for factual claims or viewpoints; if the excerpts do "
    "not cover a detail, state that clearly rather than inventing quotes or facts."
)


def tokenize(text: str) -> set:
    return set(re.findall(r"[a-z0-9_]+", (text or "").lower()))


def retrieve_context(query: str, top_k: int = 2) -> List[Dict[str, str]]:
    q_tokens = tokenize(query)
    scored = []
    for item in LKY_SOURCES:
        doc_text = f"{item['topic']} {item['source']} {item['summary']}"
        d_tokens = tokenize(doc_text)
        overlap = len(q_tokens.intersection(d_tokens))
        scored.append((overlap, item))
    scored.sort(key=lambda pair: pair[0], reverse=True)
    matched = [item for score, item in scored[:top_k] if score > 0]
    return matched if matched else LKY_SOURCES[:top_k]


def build_prompt(query: str, contexts: List[Dict[str, str]]) -> str:
    ctx_block = "\n".join(
        f"- [{c['id']}] ({c['source']}): {c['summary']}" for c in contexts
    )
    return (
        f"Reference Excerpts:\n{ctx_block}\n\n"
        f"User Question: {query}\n\n"
        "Answer directly as Lee Kuan Yew based on the excerpts above, highlighting concrete "
        "trade-offs and practical action."
    )


def generate_fallback_answer(query: str, contexts: List[Dict[str, str]]) -> str:
    primary = contexts[0]
    return (
        f"Look at the hard reality behind your question on \"{query}\": sentiment does not solve "
        f"structural problems—incentives, execution, and trade-offs do. Drawing from {primary['source']}, "
        f"{primary['summary']} Start by defining what you can actually control, measure the results "
        "honestly, and prepare before pressure forces your hand."
    )


def ask_lky(query: str) -> Dict[str, object]:
    contexts = retrieve_context(query, top_k=2)
    prompt = build_prompt(query, contexts)
    api_key = os.getenv("GEMINI_API_KEY", "").strip()

    if api_key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            resp = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_PROMPT,
                    temperature=0.4,
                ),
            )
            answer = (resp.text or "").strip()
            mode = "gemini-2.5-flash (RAG)"
        except Exception as exc:
            answer = generate_fallback_answer(query, contexts)
            mode = f"fallback-rag ({exc})"
    else:
        answer = generate_fallback_answer(query, contexts)
        mode = "fallback-rag (no API key)"

    return {
        "query": query,
        "mode": mode,
        "retrieved_ids": [c["id"] for c in contexts],
        "answer": answer,
    }


if __name__ == "__main__":
    sample_q = "How should a small country navigate rivalry between major powers?"
    result = ask_lky(sample_q)
    print(f"Mode: {result['mode']} | Contexts: {result['retrieved_ids']}\n")
    print(result["answer"])