from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, model_validator

class BoundingBox(BaseModel):
    model_config = ConfigDict(extra="allow")

    x: float = 0.0
    y: float = 0.0
    width: float = 0.0
    height: float = 0.0

class TargetElement(BaseModel):
    model_config = ConfigDict(extra="allow")

    tag: str | None = None
    id: str | None = None
    css_selector: str | None = None
    xpath: str | None = None
    text_content: str | None = None
    bounding_box: BoundingBox | None = None

class DetectedPattern(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str = Field(..., min_length=1)
    category: str = Field(..., min_length=1)
    type: str | None = None
    severity: str = Field(..., min_length=1)
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    explanation: str = Field(..., min_length=1)
    target_element: TargetElement
    deception_score: str | None = None

class DetectionSummary(BaseModel):
    model_config = ConfigDict(extra="allow")

    total_patterns_detected: int = Field(..., ge=0)
    high_severity_count: int = Field(..., ge=0)
    medium_severity_count: int = Field(..., ge=0)
    low_severity_count: int = Field(..., ge=0)

    @model_validator(mode="after")
    def check_severity_counts(self) -> "DetectionSummary":

        severity_sum =(
            self.high_severity_count
            + self.medium_severity_count
            + self.low_severity_count
        )
        if self.total_patterns_detected != severity_sum:
            raise ValueError(
                f"summary.total_patterns_detected ({self.total_patterns_detected})"
                f"does not match the sum of severity counts ({severity_sum})"
            )
        return self

class DarkPatternReport(BaseModel):
    model_config = ConfigDict(extra="allow")

    scanned_url: str = Field(..., min_length=1)
    timestamp: datetime
    deception_score: float = Field(..., ge=0, le=100)   
    summary: DetectionSummary
    detected_patterns: list[DetectedPattern] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_summary_consistency(self) -> "DarkPatternReport":
        actual_count = len(self.detected_patterns)
        if self.summary.total_patterns_detected != actual_count:
            raise ValueError(
                f"summary.total_patterns_detected ({self.summary.total_patterns_detected})"
                f"does not match the actual number of detected patterns ({actual_count})"
            )

        high = sum(1 for p in self.detected_patterns if p.severity.lower() == "high")
        med = sum(1 for p in self.detected_patterns if p.severity.lower() == "medium")
        low = sum(1 for p in self.detected_patterns if p.severity.lower() == "low")

        if (
            self.summary.high_severity_count != high
            or self.summary.medium_severity_count != med
            or self.summary.low_severity_count != low
        ):
            raise ValueError (
                f"Severity breakdown mismatch: summary=({self.summary.high_severity_count}, "
                f"{self.summary.medium_severity_count}, {self.summary.low_severity_count}) vs "
                f"actual=({high}, {med}, {low})"
            )
        return self

class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="allow")
    status: Literal ["ok"]

