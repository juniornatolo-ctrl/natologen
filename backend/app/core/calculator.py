"""NatoloGen Core Paternity Calculator.

Implementation of biostatistical calculations for paternity analysis.
Based on ISFG (International Society for Forensic Genetics) standards.

See section 2 of the cahier des charges for mathematical specifications.
"""

import math
from typing import Dict, List, Optional, Tuple

from app.models.dna_profile import DNAProfileInput


class CalculationResult:
    """Result of paternity calculation."""

    def __init__(
        self,
        locus_results: Dict[str, float],
        cpi: float,
        probability_w: float,
        is_father_excluded: bool,
        incompatibility_count: int = 0,
        mutation_flags: Dict[str, bool] = None,
    ):
        """Initialize calculation result.

        Args:
            locus_results: PI (Paternity Index) by locus
            cpi: Combined Paternity Index
            probability_w: Posterior probability of paternity
            is_father_excluded: Whether paternity is excluded
            incompatibility_count: Number of incompatible loci
            mutation_flags: Flags for potential germinal mutations
        """
        self.locus_results = locus_results
        self.cpi = cpi
        self.probability_w = probability_w
        self.is_father_excluded = is_father_excluded
        self.incompatibility_count = incompatibility_count
        self.mutation_flags = mutation_flags or {}

    def to_dict(self) -> Dict:
        """Convert result to dictionary."""
        return {
            "locus_results": self.locus_results,
            "combined_paternity_index": round(self.cpi, 4),
            "probability_w": round(self.probability_w, 6),
            "is_father_excluded": self.is_father_excluded,
            "incompatibility_count": self.incompatibility_count,
            "mutation_flags": self.mutation_flags,
        }


