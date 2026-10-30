from pydantic import BaseModel, Field

# Define the incoming request schema using pydantic
class PageContentRequest(BaseModel):
    url:str
    text_snippet:str = Field(..., description="Raw text extracted from the shopping page")

class DetectionReport(BaseModel):
    is_dark_pattern: bool
    pattern_type: str | None = None
    confidence_score: float
    explanation: str





class test:
    pass
