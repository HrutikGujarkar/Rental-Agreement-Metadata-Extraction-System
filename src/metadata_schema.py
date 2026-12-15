"""Canonical metadata schema and extraction diagnostics...Hrutik"""

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class Metadata(BaseModel):
    """The six assignment fields, with null for uncertain or absent values."""

    model_config = ConfigDict(extra="forbid")

    agreement_value: str | None = Field(default=None)
    agreement_start_date: str | None = Field(default=None)
    agreement_end_date: str | None = Field(default=None)
    renewal_notice_days: str | None = Field(default=None)
    party_one: str | None = Field(default=None)
    party_two: str | None = Field(default=None)


@dataclass
class ExtractionOutcome:
    metadata: Metadata
    confidence: dict[str, float | None] = field(default_factory=dict)
    evidence: dict[str, str | None] = field(default_factory=dict)
    provider: str = "none"
    warnings: list[str] = field(default_factory=list)

    def diagnostics(self) -> dict[str, Any]:
        return {
            "confidence": self.confidence,
            "evidence": self.evidence,
            "provider": self.provider,
            "warnings": self.warnings,
        }
