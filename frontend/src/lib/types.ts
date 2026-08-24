/**
 * Type definitions for DNA Profiles
 */

export interface LocusData {
  locus_name: string;
  allele_1: string;
  allele_2?: string | null;
}

export interface ProfileMetadata {
  sample_id: string;
  subject_role: 'CHILD' | 'ALLEGED_FATHER' | 'MOTHER';
  kit_name: string;
  laboratory_code?: string;
  analysis_timestamp?: string;
}

export interface SexMarkers {
  AMEL: ('X' | 'Y')[];
}

export interface DNAProfile {
  profile_metadata: ProfileMetadata;
  sex_markers: SexMarkers;
  str_loci: LocusData[];
}

export interface AnalysisResult {
  locus_results: Record<string, number>;
  combined_paternity_index: number;
  probability_w: number;
  is_father_excluded: boolean;
  incompatibility_count: number;
  mutation_flags: Record<string, boolean>;
}
