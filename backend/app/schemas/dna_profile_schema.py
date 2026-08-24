"""JSON Schema for DNA Profile Validation.

Defines JSON Schema Draft-07 for DNA profile validation.
Aligns with section 6.2 of the cahier des charges.
"""

DNA_PROFILE_JSON_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "NatoloGenDNAProfile",
    "type": "object",
    "required": ["profile_metadata", "sex_markers", "str_loci"],
    "properties": {
        "profile_metadata": {
            "type": "object",
            "required": ["sample_id", "subject_role", "kit_name"],
            "properties": {
                "sample_id": {"type": "string"},
                "subject_role": {
                    "type": "string",
                    "enum": ["CHILD", "ALLEGED_FATHER", "MOTHER"],
                },
                "kit_name": {"type": "string"},
                "laboratory_code": {"type": "string"},
                "analysis_timestamp": {"type": "string", "format": "date-time"},
            },
        },
        "sex_markers": {
            "type": "object",
            "required": ["AMEL"],
            "properties": {
                "AMEL": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["X", "Y"]},
                    "minItems": 1,
                    "maxItems": 2,
                },
                "Y_INDEL": {
                    "type": "array",
                    "items": {"type": "integer"},
                },
            },
        },
        "str_loci": {
            "type": "array",
            "minItems": 16,
            "maxItems": 27,
            "items": {
                "type": "object",
                "required": ["locus_name", "allele_1"],
                "properties": {
                    "locus_name": {"type": "string"},
                    "allele_1": {
                        "type": "string",
                        "pattern": "^[0-9]+(\\.[0-9]+)?$",
                    },
                    "allele_2": {
                        "type": ["string", "null"],
                        "pattern": "^[0-9]+(\\.[0-9]+)?$",
                    },
                },
            },
        },
    },
}
