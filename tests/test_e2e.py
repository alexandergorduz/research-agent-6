import sys
import json
from pathlib import Path

import pytest
from deepeval import assert_test
from deepeval.metrics import AnswerRelevancyMetric, GEval
from deepeval.test_case import LLMTestCase, LLMTestCaseParams

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings




dataset = json.loads((Path(__file__).parent / "golden_dataset.json").read_text(encoding="utf-8"))



@pytest.mark.parametrize("example", dataset)
def test_golden_dataset_e2e(example):

    from agents.supervisor.tools import critique, plan, research

    plan_output = plan.invoke({"request": example["input"]})
    actual_output = research.invoke({"request": f"Use this plan and execute research:\n{plan_output}"})
    critique.invoke({"findings": actual_output})

    answer_relevancy = AnswerRelevancyMetric(
        threshold=0.75,
        model=settings.regular_model_name
    )

    correctness = GEval(
        name="Correctness",
        evaluation_steps=[
            "Check whether facts in actual output contradict expected output.",
            "Penalize omission of critical details requested by the user.",
            "Different wording for the same concept is acceptable."
        ],
        evaluation_params=[
            LLMTestCaseParams.INPUT,
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    citation_presence = GEval(
        name="Citation Presence",
        evaluation_steps=[
            "Check whether the answer includes explicit evidence markers like URLs, source names, or referenced documents.",
            "Score low when factual claims are presented without any traceable source cues."
        ],
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT
        ],
        model=settings.regular_model_name,
        threshold=0.75
    )

    test_case = LLMTestCase(
        input=example["input"],
        actual_output=actual_output,
        expected_output=example["expected_output"]
    )

    assert_test(test_case, [answer_relevancy, correctness, citation_presence])