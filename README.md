# RememberX (MVP)

Një aplikacion i thjeshtuar "si Remember The Milk / Todoist" me hyrje përmes **Google**, detyra me **caktim**, **ndjekës (watchers)**, **komente** dhe **njoftime**.

## Stack
- **Backend:** FastAPI + SQLModel (SQLite default) + Authlib (Google OAuth)
- **Frontend:** React (Vite) + TailwindCSS
- **Auth:** Cookie JWT i vendosur nga backend pas Google OAuth

## Si ta nisësh lokalisht

### 1) Konfiguro OAuth të Google
- Hape [Google Cloud Console] dhe krijo **OAuth 2.0 Client** (Web).
- `Authorized redirect URI`: `http://localhost:8000/auth/google/callback`
- Vendos `GOOGLE_CLIENT_ID` dhe `GOOGLE_CLIENT_SECRET` te `backend/.env` (shih `.env.example`).

### 2) Backend
```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env  # ndrysho SECRET_KEY dhe kredencialet Google
uvicorn app:app --reload --port 8000
```

### 3) Frontend
```bash
cd frontend
npm install
# krijo file .env lokal (opsional) me:
# VITE_API_URL=http://localhost:8000
npm run dev
```

Hyr te `http://localhost:5173` dhe kliko **Vazhdo me Google**.

## Deploy me Docker Compose (opsionale)
Krijo një `.env` brenda `backend/` dhe ndrysho variablat. Pastaj:
```bash
docker compose up --build
```
Do të ngrihen:
- backend: `http://localhost:8000`
- frontend: `http://localhost:5173`

## Funksionalitetet kryesore
- Hyrje me Google (cookie JWT)
- Lista e përdoruesve
- Detyra: krijo/lexo/përditëso/fshi
- Caktim përgjegjësi, etiketa, prioritete, status (open/in_progress/blocked/done)
- Komente per detyrat
- Njoftime kur caktohet detyrë, ndryshohet status, ose shtohet koment
- Filtra të thjeshtë dhe kërkim
- UI dark, minimal i ngjashëm me RTM / Todoist / Asana (por dizajn origjinal)

## Planet (Free / Pro / Team)
Ky MVP mban fushën `plan` te përdoruesi. Mund të shtosh logjikë kufizimesh sipas planit (p.sh. numri i projekteve, automations, etj.) dhe pagesat më vonë (Stripe).

## Shënime
- Për thjeshtësi, të gjithë përdoruesit janë në të njëjtin workspace. Lehtë mund të shtohet `Organization` dhe `memberships`.
- Për realtime, mund të shtohet WebSocket/SSE. Aktualisht njoftimet merren me kërkesë (poll).



## Deploy te Heroku / Render / Railway

### Heroku
1. `heroku create rememberx-backend`
2. `heroku buildpacks:set heroku/python`
3. `git push heroku main` (ose shto repo dhe dërgo)
4. Shto env:
   - `APP_NAME=RememberX`
   - `SECRET_KEY=<gjenero nje i gjatë>`
   - `BACKEND_CORS_ORIGINS=https://frontend-domain`
   - `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
   - `OAUTH_REDIRECT_URI=https://<app>.herokuapp.com/auth/google/callback`
   - `FRONTEND_URL=https://frontend-domain`
   - `DATABASE_URL=sqlite:///./rememberx.db` (ose Postgres i Heroku-t)
5. Hape: `https://<app>.herokuapp.com/health`

### Render
- Përdor `render.yaml` (Blueprint). Add New → Blueprint → zgjidh repo-n.
- Konfiguro env si te seksioni sipër. Ndrysho `OAUTH_REDIRECT_URI` me domenin e Render-it.

### Railway
- Importo repo-n. Railway do njohë `Procfile` ose Nixpacks.
- Set Env si te Heroku. `OAUTH_REDIRECT_URI=https://<railway-app>.up.railway.app/auth/google/callback`.
- Kontrollo `BACKEND_CORS_ORIGINS` & `FRONTEND_URL`.


## Single-service (Frontend + Backend bashkë)
Ky projekt tani ndërton frontend-in dhe e shërben nga FastAPI (`backend/static`) me të njëjtin domain.

### Lokal me Docker
```bash
docker compose up --build
# Hape http://localhost:8000
```

### Render (Docker)
- New → Blueprint (ose direkt Docker) → përzgjedh repo-n. Render lexon `render.yaml`.
- App do shërbejë frontend + backend në `https://rememberx.onrender.com`.

### Heroku (Container)
```bash
heroku create rememberx
heroku stack:set container
heroku container:push web
heroku container:release web
heroku config:set SECRET_KEY=<gjenero> GOOGLE_CLIENT_ID=<...> GOOGLE_CLIENT_SECRET=<...>   OAUTH_REDIRECT_URI=https://<app>.herokuapp.com/auth/google/callback FRONTEND_URL=https://<app>.herokuapp.com
```

### Railway (Docker autodetect)
- New Project → Deploy from repo → Railway zbulon Dockerfile.
- Vendos ENV si më sipër. Aplikacioni do shërbejë në `https://<railway>.up.railway.app`.
