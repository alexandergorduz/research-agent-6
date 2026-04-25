from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.memory import InMemorySaver

from config import settings
from agents.supervisor.tools import plan, research, critique, write_report
from agents.supervisor.system_prompts import SUPERVISOR_SYSTEM_PROMPT




supervisor_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



supervisor = create_agent(
    model=supervisor_llm,
    tools=[plan, research, critique, write_report],
    system_prompt=SUPERVISOR_SYSTEM_PROMPT,
    middleware=[
        HumanInTheLoopMiddleware(interrupt_on={"write_report": True})
    ],
    checkpointer=InMemorySaver()
)