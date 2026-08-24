-- NatoloGen Database Initialization Script
-- PostgreSQL 16

-- Enable extensions
CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS uuid-ossp;

-- Users table
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    username TEXT NOT NULL UNIQUE,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL DEFAULT 'operator',
    password_hash TEXT NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);

-- Populations table
CREATE TABLE populations (
    id BIGSERIAL PRIMARY KEY,
    name TEXT NOT NULL UNIQUE,
    region TEXT NOT NULL,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_populations_name ON populations(name);

-- Locus catalog
CREATE TABLE locus_catalog (
    id BIGSERIAL PRIMARY KEY,
    locus_name TEXT NOT NULL UNIQUE,
    mutation_rate NUMERIC(8,6) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_locus_catalog_name ON locus_catalog(locus_name);

-- Allele frequencies
CREATE TABLE allele_frequencies (
    id BIGSERIAL PRIMARY KEY,
    population_id BIGINT NOT NULL REFERENCES populations(id),
    locus_id BIGINT NOT NULL REFERENCES locus_catalog(id),
    allele_value TEXT NOT NULL,
    frequency NUMERIC(12,10) NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    UNIQUE(population_id, locus_id, allele_value)
);

CREATE INDEX idx_allele_frequencies_population ON allele_frequencies(population_id);
CREATE INDEX idx_allele_frequencies_locus ON allele_frequencies(locus_id);

-- DNA Profiles
CREATE TABLE dna_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    sample_id VARCHAR(64) UNIQUE NOT NULL,
    subject_role VARCHAR(20) CHECK (subject_role IN ('CHILD', 'ALLEGED_FATHER', 'MOTHER')),
    loci_data JSONB NOT NULL,
    encrypted_at_rest BOOLEAN NOT NULL DEFAULT TRUE,
    created_by_user_id BIGINT REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    CONSTRAINT check_str_loci_exists CHECK (loci_data ? 'str_loci')
);

CREATE INDEX idx_dna_profiles_sample_id ON dna_profiles(sample_id);
CREATE INDEX idx_dna_profiles_loci_data ON dna_profiles USING GIN (loci_data);
CREATE INDEX idx_dna_profiles_created_by ON dna_profiles(created_by_user_id);

-- Analysis Sessions
CREATE TABLE analysis_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    created_by_user_id BIGINT REFERENCES users(id),
    child_profile_id UUID NOT NULL REFERENCES dna_profiles(id),
    father_profile_id UUID REFERENCES dna_profiles(id),
    mother_profile_id UUID REFERENCES dna_profiles(id),
    population_id BIGINT NOT NULL REFERENCES populations(id),
    algorithm_version TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    run_hash TEXT,
    audit_hash TEXT,
    created_by TEXT,
    validated_by TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_analysis_sessions_child_profile ON analysis_sessions(child_profile_id);
CREATE INDEX idx_analysis_sessions_status ON analysis_sessions(status);
CREATE INDEX idx_analysis_sessions_created_by ON analysis_sessions(created_by_user_id);

-- Analysis Results
CREATE TABLE analysis_results (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES analysis_sessions(id),
    combined_cpi NUMERIC(30,10) NOT NULL,
    probability_w NUMERIC(8,6) NOT NULL,
    result_json JSONB NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_analysis_results_session ON analysis_results(session_id);

-- Analysis Logs (WORM - Write Once Read Many)
CREATE TABLE analysis_logs (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES analysis_sessions(id),
    event_type TEXT NOT NULL,
    event_detail JSONB,
    actor_user_id BIGINT REFERENCES users(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_analysis_logs_session ON analysis_logs(session_id);
CREATE INDEX idx_analysis_logs_event_type ON analysis_logs(event_type);
CREATE INDEX idx_analysis_logs_created_at ON analysis_logs(created_at);

-- Sequencer Imports
CREATE TABLE sequencer_imports (
    id BIGSERIAL PRIMARY KEY,
    source_format TEXT NOT NULL,
    instrument_id TEXT,
    qc_status TEXT NOT NULL DEFAULT 'pending',
    file_hash TEXT NOT NULL,
    storage_path TEXT NOT NULL,
    imported_by TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_sequencer_imports_qc_status ON sequencer_imports(qc_status);

-- Normalization Jobs
CREATE TABLE normalization_jobs (
    id BIGSERIAL PRIMARY KEY,
    sequencer_import_id BIGINT NOT NULL REFERENCES sequencer_imports(id),
    status TEXT NOT NULL DEFAULT 'pending',
    normalized_payload JSONB,
    resulting_profile_id UUID REFERENCES dna_profiles(id),
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_normalization_jobs_status ON normalization_jobs(status);

-- AI Reports
CREATE TABLE ai_reports (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID NOT NULL REFERENCES analysis_sessions(id),
    claude_summary TEXT,
    prompt_hash TEXT NOT NULL,
    response_hash TEXT NOT NULL,
    created_at TIMESTAMP NOT NULL DEFAULT NOW()
);

CREATE INDEX idx_ai_reports_session ON ai_reports(session_id);

-- Insert sample data for development
INSERT INTO populations (name, region, description) VALUES
    ('FBI CODIS', 'USA', 'FBI CODIS allele frequencies'),
    ('STRaf', 'Global', 'STRaf global population frequencies'),
    ('Local', 'Cameroon', 'Local Cameroonian population');

INSERT INTO locus_catalog (locus_name, mutation_rate) VALUES
    ('D3S1358', 0.002),
    ('vWA', 0.002),
    ('D16S539', 0.002),
    ('CSF1PO', 0.002),
    ('TPOX', 0.002),
    ('TH01', 0.003),
    ('D8S1179', 0.002),
    ('D21S11', 0.002),
    ('D18S51', 0.002),
    ('D2S441', 0.002),
    ('D19S433', 0.002),
    ('FGA', 0.002),
    ('D22S1045', 0.002),
    ('D5S818', 0.002),
    ('D13S317', 0.002),
    ('D7S820', 0.002),
    ('SE33', 0.003),
    ('D10S1248', 0.002),
    ('D1S1656', 0.002),
    ('D12S391', 0.002),
    ('D2S1338', 0.002),
    ('Penta E', 0.003),
    ('Penta D', 0.003),
    ('D6S1043', 0.002);

INSERT INTO users (username, email, role, password_hash) VALUES
    ('admin', 'admin@natologen.local', 'admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5YmMxSUaqvlJm');

-- Create audit function
CREATE OR REPLACE FUNCTION log_analysis_event()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO analysis_logs (session_id, event_type, event_detail, created_at)
    VALUES (NEW.id, 'created', row_to_json(NEW), NOW());
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER analysis_sessions_audit
AFTER INSERT ON analysis_sessions
FOR EACH ROW
EXECUTE FUNCTION log_analysis_event();
