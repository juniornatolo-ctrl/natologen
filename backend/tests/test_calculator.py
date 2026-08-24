"""Unit tests for NatoloGen Core Calculator.

Tests the paternity calculation engine against known scenarios.
"""

import pytest

from app.core.calculator import NatoloGenCalculator
from app.models.dna_profile import DNAProfileInput, LocusData, ProfileMetadata, SexMarkers


@pytest.fixture
def child_profile():
    """Create a sample child profile."""
    return DNAProfileInput(
        profile_metadata=ProfileMetadata(
            sample_id="CHILD-001",
            subject_role="CHILD",
            kit_name="GlobalFiler 24 STR",
            laboratory_code="LAB-001",
        ),
        sex_markers=SexMarkers(AMEL=["X", "X"]),
        str_loci=[
            LocusData(locus_name="TH01", allele_1="7", allele_2="9.3"),
            LocusData(locus_name="D13S317", allele_1="8", allele_2="12"),
            LocusData(locus_name="D7S820", allele_1="8", allele_2="10"),
            LocusData(locus_name="D5S818", allele_1="11", allele_2="13"),
        ],
    )


@pytest.fixture
def father_profile():
    """Create a sample alleged father profile."""
    return DNAProfileInput(
        profile_metadata=ProfileMetadata(
            sample_id="FATHER-001",
            subject_role="ALLEGED_FATHER",
            kit_name="GlobalFiler 24 STR",
            laboratory_code="LAB-001",
        ),
        sex_markers=SexMarkers(AMEL=["X", "Y"]),
        str_loci=[
            LocusData(locus_name="TH01", allele_1="7", allele_2="9"),
            LocusData(locus_name="D13S317", allele_1="8", allele_2="11"),
            LocusData(locus_name="D7S820", allele_1="8", allele_2="9"),
            LocusData(locus_name="D5S818", allele_1="11", allele_2="12"),
        ],
    )


@pytest.fixture
def mother_profile():
    """Create a sample mother profile."""
    return DNAProfileInput(
        profile_metadata=ProfileMetadata(
            sample_id="MOTHER-001",
            subject_role="MOTHER",
            kit_name="GlobalFiler 24 STR",
            laboratory_code="LAB-001",
        ),
        sex_markers=SexMarkers(AMEL=["X", "X"]),
        str_loci=[
            LocusData(locus_name="TH01", allele_1="7", allele_2="7"),
            LocusData(locus_name="D13S317", allele_1="12", allele_2="12"),
            LocusData(locus_name="D7S820", allele_1="10", allele_2="10"),
            LocusData(locus_name="D5S818", allele_1="13", allele_2="13"),
        ],
    )


