# HackHire — Application de Gestion de Rounds d'Inspection

Application tablette pour les techniciens de maintenance dans l'industrie lourde (mines, cimenteries, centrales, plateformes pétrolières).

## Stack Technique

- **Frontend** : React 18 + Vite (mobile-first / tablette)
- **Backend** : Python FastAPI + SQLAlchemy + Pydantic + Alembic
- **Base de données** : PostgreSQL (local, natif)
- **Authentification** : JWT (python-jose) + bcrypt (passlib)

## Prérequis

- Python 3.10+
- Node.js 18+
- PostgreSQL 14+ installé localement
- npm ou yarn

## Installation PostgreSQL

```bash
# Connexion à PostgreSQL en tant qu'admin
psql -U postgres

# Création de la base de données et de l'utilisateur
CREATE USER hackhire WITH PASSWORD 'hackhire';
CREATE DATABASE hackhire OWNER hackhire;
GRANT ALL PRIVILEGES ON DATABASE hackhire TO hackhire;

\q
```

## Configuration

### Backend

```bash
cd backend

# Copier le fichier d'exemple
cp .env.example .env
# Éditer .env si nécessaire (les valeurs par défaut correspondent au setup ci-dessus)

# Créer l'environnement virtuel
python -m venv venv

# Activer (Windows PowerShell)
venv\Scripts\Activate.ps1

# Activer (Linux/macOS)
# source venv/bin/activate

# Installer les dépendances
pip install -r requirements.txt

# Lancer les migrations Alembic
alembic upgrade head

# Importer les données réelles
# (placez db.json et readings.csv dans D:/Download/ ou modifiez le script)
python scripts/import_data.py

# Lancer le serveur
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

L'API est disponible sur `http://localhost:8000`.
Documentation interactive : `http://localhost:8000/docs`

### Frontend

```bash
cd frontend

# Copier le fichier d'exemple
cp .env.example .env

# Installer les dépendances
npm install

# Lancer le serveur de développement
npm run dev
```

L'application est disponible sur `http://localhost:5173`.

## Identifiants de Démonstration

| Matricule | Mot de passe | Rôle |
|-----------|-------------|------|
| `TECH-001` | `Technicien2024!` | Technicien |

Les techniciens existants dans les données (R. Haddad, Y. Bennani, etc.) sont également importés avec le mot de passe par défaut `Technicien2024!` (matricules : `TECH-001` à `TECH-004`).

## Architecture du Projet

```
backend/
├── app/
│   ├── main.py              # Entrypoint FastAPI
│   ├── config.py            # Configuration (.env)
│   ├── database.py          # SQLAlchemy engine + session
│   ├── models/              # Modèles SQLAlchemy
│   │   ├── technician.py
│   │   ├── asset.py
│   │   ├── round.py
│   │   ├── round_asset.py
│   │   ├── reading.py
│   │   └── anomaly.py
│   ├── schemas/             # Schémas Pydantic
│   ├── routers/             # Routes API REST
│   │   ├── auth.py
│   │   ├── assets.py
│   │   ├── rounds.py
│   │   ├── readings.py
│   │   ├── anomalies.py
│   │   └── sync.py
│   ├── services/            # Logique métier
│   │   ├── auth.py
│   │   ├── anomaly_detector.py
│   │   ├── prioritizer.py
│   │   └── sync.py
│   ├── repositories/        # Accès aux données
│   └── middleware/           # Auth JWT
├── alembic/                 # Migrations
├── scripts/
│   └── import_data.py       # Import des données réelles
├── requirements.txt
└── .env.example

frontend/
├── src/
│   ├── main.jsx
│   ├── App.jsx
│   ├── api/client.js        # Client HTTP avec gestion JWT
│   ├── store/               # Auth + sync stores
│   ├── hooks/               # useAuth, useOffline
│   ├── pages/
│   │   ├── Login.jsx        # Page 1: Connexion
│   │   ├── TourPage.jsx     # Page 2: Tournée du jour
│   │   ├── ReadingForm.jsx  # Page 3: Saisie relevé
│   │   └── AnomaliesPage.jsx# Page 4: Anomalies
│   ├── components/          # NavBar, AssetCard, etc.
│   ├── services/
│   │   └── offlineDb.js     # IndexedDB hors ligne
│   └── styles/index.css
└── package.json
```

