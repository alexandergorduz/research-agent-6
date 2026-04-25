from pydantic import BaseModel, Field




class PlanSchema(BaseModel):

    request: str = Field(description="Request for the planner agent.")



class ResearchSchema(BaseModel):

    request: str = Field(description="Request for the research agent.")



class CritiqueSchema(BaseModel):

    findings: str = Field(description="The findings for the critique agent.")



class WriteReportSchema(BaseModel):

    filename: str = Field(description="The markdown filename to write the report to with extension .md.")
    content: str = Field(description="The markdown content to write to the report.")