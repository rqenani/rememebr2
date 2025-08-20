# Railway Deploy (Single Service)

- Përdor Dockerfile në root.
- ENV që duhen:
  - SECRET_KEY
  - GOOGLE_CLIENT_ID
  - GOOGLE_CLIENT_SECRET
  - OAUTH_REDIRECT_URI=https://<app>.up.railway.app/auth/google/callback
  - FRONTEND_URL=https://<app>.up.railway.app
  - (opsionale) DATABASE_URL=postgresql+psycopg://... (ose lëre SQLite)

Nëse del `ModuleNotFoundError: No module named 'jwt'`, sigurohu që është ky version:
- PyJWT==2.9.0 në backend/requirements.txt (tani është shtuar).
