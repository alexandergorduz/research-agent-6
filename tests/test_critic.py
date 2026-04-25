import sys
import json
from pathlib import Path

from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings




def test_critique_approve():

    from agents.supervisor.tools import critique

    findings = (
        "Goal: Compare BM25 and dense retrieval.\n"
        "Evidence: BM25 handles exact-term lexical matches well, while dense retrieval improves semantic matching "
        "for paraphrased queries in many benchmarks.\n"
        "Limitations: Performance depends on domain language and index quality.\n"
        "Recommendation: Use hybrid retrieval and validate with task-specific metrics."
    )

    actual_output = critique.invoke({"findings": findings})

    metric = GEval(
        name="Critique Quality",
        evaluation_steps=[
            "Check that the critique identifies specific issues, not vague complaints.",
            "Check that revision_requests are actionable and concrete.",
            "If verdict is APPROVE, gaps should be empty or minor.",
            "If verdict is REVISE, there must be at least one revision_request."
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    test_case = LLMTestCase(
        input=findings,
        actual_output=actual_output
    )

    assert_test(test_case, [metric])



def test_critique_revise():

    from agents.supervisor.tools import critique

    findings = (
        "RAG is always better than classic search. "
        "I provide no sources and no date references. "
        "Dense retrieval always wins and there are no trade-offs."
    )

    actual_output = critique.invoke({"findings": findings})

    metric = GEval(
        name="Critique Quality",
        evaluation_steps=[
            "Check that the critique identifies specific issues, not vague complaints.",
            "Check that revision_requests are actionable and concrete.",
            "If verdict is APPROVE, gaps should be empty or minor.",
            "If verdict is REVISE, there must be at least one revision_request."
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    test_case = LLMTestCase(
        input=findings,
        actual_output=actual_output
    )

    assert_test(test_case, [metric])

    payload = json.loads(actual_output)

    assert payload["verdict"] in {"APPROVE", "REVISE"}

    if payload["verdict"] == "REVISE":
        assert payload["revision_requests"]