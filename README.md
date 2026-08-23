# NatoloGen

Plateforme de Génétique Forensique & Calcul de Paternité

## 📋 Description

NatoloGen est une plateforme logicielle industrielle et hautement sécurisée permettant d'automatiser :
- L'importation de profils STR ADN (24 loci)
- Le calcul des rapports de vraisemblance (Likelihood Ratios — LR)
- L'indice de paternité combiné (CPI)
- La probabilité de paternité (W)

## 🎯 Objectifs

✅ Gestion sécurisée et chiffrée des profils ADN  
✅ Calcul déterministe et auditable des indices de paternité  
✅ Validation stricte des profils ADN entrants (JSON Schema)  
✅ Traçabilité complète avec audit WORM  
✅ Conformité ISO/IEC 17025 et RGPD  
✅ Performance < 50 ms par analyse trio (24 loci)  

## 📦 Stack Technologique

| Couche | Technologie | Justification |
|--------|-------------|---------------|
| **Frontend** | Next.js 14 + React + TailwindCSS | SSR, typage fort, écosystème mature |
| **API** | FastAPI (Python) | Validation Pydantic, async natif, OpenAPI |
| **Moteur de calcul** | Python/Pydantic ou Rust | Déterministe, versionné |
| **Base de données** | PostgreSQL 16 + pgcrypto | Chiffrement colonne, JSONB natif |
| **Cache** | Redis v7 | Fréquences alléliques, sessions, rate-limiting |
| **Stockage objets** | MinIO | Archivage PDF/A et fichiers bruts |
| **Conteneurisation** | Docker / Docker Compose | Isolation et reproductibilité |
| **IA (optionnelle)** | Claude API | Résumés, explications, assistance opérateur |

## 📂 Structure du Projet

```
natologen/
├── backend/                      # API et moteur de calcul
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py              # Point d'entrée FastAPI
│   │   ├── config.py            # Configuration de l'application
│   │   ├── auth/                # Module authentification & JWT
│   │   ├── core/                # Moteur de calcul (core engine)
│   │   ├── api/                 # Endpoints REST
│   │   ├── grpc_service/        # Services gRPC
│   │   ├── repositories/        # Accès base de données
│   │   ├── models/              # Modèles Pydantic
│   │   ├── schemas/             # Schémas JSON Schema
│   │   ├── ingestion/           # Module ingestion séquenceur
│   │   ├── ai_assistant/        # Assistant Claude (optionnel)
│   │   └── utils/               # Utilitaires (chiffrement, audit)
│   ├── tests/                   # Tests unitaires et d'intégration
│   ├── migrations/              # Migrations Alembic
│   ├── requirements.txt         # Dépendances Python
│   ├── pyproject.toml           # Configuration Pydantic/Poetry
│   └── Dockerfile              # Conteneur backend
│
├── frontend/                    # Interface web Next.js
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   ├── dashboard/
│   │   ├── profiles/
│   │   ├── sessions/
│   │   ├── reports/
│   │   └── admin/
│   ├── components/
│   ├── lib/
│   ├── public/
│   ├── styles/
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.ts
│   └── Dockerfile
│
├── infrastructure/              # Configuration infra
│   ├── docker-compose.yml       # Services (PostgreSQL, Redis, MinIO)
│   ├── nginx.conf               # Reverse proxy
│   ├── postgres-init.sql        # Schéma base de données
│   └── .env.example
│
├── docs/                        # Documentation
│   ├── ARCHITECTURE.md          # Architecture détaillée
│   ├── INSTALLATION.md          # Guide d'installation
│   ├── API.md                   # Spécification API
│   ├── SECURITY.md              # Exigences de sécurité
│   ├── TESTING.md               # Stratégie de tests
│   └── specs/                   # Spécifications détaillées
│       ├── mathematical_model.md
│       ├── json_schema.md
│       └── database_model.md
│
├── .github/
│   ├── workflows/               # Workflows CI/CD
│   │   ├── tests.yml
│   │   ├── security.yml
│   │   └── deploy.yml
│   └── PULL_REQUEST_TEMPLATE.md
│
├── .gitignore
├── .dockerignore
├── LICENSE
└── README.md                    # Ce fichier
```

## 🚀 Démarrage Rapide

### Prérequis
- Docker & Docker Compose
- Python 3.11+
- Node.js 18+

### Installation

1. **Cloner le dépôt**
   ```bash
   git clone https://github.com/juniornatolo-ctrl/natologen.git
   cd natologen
   ```

2. **Lancer les services avec Docker Compose**
   ```bash
   cd infrastructure
   docker-compose up -d
   ```

3. **Initialiser la base de données**
   ```bash
   docker-compose exec postgres psql -U natologen_user -d natologen_db -f /docker-entrypoint-initdb.d/postgres-init.sql
   ```

4. **Démarrer le backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

5. **Démarrer le frontend**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

L'application est accessible sur `http://localhost:3000`

## 📚 Documentation

- [Architecture Technique](./docs/ARCHITECTURE.md)
- [Installation Complète](./docs/INSTALLATION.md)
- [Spécification API REST & gRPC](./docs/API.md)
- [Exigences de Sécurité](./docs/SECURITY.md)
- [Stratégie de Tests](./docs/TESTING.md)
- [Modèle Mathématique](./docs/specs/mathematical_model.md)
- [Schéma JSON](./docs/specs/json_schema.md)
- [Modèle de Données](./docs/specs/database_model.md)

## 🧪 Tests

```bash
cd backend
pytest tests/ -v --cov=app --cov-report=html
```

## 🔐 Sécurité

- Authentification JWT avec durée de vie courte
- Chiffrement TLS 1.3 en transit
- Chiffrement AES-256 au repos (pgcrypto)
- Validation stricte Pydantic + JSON Schema
- Rate-limiting sur les endpoints sensibles
- Audit WORM complet de toutes les opérations
- RBAC (Role-Based Access Control)

## ✅ Conformité

- ✅ ISO/IEC 17025 — Exigences générales de compétence des laboratoires
- ✅ RGPD — Protection des données biométriques sensibles
- ✅ PDF/A (ISO 19005) — Archivage long terme des rapports
- ✅ ISFG — Standards scientifiques en génétique forensique

## 📊 Performance Cibles

| Indicateur | Cible |
|------------|-------|
| Temps de calcul (trio, 24 loci) | < 50 ms |
| Requêtes parallèles | 1 000 req, réponse < 200 ms |
| Couverture tests | > 90 % |
| Disponibilité | ≥ 99,5 % |

## 📈 Feuille de Route

- **Phase 1** (3 sem) — Conception & validation mathématique
- **Phase 2** (5 sem) — Développement du moteur NatoloGen Core
- **Phase 3** (4 sem) — API, authentification, persistance
- **Phase 4** (4 sem) — Interface & génération de rapports PDF/A
- **Phase 5** (3 sem) — Audit, validation, CI/CD
- **Phase 6** (3 sem) — Intégration séquenceur & assistant IA

**Durée totale estimée : 22 semaines**

## 📄 Licence

Voir [LICENSE](./LICENSE)

## 👨‍💻 Auteurs

- **NATOLO Junior** — Porteur de projet

## 📞 Support

Pour toute question ou problème, veuillez ouvrir une issue GitHub.
