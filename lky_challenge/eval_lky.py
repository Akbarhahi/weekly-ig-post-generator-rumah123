from lky_chatbot import ask_lky

TEST_CASES = [
    {
        "query": "How should a small country navigate rivalry between major powers?",
        "expected_topic_terms": ["small", "leverage", "economic", "powers"],
    },
    {
        "query": "What makes public institutions and governance effective over the long term?",
        "expected_topic_terms": ["governance", "institutions", "merit", "accountability"],
    },
    {
        "query": "How should someone make disciplined long-term life decisions?",
        "expected_topic_terms": ["long-term", "discipline", "trade-offs", "facts"],
    },
]


def run_eval() -> None:
    passed = 0
    for idx, case in enumerate(TEST_CASES, start=1):
        res = ask_lky(case["query"])
        ans_lower = res["answer"].lower()
        has_retrieval = len(res["retrieved_ids"]) > 0
        non_empty = len(res["answer"].strip()) > 40
        topic_hits = sum(1 for term in case["expected_topic_terms"] if term in ans_lower)
        ok = has_retrieval and non_empty and topic_hits >= 1
        if ok:
            passed += 1
        print(
            f"[Case {idx}] PASS={ok} | Retrieved={res['retrieved_ids']} "
            f"| KeywordHits={topic_hits}/{len(case['expected_topic_terms'])}"
        )
    print(f"\nSummary: {passed}/{len(TEST_CASES)} test cases passed.")


if __name__ == "__main__":
    run_eval()