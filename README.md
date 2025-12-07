# Bike Safety System

Monorepo with backend (Node + Express + PostgreSQL/PostGIS), frontend (React + Vite with Google Maps), and ETL scripts/docs for traffic accident data.

## Structure
- `bike-safety-backend/` – Express API (`/accidents/nearby`) querying PostGIS.
- `bike-safety-web/` – React map UI with clustering and radius-based queries.
- `ETL/` – ETL docs and Python scripts (data files are intentionally excluded).
- `learn/` – project notes.

## Setup
1) Backend
   - Copy `bike-safety-backend/.env.example` to `.env` and fill `PG_*`.
   - Install deps: `npm install`
   - Run: `npm run dev` (default port 3000)
2) Frontend
   - Copy `bike-safety-web/.env.local.example` to `.env.local` and set `VITE_GOOGLE_MAPS_API_KEY`.
   - Install deps: `npm install`
   - Run: `npm run dev` (Vite default port 5173)
3) ETL
   - Data files are not in the repo; use scripts in `ETL/scripts/` with your own raw datasets.

## Notes
- `.gitignore` excludes node_modules, build outputs, env files, and ETL data directories.
- Add your own remote and push: `git remote add origin <url>` then `git push -u origin master`.
