"""Unit tests for DNA Profile models and validation."""

import pytest
from datetime import datetime
from app.models.dna_profile import (
    LocusData,
    DNAProfileInput,
    ProfileMetadata,
    SexMarkers,
)


@pytest.mark.unit
class TestLocusData:
    """Tests for LocusData model."""

    def test_locus_data_creation(self):
        """Test basic locus data creation."""
        locus = LocusData(locus_name="TH01", allele_1="7", allele_2="9.3")
        assert locus.locus_name == "TH01"
        assert locus.allele_1 == "7"
        assert locus.allele_2 == "9.3"

    def test_locus_data_haploid(self):
        """Test haploid locus (single allele)."""
        locus = LocusData(locus_name="Y_MARKER", allele_1="12", allele_2=None)
        assert locus.allele_2 is None
        assert locus.get_alleles() == ["12"]

    def test_locus_data_invalid_allele(self):
        """Test rejection of invalid allele format."""
        with pytest.raises(ValueError, match="Invalid allele format"):
            LocusData(locus_name="TH01", allele_1="INVALID")

    def test_locus_data_decimal_allele(self):
        """Test decimal allele values (micro-variants)."""
        locus = LocusData(locus_name="TH01", allele_1="9.3", allele_2="9.1")
        assert locus.allele_1 == "9.3"
        assert locus.allele_2 == "9.1"

    def test_locus_data_get_alleles(self):
        """Test allele extraction and sorting."""
        locus = LocusData(locus_name="D13S317", allele_1="12", allele_2="8")
        alleles = locus.get_alleles()
        assert len(alleles) == 2
        assert alleles == ["8", "12"]  # sorted


@pytest.mark.unit
class TestProfileMetadata:
    """Tests for ProfileMetadata model."""

    def test_profile_metadata_required_fields(self):
        """Test creation with required fields only."""
        meta = ProfileMetadata(
            sample_id="NAT-2026-001",
            subject_role="CHILD",
            kit_name="GlobalFiler 24 STR",
        )
        assert meta.sample_id == "NAT-2026-001"
        assert meta.subject_role == "CHILD"
        assert meta.kit_name == "GlobalFiler 24 STR"

    def test_profile_metadata_with_optional(self):
        """Test creation with optional fields."""
        meta = ProfileMetadata(
            sample_id="NAT-2026-001",
            subject_role="ALLEGED_FATHER",
            kit_name="GlobalFiler 24 STR",
            laboratory_code="LAB-YAOUNDE-01",
            analysis_timestamp=datetime.now(),
        )
        assert meta.laboratory_code == "LAB-YAOUNDE-01"
        assert meta.analysis_timestamp is not None

    def test_profile_metadata_invalid_role(self):
        """Test rejection of invalid subject role."""
        with pytest.raises(ValueError):
            ProfileMetadata(
                sample_id="NAT-2026-001",
                subject_role="INVALID_ROLE",
                kit_name="GlobalFiler 24 STR",
            )

    def test_profile_metadata_valid_roles(self):
        """Test all valid subject roles."""
        for role in ["CHILD", "ALLEGED_FATHER", "MOTHER"]:
            meta = ProfileMetadata(
                sample_id="NAT-2026-001",
                subject_role=role,
                kit_name="GlobalFiler 24 STR",
            )
            assert meta.subject_role == role


