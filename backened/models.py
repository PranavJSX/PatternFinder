from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# Define the incoming request schema using pydantic
class PageContentRequest(BaseModel):
    url: str
    text_snippet: Optional[str] = Field(
        None, description="Raw text extracted from the shopping page"
    )
    html_content: Optional[str] = Field(
        None, description="Raw HTML for rule-based DOM checking"
    )


class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class TargetElement(BaseModel):
    tag: str
    id: Optional[str] = None
    css_selector: str
    xpath: str
    text_content: Optional[str] = ""
    bounding_box: BoundingBox


class DetectedPattern(BaseModel):
    id: str
    category: str
    pattern_type: str = Field(..., alias="type")
    severity: str
    confidence_score: float
    explanation: str
    target_element: TargetElement
    detection_source: str

    class Config:
        populate_by_name = True


class ReportSummary(BaseModel):
    total_patterns_detected: int
    high_severity_count: int
    medium_severity_count: int
    low_severity_count: int


class DarkPatternReport(BaseModel):
    scanned_url: str
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    deception_score: int = Field(..., ge=0, le=100)
    summary: ReportSummary
    detected_patterns: List[DetectedPattern]
