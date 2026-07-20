# Guide d'installation

1. Copy backend and frontend environment files from `.env.example`.
2. Run `docker compose up --build`.
3. Open the frontend at the `FRONTEND_PORT` configured in `.env` (the example uses `http://localhost:8080`).
4. Open the backend API docs at `http://localhost:8000/docs`.

## Optional VM collector

After registering a Linux VM, install the collector described in `collector/README.md`. Configure `COLLECTOR_API_KEY` on the backend and the matching `SENTINEL_COLLECTOR_KEY` on the VM. Response execution is disabled by default and requires administrator approval plus explicit server and collector enablement.
