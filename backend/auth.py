from fastapi import APIRouter, Depends, HTTPException, Response, Request
from fastapi.responses import RedirectResponse, JSONResponse
from authlib.integrations.starlette_client import OAuth
from itsdangerous import TimestampSigner, BadSignature
from sqlmodel import Session, select
from .config import settings
from .database import get_session
from .models import User
from datetime import datetime, timedelta
import jwt
from passlib.context import CryptContext
from .schemas import RegisterIn, LoginIn

router = APIRouter(prefix="/auth", tags=["auth"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.GOOGLE_CLIENT_ID,
    client_secret=settings.GOOGLE_CLIENT_SECRET,
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)

@router.get("/google/login")
async def google_login(request: Request):
    redirect_uri = settings.OAUTH_REDIRECT_URI
    return await oauth.google.authorize_redirect(request, redirect_uri)

@router.get("/google/callback")
async def google_callback(request: Request, session: Session = Depends(get_session)):
    try:
        token = await oauth.google.authorize_access_token(request)
        if not token:
            return JSONResponse({"ok": False, "error": "no_token"}, status_code=400)
    except Exception as e:
        # Return error for easier debugging on Railway
        return JSONResponse({"ok": False, "error": "oauth_authorize_failed", "detail": str(e)}, status_code=400)

    try:
        userinfo = token.get('userinfo')
        if userinfo is None:
            resp = await oauth.google.get('userinfo')
            userinfo = resp.json()
    except Exception as e:
        return JSONResponse({"ok": False, "error": "userinfo_fetch_failed", "detail": str(e)}, status_code=400)

    email = userinfo.get("email")
    name = userinfo.get("name") or (email.split("@")[0] if email else None)
    avatar = userinfo.get("picture")

    if not email:
        return JSONResponse({"ok": False, "error": "no_email_in_userinfo", "userinfo": userinfo}, status_code=400)

    try:
        user = session.exec(select(User).where(User.email == email)).first()
        if not user:
            user = User(email=email, name=name, avatar=avatar, plan="free")
            session.add(user)
            session.commit()
            session.refresh(user)

        access_token = create_access_token({"sub": str(user.id), "email": user.email, "plan": user.plan})
        response = RedirectResponse(url=f"{settings.FRONTEND_URL}/app")
        response.set_cookie("access_token", access_token, httponly=True, samesite="lax")
        return response
    except Exception as e:
        return JSONResponse({"ok": False, "error": "db_or_cookie_set_failed", "detail": str(e)}, status_code=500)


@router.post("/logout")
def logout():
    response = JSONResponse({"ok": True})
    response.delete_cookie("access_token")
    return response


@router.post("/register")
def register(payload: RegisterIn, session: Session = Depends(get_session)):
    # Check if exists
    existing = session.exec(select(User).where(User.email == payload.email)).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email ekziston")
    ph = pwd_context.hash(payload.password)
    user = User(email=payload.email, name=payload.name, password_hash=ph, plan="free")
    session.add(user)
    session.commit()
    session.refresh(user)
    token = create_access_token({"sub": str(user.id), "email": user.email, "plan": user.plan})
    resp = JSONResponse({"ok": True})
    resp.set_cookie("access_token", token, httponly=True, samesite="lax")
    return resp

@router.post("/login")
def login(payload: LoginIn, session: Session = Depends(get_session)):
    user = session.exec(select(User).where(User.email == payload.email)).first()
    if not user or not user.password_hash or not pwd_context.verify(payload.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Email ose fjalëkalim i pasaktë")
    token = create_access_token({"sub": str(user.id), "email": user.email, "plan": user.plan})
    resp = JSONResponse({"ok": True})
    resp.set_cookie("access_token", token, httponly=True, samesite="lax")
    return resp