@pytest.mark.unit
class TestDNAProfileInput:
    """Tests for DNAProfileInput model."""

    def test_dna_profile_minimal(self):
        """Test creation with minimum required data."""
        profile = DNAProfileInput(
            profile_metadata=ProfileMetadata(
                sample_id="NAT-2026-001",
                subject_role="CHILD",
                kit_name="GlobalFiler 24 STR",
            ),
            sex_markers=SexMarkers(AMEL=["X", "X"]),
            str_loci=[
                LocusData(locus_name="TH01", allele_1="7", allele_2="9")
                for _ in range(16)  # minimum 16 loci
            ],
        )
        assert len(profile.str_loci) == 16

    def test_dna_profile_max_loci(self):
        """Test creation with maximum loci."""
        profile = DNAProfileInput(
            profile_metadata=ProfileMetadata(
                sample_id="NAT-2026-001",
                subject_role="CHILD",
                kit_name="GlobalFiler 24 STR",
            ),
            sex_markers=SexMarkers(AMEL=["X", "X"]),
            str_loci=[
                LocusData(locus_name=f"LOCUS_{i}", allele_1="7", allele_2="9")
                for i in range(27)  # maximum 27 loci
            ],
        )
        assert len(profile.str_loci) == 27

    def test_dna_profile_too_few_loci(self):
        """Test rejection of profile with too few loci."""
        with pytest.raises(ValueError):
            DNAProfileInput(
                profile_metadata=ProfileMetadata(
                    sample_id="NAT-2026-001",
                    subject_role="CHILD",
                    kit_name="GlobalFiler 24 STR",
                ),
                sex_markers=SexMarkers(AMEL=["X", "X"]),
                str_loci=[
                    LocusData(locus_name="TH01", allele_1="7", allele_2="9")
                    for _ in range(10)  # less than minimum
                ],
            )

    def test_dna_profile_too_many_loci(self):
        """Test rejection of profile with too many loci."""
        with pytest.raises(ValueError):
            DNAProfileInput(
                profile_metadata=ProfileMetadata(
                    sample_id="NAT-2026-001",
                    subject_role="CHILD",
                    kit_name="GlobalFiler 24 STR",
                ),
                sex_markers=SexMarkers(AMEL=["X", "X"]),
                str_loci=[
                    LocusData(locus_name=f"LOCUS_{i}", allele_1="7", allele_2="9")
                    for i in range(30)  # more than maximum
                ],
            )

    def test_dna_profile_json_schema_example(self):
        """Test profile creation from JSON schema example."""
        profile_dict = {
            "profile_metadata": {
                "sample_id": "NAT-2026-88901",
                "subject_role": "ALLEGED_FATHER",
                "kit_name": "GlobalFiler 24 STR",
                "laboratory_code": "LAB-YAOUNDE-01",
            },
            "sex_markers": {"AMEL": ["X", "Y"]},
            "str_loci": [
                {"locus_name": "D3S1358", "allele_1": "15", "allele_2": "17"},
                {"locus_name": "vWA", "allele_1": "16", "allele_2": "16"},
                {"locus_name": "D16S539", "allele_1": "11", "allele_2": "12"},
                {"locus_name": "CSF1PO", "allele_1": "10", "allele_2": "11"},
                {"locus_name": "TPOX", "allele_1": "8", "allele_2": "11"},
                {"locus_name": "D8S1179", "allele_1": "13", "allele_2": "14"},
                {"locus_name": "D21S11", "allele_1": "29", "allele_2": "30"},
                {"locus_name": "D18S51", "allele_1": "12", "allele_2": "15"},
                {"locus_name": "D2S441", "allele_1": "10", "allele_2": "11.3"},
                {"locus_name": "D19S433", "allele_1": "13", "allele_2": "14"},
                {"locus_name": "TH01", "allele_1": "9.3", "allele_2": "9.3"},
                {"locus_name": "FGA", "allele_1": "21", "allele_2": "23"},
                {"locus_name": "D22S1045", "allele_1": "15", "allele_2": "16"},
                {"locus_name": "D5S818", "allele_1": "11", "allele_2": "13"},
                {"locus_name": "D13S317", "allele_1": "8", "allele_2": "12"},
                {"locus_name": "D7S820", "allele_1": "10", "allele_2": "10"},
            ],
        }
        profile = DNAProfileInput(**profile_dict)
        assert profile.profile_metadata.sample_id == "NAT-2026-88901"
        assert profile.sex_markers.AMEL == ["X", "Y"]
        assert len(profile.str_loci) == 16
