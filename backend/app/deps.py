"""Shared FastAPI dependencies."""
from collections.abc import Iterator

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from .config import Settings
from .i18n import lang_from
from .models import User
from .security import read_token
from .storage import ImageStorage

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


def get_settings(request: Request) -> Settings:
    return request.app.state.settings


def get_db(request: Request) -> Iterator[Session]:
    with request.app.state.session_factory() as session:
        yield session


def get_predictor(request: Request):
    return request.app.state.predictor


def get_claude_checker(request: Request):
    return getattr(request.app.state, "claude_checker", None)


def get_storage(request: Request) -> ImageStorage:
    return request.app.state.storage


def current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db),
                 settings: Settings = Depends(get_settings)) -> User:
    user_id = read_token(token, settings.jwt_secret)
    user = db.get(User, user_id) if user_id is not None else None
    if user is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Please log in again.",
                            headers={"WWW-Authenticate": "Bearer"})
    return user


def verified_user(user: User = Depends(current_user)) -> User:
    """A logged-in person whose email is confirmed (v1.2). Accounts made before verification count as confirmed."""
    if not user.email_verified:
        raise HTTPException(status.HTTP_403_FORBIDDEN,
                            {"code": "email_unverified",
                             "message": "Please confirm your email address first. Enter the code we sent you."})
    return user


def get_mailer(request: Request):
    return getattr(request.app.state, "mailer", None)


def get_captcha(request: Request):
    return getattr(request.app.state, "captcha", None)


def get_limiter(request: Request):
    return request.app.state.limiter


def get_lang(request: Request) -> str:
    """The person's language: ?lang= if given, else the app's Accept-Language header (app/i18n.py)."""
    return lang_from(request.query_params.get("lang"), request.headers.get("accept-language"))
