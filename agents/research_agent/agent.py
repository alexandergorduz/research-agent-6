from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from config import settings
from agents.common.tools import web_search, read_url, knowledge_search
from agents.research_agent.system_prompts import RESEARCH_AGENT_SYSTEM_PROMPT




research_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



research_agent = create_agent(
    model=research_agent_llm,
    tools=[web_search, read_url, knowledge_search],
    system_prompt=RESEARCH_AGENT_SYSTEM_PROMPT
)