## Fonctionnalités

### Backend (API REST)
- `POST /auth/login` — Authentification JWT
- `GET /assets` — Liste des machines
- `GET /rounds` — Liste des tournées
- `GET /rounds/{id}/prioritize` — Priorisation des machines par risque
- `GET /readings?assetId=&type=&roundId=` — Relevés avec filtres
- `POST /readings` — Création d'un relevé avec détection d'anomalie
- `GET /anomalies?severity=&assetId=` — Anomalies filtrables
- `POST /sync` — Synchronisation batch des relevés hors ligne

### Détection d'Anomalies
1. **Seuil brut** : valeur > max défini dans les thresholds → anomalie **blocante**
2. **Seuil ajusté** : valeur > max × (1 - charge/100 × 0.1 × coeff_criticite) → anomalie **avertissement**
3. **Dérive lente** : moyenne mobile sur les 20 derniers relevés, alerte si écart > 15%

### Frontend (4 pages)
1. **Login** — Formulaire matricule + mot de passe
2. **Tournée du jour** — Machines triées par risque, statut inspection
3. **Saisie de relevé** — Formulaire par type de mesure, feedback immédiat
4. **Anomalies** — Liste filtrable par sévérité et machine

### Mode Hors Ligne
- Relevés stockés dans IndexedDB
- Synchronisation automatique au retour du réseau
- Indicateur visuel de statut de connexion

## Endpoints API

| Méthode | Route | Auth | Description |
|---------|-------|------|-------------|
| POST | `/auth/login` | Non | Connexion |
| GET | `/assets` | Oui | Liste des machines |
| GET | `/rounds` | Oui | Liste des tournées |
| GET | `/rounds/{id}/prioritize` | Oui | Priorisation |
| GET | `/readings` | Oui | Relevés (filtrés) |
| POST | `/readings` | Oui | Nouveau relevé |
| GET | `/anomalies` | Oui | Anomalies (filtrées) |
| POST | `/sync` | Oui | Sync batch |
| GET | `/health` | Non | Health check |

## Rapport d'Incohérences dans les Données Fournies

### Problèmes Identifiés et Traitements

| # | Incohérence | Détection | Traitement |
|---|---|---|---|
| 1 | **Unités température inconsistantes** | 3 notations différentes : `°C` (1209 occurrences), `degC` (93), `C` (107) | Normalisation automatique en `°C` dans `scripts/import_data.py` |
| 2 | **Valeur `err` (erreur capteur)** | 12 relevés avec chaîne `"err"` au lieu d'une valeur numérique | Importé comme `value=NULL` avec `is_error='err'` pour traçabilité |
| 3 | **Valeur `N/A`** | 4 relevés (température/vibration) avec `"N/A"` | Importé comme `value=NULL` avec `is_error='N/A'` |
| 4 | **Valeurs vides pour type `visual`** | 36 relevés visuels avec `value=""` (le "ok" est implicite) | `value=NULL`, `unit=NULL`, `value_text` extrait du CSV |
| 5 | **IDs dupliqués (`-DUP`)** | 32 relevés comme `RD-00831-DUP` dans les deux sources (db.json + CSV) | Importés avec leur ID original unique (clé primaire SQL) |
| 6 | **Techniciens en texte libre** | 4 noms distincts dans `rounds[].technician` (R. Haddad, Y. Bennani, K. Ouazzani, S. El Amrani) | Table `technicians` créée ; association via `technician_id` dans `rounds` ; noms originaux conservés dans `technician_name` |
| 7 | **Readings sans value mais avec unit** | Type `visual` : 1415 relevés avec `unit=""` et `value=""` | Traité correctement via `value_text` pour les valeurs non-numériques |
| 8 | **Aucun lien explicite readings→anomalies dans db.json** | Le db.json contient les deux collections séparément | Le script importe les anomalies existantes ; le détecteur backend génère les nouvelles anomalies liées aux readings |
