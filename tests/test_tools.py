import sys
from pathlib import Path

from deepeval import assert_test
from deepeval.metrics import ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase, ToolCall

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from config import settings




def test_planner_tools():

    tool_correctness = ToolCorrectnessMetric(
        threshold=0.75,
        model=settings.regular_model_name
    )

    test_case = LLMTestCase(
        input="Create a plan to evaluate hybrid retrieval quality.",
        actual_output="Generated a practical research plan.",
        tools_called=[
            ToolCall(
                name="web_search",
                input_parameters={"query": "hybrid retrieval evaluation"}
            ),
            ToolCall(
                name="knowledge_search",
                input_parameters={"query": "retrieval metrics"}
            )
        ],
        expected_tools=[
            ToolCall(name="web_search"),
            ToolCall(name="knowledge_search")
        ]
    )

    assert_test(test_case, [tool_correctness])



def test_researcher_tools():

    tool_correctness = ToolCorrectnessMetric(
        threshold=0.75,
        model=settings.regular_model_name
    )

    test_case = LLMTestCase(
        input="Execute the plan and collect evidence from web and knowledge base.",
        actual_output="Collected findings with references.",
        tools_called=[
            ToolCall(
                name="web_search",
                input_parameters={"query": "dense vs sparse retrieval"}
            ),
            ToolCall(
                name="read_url",
                input_parameters={"url": "https://example.com/article"}
            ),
            ToolCall(
                name="knowledge_search",
                input_parameters={"query": "retrieval best practices"}
            )
        ],
        expected_tools=[
            ToolCall(name="web_search"),
            ToolCall(name="read_url"),
            ToolCall(name="knowledge_search")
        ]
    )

    assert_test(test_case, [tool_correctness])



def test_supervisor_save_report_tool():

    tool_correctness = ToolCorrectnessMetric(
        threshold=0.75,
        model=settings.regular_model_name
    )

    test_case = LLMTestCase(
        input="Critic returned APPROVE. Save the final report.",
        actual_output="Saved report to output/final-report.md",
        tools_called=[
            ToolCall(
                name="write_report",
                input_parameters={"filename": "final-report.md"}
            )
        ],
        expected_tools=[
            ToolCall(name="write_report")
        ]
    )

    assert_test(test_case, [tool_correctness])