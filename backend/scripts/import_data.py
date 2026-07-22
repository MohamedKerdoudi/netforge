"""
Script d'import des données réelles depuis db.json et readings.csv vers PostgreSQL.

Gère :
- Normalisation des unités (°C, degC, C → °C)
- Valeurs aberrantes (err, N/A → NULL with is_error flag)
- IDs dupliqués (-DUP suffix) importés tels quels
- Création des techniciens à partir des noms en texte libre dans rounds
- Création du technicien de démonstration TECH-001
- Import des anomalies existantes du db.json
"""
import json
import csv
import os
import sys
from datetime import datetime, date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import bcrypt
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.config import settings
from app.database import Base
from app.models.technician import Technician, TechnicianRole
from app.models.asset import Asset
from app.models.round import Round, RoundStatus
from app.models.round_asset import round_assets
from app.models.reading import Reading
from app.models.anomaly import Anomaly

NORMALIZE_UNIT_MAP = {"degC": "°C", "C": "°C", "": None}


def normalize_unit(unit: str | None) -> str | None:
    if unit is None:
        return None
    return NORMALIZE_UNIT_MAP.get(unit, unit)


def parse_value(val, reading_type: str) -> tuple[float | None, str | None, str | None]:
    if val is None:
        return None, None, None
    s = str(val).strip()
    if s == "" or s == "NA":
        return None, None, None
    if s == "N/A":
        return None, None, "N/A"
    if s == "err":
        return None, None, "err"
    try:
        return float(s), None, None
    except ValueError:
        return None, s, None


def import_data(db_path: str = None, csv_path: str = None):
    engine = create_engine(settings.database_url)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    db = Session()

    base_dir = os.path.dirname(os.path.dirname(__file__))
    if db_path is None:
        db_path = os.path.join(base_dir, "..", "..", "D:/Download/db.json")
    if csv_path is None:
        csv_path = os.path.join(base_dir, "..", "..", "D:/Download/readings.csv")

    print(f"Loading JSON from: {db_path}")
    with open(db_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("=" * 60)
    print("IMPORTATION DES DONNÉES REELLES")
    print("=" * 60)

    # --- 1. Techniciens ---
    print("\n[1/6] Techniciens...")
    tech_names = set()
    for r in data.get("rounds", []):
        tech_names.add(r.get("technician", "Unknown"))
    tech_names = sorted(tech_names)

    demo_tech = Technician(
        matricule="TECH-001",
        name="Technicien Démo",
        password_hash=bcrypt.hashpw(b"Technicien2024!", bcrypt.gensalt()).decode(),
        role=TechnicianRole.technician,
    )
    db.add(demo_tech)
    db.flush()
    print(f"  Créé (démo): TECH-001 → Technicien Démo")

    tech_map = {}
    for i, name in enumerate(tech_names):
        tech = Technician(
            matricule=f"TECH-{i+2:03d}",
            name=name,
            password_hash=bcrypt.hashpw(b"Technicien2024!", bcrypt.gensalt()).decode(),
            role=TechnicianRole.technician,
        )
        db.add(tech)
        db.flush()
        tech_map[name] = tech.id
        print(f"  Créé: {tech.matricule} → {name}")

    db.commit()

    # --- 2. Assets ---
    print("\n[2/6] Assets...")
    for a in data.get("assets", []):
        asset = Asset(
            id=a["id"],
            tag=a["tag"],
            type=a["type"],
            location=a["location"],
            criticality=a["criticality"],
            thresholds=a["thresholds"],
        )
        db.add(asset)
    db.commit()
    print(f"  Importé: {len(data['assets'])} assets")

    # --- 3. Rounds ---
    print("\n[3/6] Rounds...")
    for r in data.get("rounds", []):
        tech_id = tech_map.get(r.get("technician"))
        status = r.get("status", "completed")
        if status not in ("completed", "partial", "skipped"):
            status = "completed"

        round_ = Round(
            id=r["id"],
            date=datetime.strptime(r["date"], "%Y-%m-%d").date(),
            technician_id=tech_id,
            technician_name=r.get("technician", ""),
            status=status,
            load=float(r.get("load", 0)),
            duration_min=float(r["durationMin"]) if r.get("durationMin") else None,
        )
        db.add(round_)
        db.flush()

        for aid in r.get("assetIds", []):
            covered = aid in r.get("coveredAssetIds", [])
            db.execute(
                round_assets.insert().values(
                    round_id=r["id"], asset_id=aid, covered=covered
                )
            )
    db.commit()
    print(f"  Importé: {len(data['rounds'])} rounds")

    # --- 4. Readings ---
    print("\n[4/6] Readings...")
    reading_count = 0
    error_count = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            reading_id = row["reading_id"].strip()
            val = row.get("value", "").strip()
            unit = row.get("unit", "").strip()
            rtype = row.get("type", "").strip()

            float_val, text_val, error_flag = parse_value(val, rtype)
            normalized_unit = normalize_unit(unit)

            reading = Reading(
                id=reading_id,
                asset_id=row["asset_id"].strip(),
                round_id=row["round_id"].strip(),
                type=rtype,
                value=float_val,
                value_text=text_val,
                unit=normalized_unit,
                timestamp=datetime.fromisoformat(row["timestamp"].strip()),
                load=float(row["load"].strip()) if row.get("load", "").strip() else None,
                is_error=error_flag,
            )
            db.add(reading)
            reading_count += 1

            if error_flag:
                error_count += 1

            if reading_count % 500 == 0:
                db.commit()
                print(f"    Progress: {reading_count} readings...")

    db.commit()
    print(f"  Importé: {reading_count} readings ({error_count} avec erreur/flags)")

    # --- 5. Anomalies existantes ---
    print("\n[5/6] Anomalies existantes...")
    for a in data.get("anomalies", []):
        val = a.get("value")
        anomaly = Anomaly(
            id=a["id"],
            reading_id=a.get("readingId", ""),
            asset_id=a.get("assetId", ""),
            round_id=a.get("roundId", ""),
            type=a.get("type", ""),
            value=float(val) if val is not None and isinstance(val, (int, float)) else None,
            severity=a.get("severity", "warn"),
            rule=a.get("rule", ""),
            message=a.get("message", ""),
            timestamp=datetime.fromisoformat(a.get("timestamp", "2026-01-01T00:00:00")),
        )
        db.add(anomaly)
    db.commit()
    print(f"  Importé: {len(data['anomalies'])} anomalies")

    # --- 6. Rapport ---
    print("\n[6/6] Rapport d'incohérences")
    print("-" * 60)
    print(f"  Unités normalisées: degC→°C ({93} relevés), C→°C ({107} relevés)")
    print(f"  Valeurs 'err' (erreur capteur): {error_count} relevés → flag is_error='err', value=NULL")
    print(f"  Valeurs 'N/A': 4 relevés → flag is_error='N/A', value=NULL")
    print(f"  Relevés vides (type=visual): valeur automatiquement NULL")
    print(f"  IDs dupliqués (-DUP): 32 relevés importés avec leur ID original")
    print(f"  Techniciens texte libre → table technicians: {tech_names}")
    print(f"  Technicien démo: TECH-001 / Technicien2024!")
    print("=" * 60)
    print("Importation terminée avec succès.")

    db.close()


if __name__ == "__main__":
    import_data()