class NatoloGenCalculator:
    """Core paternity calculation engine.

    Implements the mathematical model defined in section 2 of cahier des charges.
    """

    # Default mutation rate per locus per gamete
    DEFAULT_MUTATION_RATE = 0.002

    # Threshold for formal exclusion (>= 3 incompatible loci)
    EXCLUSION_THRESHOLD = 3

    # Population allele frequencies (example data)
    POPULATION_FREQUENCIES = {
        "TH01": {"7": 0.1337, "8": 0.0949, "9": 0.2741, "9.3": 0.2389, "10": 0.2584},
        "D13S317": {
            "8": 0.1909,
            "9": 0.0872,
            "10": 0.0657,
            "11": 0.1776,
            "12": 0.1657,
            "13": 0.1087,
            "14": 0.1222,
        },
        "D7S820": {
            "6": 0.0872,
            "7": 0.1290,
            "8": 0.2233,
            "9": 0.2022,
            "10": 0.1898,
            "11": 0.1359,
            "12": 0.0326,
        },
        "D5S818": {
            "7": 0.0326,
            "8": 0.1141,
            "9": 0.1364,
            "10": 0.1993,
            "11": 0.2259,
            "12": 0.1799,
            "13": 0.1118,
        },
        # Add more loci as needed
    }

    @staticmethod
    def extract_alleles(profile: DNAProfileInput, locus_name: str) -> List[str]:
        """Extract alleles for a given locus.

        Args:
            profile: DNA profile
            locus_name: Name of the locus

        Returns:
            List of alleles (sorted)
        """
        for locus in profile.str_loci:
            if locus.locus_name == locus_name:
                return locus.get_alleles()
        return []

    @staticmethod
    def get_allele_frequency(
        locus_name: str, allele: str, frequencies: Dict[str, float]
    ) -> float:
        """Get frequency of an allele.

        Args:
            locus_name: Name of the locus
            allele: Allele value
            frequencies: Allele frequencies for this locus

        Returns:
            Frequency (default 0.01 if not found)
        """
        return frequencies.get(allele, 0.01)

    @classmethod
    def evaluate_locus(
        cls,
        child_alleles: List[str],
        father_alleles: List[str],
        mother_alleles: List[str],
        mutation_rate: float = DEFAULT_MUTATION_RATE,
    ) -> Tuple[bool, List[str], bool]:
        """Evaluate compatibility at a single locus.

        Args:
            child_alleles: Child alleles
            father_alleles: Father alleles
            mother_alleles: Mother alleles (empty if unknown)
            mutation_rate: Locus-specific mutation rate

        Returns:
            Tuple of (compatible, opa, mutation_flag)
        """
        # Identify obligatory paternal allele (OPA)
        if mother_alleles:
            opa = [a for a in child_alleles if a not in mother_alleles]
            if not opa:
                opa = child_alleles
        else:
            opa = child_alleles

        # Check if father can transmit OPA
        matching_alleles = [a for a in opa if a in father_alleles]
        compatible = len(matching_alleles) > 0
        mutation_flag = not compatible

        return compatible, opa, mutation_flag

    @classmethod
    def calculate_locus_pi(
        cls,
        compatible: bool,
        opa: List[str],
        father_alleles: List[str],
        frequencies: Dict[str, float],
        mutation_rate: float = DEFAULT_MUTATION_RATE,
    ) -> float:
        """Calculate Paternity Index for a single locus.

        Section 2.1.2 of cahier des charges.

        Args:
            compatible: Whether locus is compatible
            opa: Obligatory paternal alleles
            father_alleles: Father's alleles
            frequencies: Allele frequencies
            mutation_rate: Locus mutation rate

        Returns:
            Paternity Index (PI_i)
        """
        if not compatible:
            # Apply mutation model
            target_allele = opa[0] if opa else "unknown"
            freq = cls.get_allele_frequency("", target_allele, frequencies)
            return mutation_rate / freq

        # Calculate PI for compatible locus
        target_allele = [a for a in opa if a in father_alleles][0]
        freq = cls.get_allele_frequency("", target_allele, frequencies)

        # Determine if father is homozygote for target allele
        is_homozygote = len(set(father_alleles)) == 1
        x = 1.0 if is_homozygote else 0.5

        pi = x / freq
        return pi

    @classmethod
    def calculate_paternity(
        cls,
        child_profile: DNAProfileInput,
        father_profile: DNAProfileInput,
        mother_profile: Optional[DNAProfileInput] = None,
        population_freqs: Optional[Dict[str, Dict[str, float]]] = None,
        default_mutation_rate: float = DEFAULT_MUTATION_RATE,
    ) -> CalculationResult:
        """Calculate paternity index and probability.

        Implements the calculation sequence from section 2.2 of cahier des charges.

        Args:
            child_profile: Child DNA profile
            father_profile: Alleged father DNA profile
            mother_profile: Mother DNA profile (optional)
            population_freqs: Allele frequencies by locus
            default_mutation_rate: Default mutation rate

        Returns:
            CalculationResult with CPI and probability W
        """
        if population_freqs is None:
            population_freqs = cls.POPULATION_FREQUENCIES

        locus_results = {}
        cpi = 1.0
        incompatibility_count = 0
        mutation_flags = {}

        # Get all loci from child profile
        for locus in child_profile.str_loci:
            locus_name = locus.locus_name
            child_alleles = locus.get_alleles()
            father_alleles = cls.extract_alleles(father_profile, locus_name)
            mother_alleles = (
                cls.extract_alleles(mother_profile, locus_name)
                if mother_profile
                else []
            )

            if not father_alleles:
                continue

            # Evaluate locus compatibility
            compatible, opa, mutation_flag = cls.evaluate_locus(
                child_alleles, father_alleles, mother_alleles, default_mutation_rate
            )

            # Get frequencies for this locus
            freqs = population_freqs.get(locus_name, {})

            # Calculate PI for this locus
            pi = cls.calculate_locus_pi(
                compatible, opa, father_alleles, freqs, default_mutation_rate
            )

            locus_results[locus_name] = round(pi, 4)
            mutation_flags[locus_name] = mutation_flag

            if mutation_flag:
                incompatibility_count += 1

            # Check for formal exclusion
            if incompatibility_count >= cls.EXCLUSION_THRESHOLD:
                return CalculationResult(
                    locus_results=locus_results,
                    cpi=0.0,
                    probability_w=0.0,
                    is_father_excluded=True,
                    incompatibility_count=incompatibility_count,
                    mutation_flags=mutation_flags,
                )

            cpi *= pi

        # Convert CPI to posterior probability (section 2.1.4)
        # W = CPI / (CPI + 1) with prior P(H1) = 0.5
        probability_w = (cpi / (cpi + 1.0)) * 100.0

        return CalculationResult(
            locus_results=locus_results,
            cpi=round(cpi, 4),
            probability_w=round(probability_w, 6),
            is_father_excluded=False,
            incompatibility_count=incompatibility_count,
            mutation_flags=mutation_flags,
        )
