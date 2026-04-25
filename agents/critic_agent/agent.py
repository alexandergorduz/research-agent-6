from langchain_openai import ChatOpenAI
from langchain.agents import create_agent

from config import settings
from agents.common.tools import web_search, read_url, knowledge_search
from agents.critic_agent.schemas import CritiqueResult
from agents.critic_agent.system_prompts import CRITIC_AGENT_SYSTEM_PROMPT




critic_agent_llm = ChatOpenAI(
    api_key=settings.openai_api_key.get_secret_value(),
    model=settings.regular_model_name,
    temperature=0.0,
    max_tokens=4096
)



critic_agent = create_agent(
    model=critic_agent_llm,
    tools=[web_search, read_url, knowledge_search],
    system_prompt=CRITIC_AGENT_SYSTEM_PROMPT,
    response_format=CritiqueResult
)