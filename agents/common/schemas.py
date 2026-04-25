from typing import Optional
from pydantic import BaseModel, Field




class WebSearchSchema(BaseModel):

    query: str = Field(description="The query to search the web for.")
    max_results: Optional[int] = Field(default=3, description="The maximum number of results to return.")



class ReadUrlSchema(BaseModel):

    url: str = Field(description="The URL to read the content from.")



class KnowledgeSearchSchema(BaseModel):

    query: str = Field(description="The query to search the knowledge base for.")