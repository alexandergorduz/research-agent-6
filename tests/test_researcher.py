import sys
from pathlib import Path

from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings




def test_research_groundedness():

    from agents.common.tools import knowledge_search, web_search
    from agents.supervisor.tools import research

    request = (
        "Compare sparse retrieval (BM25) and dense retrieval in 4-6 concise bullets. "
        "Focus on lexical matching, semantic matching, cost/latency, and when hybrid retrieval is useful. "
        "Use only evidence-backed wording."
    )

    retrieval_context = [
        knowledge_search.invoke({"query": "BM25 sparse retrieval lexical matching strengths limitations"}),
        knowledge_search.invoke({"query": "dense retrieval semantic matching strengths limitations hybrid retrieval"}),
        web_search.invoke({"query": "BM25 vs dense retrieval trade-offs", "max_results": 3}),
        web_search.invoke({"query": "hybrid retrieval BM25 dense retrieval benefits", "max_results": 3}),
    ]

    actual_output = research.invoke({"request": request})

    metric = GEval(
        name="Research Groundedness",
        evaluation_steps=[
            "Check whether the answer is generally consistent with retrieval context.",
            "Allow high-level summary and paraphrasing.",
            "Penalize only clear contradictions with retrieval context."
        ],
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.RETRIEVAL_CONTEXT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    test_case = LLMTestCase(
        input=request,
        actual_output=actual_output,
        retrieval_context=retrieval_context
    )

    assert_test(test_case, [metric])

    assert len(actual_output) > 120