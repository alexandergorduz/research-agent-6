import sys
import json
from pathlib import Path

from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings




def test_plan_quality():

    from agents.supervisor.tools import plan

    request = (
        "Create a research plan to compare naive RAG and sentence-window retrieval. "
        "Output should be a markdown report with recommendations."
    )

    actual_output = plan.invoke({"request": request})

    metric = GEval(
        name="Plan Quality",
        evaluation_steps=[
            "Check that the plan contains specific search queries (not vague).",
            "Check that sources_to_check includes relevant sources for the topic.",
            "Check that the output_format matches what the user asked for."
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    test_case = LLMTestCase(
        input=request,
        actual_output=actual_output
    )

    assert_test(test_case, [metric])

    payload = json.loads(actual_output)

    assert payload["goal"]
    assert len(payload["search_queries"]) >= 2
    assert "output" in payload["output_format"].lower() or "markdown" in payload["output_format"].lower()