from pydantic import BaseModel, Field
from typing import List, Optional

class SourceContext(BaseModel):
    source: str = Field(..., description="Source of the information")
    content: str = Field(..., description="Relevant extracted content")

class AgentAnswer(BaseModel):
    answer: str = Field(..., description="Final helpful answer to the user")
    key_points: List[str] = Field(
        default_factory=list,
        description="Important bullet points extracted from the analysis"
    )
    trends: Optional[List[str]] = Field(
        default=None,
        description="Detected trends if the question is trend-related"
    )
    sources: Optional[List[SourceContext]] = Field(
        default=None,
        description="Sources used to generate the answer"
    )
