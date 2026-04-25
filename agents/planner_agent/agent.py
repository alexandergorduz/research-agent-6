from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from config import settings
from agents.common.tools import web_search, knowledge_search
from agents.planner_agent.schemas import ResearchPlan
from agents.planner_agent.system_prompts import PLANNER_AGENT_SYSTEM_PROMPT




planner_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



planner_agent = create_agent(
    model=planner_agent_llm,
    tools=[web_search, knowledge_search],
    system_prompt=PLANNER_AGENT_SYSTEM_PROMPT,
    response_format=ResearchPlan
)