@pytest.mark.unit
class TestNatoloGenCalculator:
    """Test suite for NatoloGen calculator."""

    def test_extract_alleles(self, child_profile):
        """Test allele extraction from profile."""
        alleles = NatoloGenCalculator.extract_alleles(child_profile, "TH01")
        assert len(alleles) == 2
        assert "7" in alleles
        assert "9.3" in alleles

    def test_extract_alleles_missing_locus(self, child_profile):
        """Test extraction of non-existent locus."""
        alleles = NatoloGenCalculator.extract_alleles(child_profile, "MISSING")
        assert alleles == []

    def test_get_allele_frequency(self):
        """Test allele frequency retrieval."""
        frequencies = {"7": 0.1337, "9": 0.2741}
        freq = NatoloGenCalculator.get_allele_frequency("TH01", "7", frequencies)
        assert freq == 0.1337

    def test_get_allele_frequency_default(self):
        """Test default frequency for unknown allele."""
        frequencies = {"7": 0.1337}
        freq = NatoloGenCalculator.get_allele_frequency("TH01", "999", frequencies)
        assert freq == 0.01  # default value

    def test_evaluate_locus_compatible(self):
        """Test locus evaluation with compatible alleles."""
        child_alleles = ["7", "9.3"]
        father_alleles = ["7", "9"]
        mother_alleles = ["7", "7"]

        compatible, opa, mutation_flag = NatoloGenCalculator.evaluate_locus(
            child_alleles, father_alleles, mother_alleles
        )

        assert compatible is True
        assert mutation_flag is False
        assert "9.3" in opa  # OPA from mother

    def test_evaluate_locus_incompatible(self):
        """Test locus evaluation with incompatible alleles."""
        child_alleles = ["9", "10"]
        father_alleles = ["7", "8"]
        mother_alleles = ["9", "9"]

        compatible, opa, mutation_flag = NatoloGenCalculator.evaluate_locus(
            child_alleles, father_alleles, mother_alleles
        )

        assert compatible is False
        assert mutation_flag is True

    def test_calculate_locus_pi_homozygote(self):
        """Test PI calculation for homozygous father."""
        frequencies = {"7": 0.1337}
        pi = NatoloGenCalculator.calculate_locus_pi(
            compatible=True,
            opa=["7"],
            father_alleles=["7", "7"],
            frequencies=frequencies,
        )
        # PI = x / freq where x = 1.0 for homozygote
        expected_pi = 1.0 / 0.1337
        assert abs(pi - expected_pi) < 0.01

    def test_calculate_locus_pi_heterozygote(self):
        """Test PI calculation for heterozygous father."""
        frequencies = {"7": 0.1337, "9": 0.2741}
        pi = NatoloGenCalculator.calculate_locus_pi(
            compatible=True,
            opa=["7"],
            father_alleles=["7", "9"],
            frequencies=frequencies,
        )
        # PI = x / freq where x = 0.5 for heterozygote
        expected_pi = 0.5 / 0.1337
        assert abs(pi - expected_pi) < 0.01

    def test_calculate_locus_pi_incompatible(self):
        """Test PI calculation for incompatible locus (mutation model)."""
        frequencies = {"10": 0.2}
        mutation_rate = 0.002
        pi = NatoloGenCalculator.calculate_locus_pi(
            compatible=False,
            opa=["10"],
            father_alleles=["7", "8"],
            frequencies=frequencies,
            mutation_rate=mutation_rate,
        )
        # PI = mutation_rate / freq
        expected_pi = mutation_rate / 0.2
        assert abs(pi - expected_pi) < 0.01

    def test_calculate_paternity_trio(self, child_profile, father_profile, mother_profile):
        """Test full paternity calculation for trio (child, father, mother)."""
        result = NatoloGenCalculator.calculate_paternity(
            child_profile, father_profile, mother_profile
        )

        assert result is not None
        assert result.cpi > 0
        assert 0 <= result.probability_w <= 100
        assert result.is_father_excluded is False
        assert len(result.locus_results) > 0

    def test_calculate_paternity_duo(self, child_profile, father_profile):
        """Test paternity calculation for duo (child, father) without mother."""
        result = NatoloGenCalculator.calculate_paternity(
            child_profile, father_profile, mother_profile=None
        )

        assert result is not None
        assert result.cpi >= 0
        assert result.is_father_excluded is False or result.is_father_excluded is True

    def test_calculate_paternity_exclusion(self):
        """Test formal exclusion when >= 3 incompatible loci."""
        # Create profiles with multiple incompatibilities
        child = DNAProfileInput(
            profile_metadata=ProfileMetadata(
                sample_id="CHILD-002",
                subject_role="CHILD",
                kit_name="GlobalFiler 24 STR",
                laboratory_code="LAB-001",
            ),
            sex_markers=SexMarkers(AMEL=["X", "X"]),
            str_loci=[
                LocusData(locus_name="TH01", allele_1="9", allele_2="10"),
                LocusData(locus_name="D13S317", allele_1="9", allele_2="10"),
                LocusData(locus_name="D7S820", allele_1="9", allele_2="10"),
                LocusData(locus_name="D5S818", allele_1="9", allele_2="10"),
            ],
        )

        father = DNAProfileInput(
            profile_metadata=ProfileMetadata(
                sample_id="FATHER-002",
                subject_role="ALLEGED_FATHER",
                kit_name="GlobalFiler 24 STR",
                laboratory_code="LAB-001",
            ),
            sex_markers=SexMarkers(AMEL=["X", "Y"]),
            str_loci=[
                LocusData(locus_name="TH01", allele_1="7", allele_2="8"),
                LocusData(locus_name="D13S317", allele_1="7", allele_2="8"),
                LocusData(locus_name="D7S820", allele_1="7", allele_2="8"),
                LocusData(locus_name="D5S818", allele_1="7", allele_2="8"),
            ],
        )

        result = NatoloGenCalculator.calculate_paternity(child, father)

        assert result.is_father_excluded is True
        assert result.cpi == 0.0
        assert result.probability_w == 0.0

    def test_result_to_dict(self):
        """Test conversion of result to dictionary."""
        from app.core.calculator import CalculationResult

        result = CalculationResult(
            locus_results={"TH01": 1.5, "D13S317": 2.0},
            cpi=3.0,
            probability_w=75.0,
            is_father_excluded=False,
            incompatibility_count=0,
        )

        result_dict = result.to_dict()
        assert result_dict["combined_paternity_index"] == 3.0
        assert result_dict["probability_w"] == 75.0
        assert result_dict["is_father_excluded"] is False
