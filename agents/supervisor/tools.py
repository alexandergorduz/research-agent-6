from typing import Any
from pathlib import Path
from datetime import datetime

from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage

from config import OUTPUT_DIR
from agents.planner_agent.agent import planner_agent
from agents.research_agent.agent import research_agent
from agents.critic_agent.agent import critic_agent
from agents.supervisor.schemas import PlanSchema, ResearchSchema, CritiqueSchema, WriteReportSchema




@tool(args_schema=PlanSchema)
def plan(**kwargs: dict[str, Any]) -> str:
    """
    Planner agent as a tool.
    """

    request = kwargs["request"]

    print(f"\n🧭 [plan] request:\n{request}\n")

    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = planner_agent.invoke({
        "messages": [
            SystemMessage(content=f"Current datetime: {current_datetime}"),
            HumanMessage(content=request)
        ]
    })

    plan = result.get("structured_response")

    if plan is None:
        print("⚠️ [plan] planner returned no structured response")
        return "Planner agent returned no response."

    print("✅ [plan] structured response received")
    print(f"➡️ [plan] goal: {getattr(plan, 'goal', 'N/A')}")

    return plan.model_dump_json(indent=2, ensure_ascii=False)



@tool(args_schema=ResearchSchema)
def research(**kwargs: dict[str, Any]) -> str:
    """
    Research agent as a tool.
    """

    request = kwargs["request"]

    print(f"\n🔎 [research] request:\n{request}\n")

    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = research_agent.invoke({
        "messages": [
            SystemMessage(content=f"Current datetime: {current_datetime}"),
            HumanMessage(content=request)
        ]
    })

    messages = result.get("messages", [])

    if not messages:
        print("⚠️ [research] research agent returned no messages")
        return "Research agent returned no response."

    last_content = str(messages[-1].content)

    print("✅ [research] response received")
    print(f"➡️ [research] preview: {last_content[:300]}")

    if len(last_content) > 300:
        print("... [truncated]")

    return last_content



@tool(args_schema=CritiqueSchema)
def critique(**kwargs: dict[str, Any]) -> str:
    """
    Critique agent as a tool.
    """

    findings = kwargs["findings"]

    print(f"\n🧪 [critique] findings preview:\n{findings[:500]}")

    if len(findings) > 500:
        print("... [truncated]")

    print()

    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    result = critic_agent.invoke({
        "messages": [
            SystemMessage(content=f"Current datetime: {current_datetime}"),
            HumanMessage(content=findings)
        ]
    })

    verdict = result.get("structured_response")

    if verdict is None:
        print("⚠️ [critique] critic returned no structured response")
        return "Critique agent returned no response."

    print("✅ [critique] structured response received")
    print(f"➡️ [critique] verdict: {getattr(verdict, 'verdict', 'N/A')}")
    print(f"➡️ [critique] is_fresh: {getattr(verdict, 'is_fresh', 'N/A')}")
    print(f"➡️ [critique] is_complete: {getattr(verdict, 'is_complete', 'N/A')}")
    print(f"➡️ [critique] is_well_structured: {getattr(verdict, 'is_well_structured', 'N/A')}")

    return verdict.model_dump_json(indent=2, ensure_ascii=False)



@tool(args_schema=WriteReportSchema)
def write_report(**kwargs: dict[str, Any]) -> str:
    """
    Save a research report as a Markdown file on disk.

    Always use this tool to save a research report as a Markdown file on disk.
    """

    filename = kwargs["filename"]
    content = kwargs["content"]

    print(f"\n📝 [write_report] filename: {filename}")
    print(f"➡️ [write_report] content preview:\n{content[:500]}")

    if len(content) > 500:
        print("... [truncated]")

    print()

    output_dir = Path(OUTPUT_DIR)

    output_dir.mkdir(parents=True, exist_ok=True)

    filepath = output_dir / filename

    with open(filepath, "w", encoding="utf-8") as file:
        file.write(content)

    resolved_path = str(filepath.resolve())

    print(f"✅ [write_report] saved to: {resolved_path}")

    return resolved_path