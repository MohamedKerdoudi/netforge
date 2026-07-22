-- ============================================
-- HackHire - Schéma PostgreSQL
-- Création des tables pour l'application
-- de gestion de rounds d'inspection
-- ============================================

-- 1. Techniciens (authentification)
CREATE TABLE IF NOT EXISTS technicians (
    id SERIAL PRIMARY KEY,
    matricule VARCHAR(20) UNIQUE NOT NULL,
    name VARCHAR(100) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'technician'
);
CREATE INDEX idx_technicians_matricule ON technicians(matricule);

-- 2. Assets (machines/équipements)
CREATE TABLE IF NOT EXISTS assets (
    id VARCHAR(20) PRIMARY KEY,
    tag VARCHAR(20) NOT NULL,
    type VARCHAR(50) NOT NULL,
    location VARCHAR(200) NOT NULL,
    criticality VARCHAR(10) NOT NULL,
    thresholds JSON NOT NULL
);

-- 3. Rounds (tournées d'inspection)
CREATE TABLE IF NOT EXISTS rounds (
    id VARCHAR(20) PRIMARY KEY,
    date DATE NOT NULL,
    technician_id INTEGER REFERENCES technicians(id) ON DELETE SET NULL,
    technician_name VARCHAR(100) NOT NULL,
    status VARCHAR(20) NOT NULL,
    load DOUBLE PRECISION NOT NULL,
    duration_min DOUBLE PRECISION
);

-- 4. Round_Assets (association tournées ↔ machines)
CREATE TABLE IF NOT EXISTS round_assets (
    round_id VARCHAR(20) NOT NULL REFERENCES rounds(id) ON DELETE CASCADE,
    asset_id VARCHAR(20) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    covered BOOLEAN NOT NULL DEFAULT FALSE,
    PRIMARY KEY (round_id, asset_id)
);

-- 5. Readings (relevés de mesures)
CREATE TABLE IF NOT EXISTS readings (
    id VARCHAR(20) PRIMARY KEY,
    asset_id VARCHAR(20) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    round_id VARCHAR(20) NOT NULL REFERENCES rounds(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    value DOUBLE PRECISION,
    value_text VARCHAR(50),
    unit VARCHAR(10),
    timestamp TIMESTAMP NOT NULL,
    load DOUBLE PRECISION,
    is_error VARCHAR(10)
);
CREATE INDEX idx_readings_asset_id ON readings(asset_id);
CREATE INDEX idx_readings_round_id ON readings(round_id);
CREATE INDEX idx_readings_type ON readings(type);

-- 6. Anomalies (détections d'anomalies)
CREATE TABLE IF NOT EXISTS anomalies (
    id VARCHAR(20) PRIMARY KEY,
    reading_id VARCHAR(20) NOT NULL REFERENCES readings(id) ON DELETE CASCADE,
    asset_id VARCHAR(20) NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    round_id VARCHAR(20) NOT NULL REFERENCES rounds(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    value DOUBLE PRECISION,
    severity VARCHAR(10) NOT NULL,
    rule VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP NOT NULL
);
CREATE INDEX idx_anomalies_reading_id ON anomalies(reading_id);
CREATE INDEX idx_anomalies_asset_id ON anomalies(asset_id);
CREATE INDEX idx_anomalies_severity ON anomalies(severity);

-- ============================================
-- Commandes pour créer la base et l'utilisateur
-- (à exécuter dans psql avant ce script)
-- ============================================
-- CREATE USER hackhire WITH PASSWORD 'hackhire';
-- CREATE DATABASE hackhire OWNER hackhire;
-- \c hackhire
-- \i scripts/schema.sql
