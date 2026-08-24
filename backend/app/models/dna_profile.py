"""DNA Profile Pydantic Models.

Define validation models for DNA profiles and loci data.
"""

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class LocusData(BaseModel):
    """STR Locus data."""

    locus_name: str = Field(..., description="Name of the locus (e.g., TH01, D13S317)")
    allele_1: str = Field(..., description="First allele value", pattern=r"^[0-9]+(\.[0-9]+)?$")
    allele_2: Optional[str] = Field(
        None, description="Second allele value (optional for haploid markers)", pattern=r"^[0-9]+(\.[0-9]+)?$"
    )

    @field_validator("allele_1", "allele_2")
    @classmethod
    def validate_allele(cls, v: Optional[str]) -> Optional[str]:
        """Validate allele format."""
        if v is not None and not v.replace(".", "", 1).isdigit():
            raise ValueError(f"Invalid allele format: {v}")
        return v

    def get_alleles(self) -> List[str]:
        """Get list of alleles."""
        if self.allele_2 is None:
            return [self.allele_1]
        return sorted([self.allele_1, self.allele_2])


class SexMarkers(BaseModel):
    """Sex determination markers."""

    AMEL: List[str] = Field(
        ..., description="Amelogenin marker (X and/or Y)", min_items=1, max_items=2
    )


class ProfileMetadata(BaseModel):
    """DNA Profile metadata."""

    sample_id: str = Field(..., description="Unique sample identifier")
    subject_role: str = Field(
        ..., description="Role of the subject", pattern="^(CHILD|ALLEGED_FATHER|MOTHER)$"
    )
    kit_name: str = Field(..., description="Kit name (e.g., GlobalFiler 24 STR)")
    laboratory_code: Optional[str] = Field(None, description="Laboratory identifier")
    analysis_timestamp: Optional[datetime] = Field(
        None, description="Timestamp of analysis"
    )


class DNAProfileInput(BaseModel):
    """DNA Profile input validation model.

    Aligns with JSON Schema (section 6.1 of cahier des charges).
    """

    profile_metadata: ProfileMetadata
    sex_markers: SexMarkers
    str_loci: List[LocusData] = Field(
        ..., min_items=16, max_items=27, description="STR loci data (16-27 loci)"
    )

    class Config:
        """Pydantic config."""

        json_schema_extra = {
            "example": {
                "profile_metadata": {
                    "sample_id": "NAT-2026-88901",
                    "subject_role": "ALLEGED_FATHER",
                    "kit_name": "GlobalFiler 24 STR",
                    "laboratory_code": "LAB-YAOUNDE-01",
                    "analysis_timestamp": "2026-08-23T08:00:00Z",
                },
                "sex_markers": {"AMEL": ["X", "Y"]},
                "str_loci": [
                    {"locus_name": "D3S1358", "allele_1": "15", "allele_2": "17"},
                    {"locus_name": "vWA", "allele_1": "16", "allele_2": "16"},
                ],
            }
        }


class DNAProfileResponse(BaseModel):
    """DNA Profile response model."""

    id: str = Field(..., description="Profile ID")
    sample_id: str = Field(..., description="Sample ID")
    subject_role: str = Field(..., description="Subject role")
    created_at: datetime = Field(..., description="Creation timestamp")
    encrypted_at_rest: bool = Field(..., description="Whether profile is encrypted")
