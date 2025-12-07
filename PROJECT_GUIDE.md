# Bike Safety Project Guide

This guide summarizes the purpose, structure, setup, and run steps for the cleaned repo (`bike-safety-clean/`).

## Overview
- Goal: show nearby bicycle accident points on a Google Map, backed by PostgreSQL/PostGIS.
- Components:
  - Backend: Node + Express + `pg`, queries PostGIS for accidents within a radius.
  - Frontend: React + Vite + `@react-google-maps/api`, shows a map, clusters markers, auto-queries by map center/zoom.
  - ETL: Python scripts and docs for cleaning A1/A2 traffic accident CSVs (data files are intentionally excluded).

## Repository layout
- `bike-safety-backend/` – Express server (`/accidents/nearby`, `/ping`, `/db-test`), DB pool config, routing.
- `bike-safety-web/` – React app, map UI, API client.
- `ETL/` – ETL docs and Python scripts; no raw/cleaned CSV in this repo.
- `learn/` – project notes.
- `.gitignore` – ignores node_modules, build outputs, env files, ETL data folders.

## Environment variables
- Backend (`bike-safety-backend/.env` from `.env.example`):
  - `PG_HOST`, `PG_PORT`, `PG_USER`, `PG_PASSWORD`, `PG_DATABASE`
- Frontend (`bike-safety-web/.env.local` from `.env.local.example`):
  - `VITE_GOOGLE_MAPS_API_KEY`

## Install & run
1) Backend
   - `cd bike-safety-backend`
   - `npm install`
   - Copy `.env.example` to `.env` and fill Postgres credentials.
   - Run: `npm run dev` (default port `3000`).
2) Frontend
   - `cd bike-safety-web`
   - `npm install`
   - Copy `.env.local.example` to `.env.local` and set Google Maps API key.
   - Run: `npm run dev` (default Vite port `5173`).

## API contract (backend)
- `GET /ping` → health check.
- `GET /db-test` → tests DB connection, returns `NOW()`.
- `GET /accidents/nearby?lat=<float>&lon=<float>&radius=<meters>`
  - Defaults: `radius=200` if omitted.
  - Returns `{ params, count, data[] }`, ordered by distance. Uses `ST_DWithin` on `geom` (SRID 4326), limit 400.

## Frontend behavior
- Loads Google Maps JS API via `@react-google-maps/api`.
- Map center/zoom drive the query radius (heuristic in `zoomToRadius`).
- On map idle: updates center/zoom/radius, re-fetches nearby accidents, shows clusters, click marker → InfoWindow with details.

## ETL notes
- Scripts live in `ETL/scripts/` (e.g., `etl_a1.py`, `etl_a2.py`, `etl_all.py`, `merge_a1_a2.py`).
- Data directories (`ETL/raw`, `ETL/all_raw`, `ETL/cleaned`) are intentionally excluded; obtain raw A1/A2 CSVs separately.
- Process: clean A1/A2, add derived fields (hour/time_period/risk_score), output year-level cleaned CSVs ready for PostGIS import.

## Suggested next steps
- Add Postgres table DDL and import steps to `ETL` docs or here.
- Add a small sample CSV (few rows) for quick local testing, keep full datasets out of git.
- Configure GitHub remote and push from `bike-safety-clean/`: `git remote add origin <url> && git push -u origin master`.
