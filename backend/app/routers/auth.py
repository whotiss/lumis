"""Accounts: register, log in, consent settings, delete account (FR11, NFR4); email verification (v1.2)."""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import Settings
from ..consent import CONSENT_VERSION
from ..deps import (current_user, get_captcha, get_db, get_lang, get_limiter, get_mailer, get_settings,
                    get_storage)
from ..models import User, as_utc, utcnow
from ..schemas import (AcceptConsentIn, AuthOptionsOut, ConsentIn, RegisterIn, ResendOut, TokenOut, UserOut,
                       VerifyIn)
from ..security import create_token, hash_password, verify_password
from ..storage import ImageStorage
from ..verification import (RESEND_AFTER_SECONDS, captcha_page, check_code, client_ip, issue_code,
                            require_captcha, seconds_until_resend, send_code)

router = APIRouter(tags=["account"])


def _user_out(user: User) -> UserOut:
    return UserOut(id=user.id, email=user.email, consent_storage=user.consent_storage,
                   consent_location=user.consent_location, consent_version=user.terms_version,
                   consent_current=has_current_consent(user), email_verified=user.email_verified,
                   created_at=as_utc(user.created_at))


def has_current_consent(user: User) -> bool:
    return user.terms_version == CONSENT_VERSION and bool(user.adult_confirmed)


def _check_consent(version: str, adult: bool) -> None:
    """Explicit consent: the required boxes must have been ticked, on the text that is current now."""
    if version != CONSENT_VERSION:
        raise HTTPException(status.HTTP_409_CONFLICT, {"code": "consent_outdated", "current_version": CONSENT_VERSION,
                                                       "message": "The consent text has changed. Please read it again."})
    if not adult:
        raise HTTPException(422,
                            {"code": "not_adult", "message": "Lumis is for people aged 18 and over."})


@router.get("/auth/options", response_model=AuthOptionsOut)
def auth_options(settings: Settings = Depends(get_settings), captcha=Depends(get_captcha)):
    """What the sign-up screen must do on this server (v1.2): show the robot check, expect an email code."""
    return AuthOptionsOut(captcha=captcha is not None, email_verification=settings.email_verification)


@router.get("/auth/captcha", response_class=HTMLResponse, include_in_schema=False)
def captcha_widget(theme: str = "auto", settings: Settings = Depends(get_settings), lang: str = Depends(get_lang)):
    """The robot check, shown under the password field on the app's sign-up screen (a small web view). It runs
    on this server's address, which is the hostname allowed for the Turnstile site key, and hands the token to
    the app through a JavaScript channel. theme: light, dark or auto, to match the app."""
    if not settings.turnstile_site_key:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Not Found")
    return HTMLResponse(captcha_page(settings.turnstile_site_key, lang, theme), headers={
        "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline' https://challenges.cloudflare.com; "
                                   "frame-src https://challenges.cloudflare.com; style-src 'unsafe-inline'",
        "Cache-Control": "no-store"})


@router.post("/auth/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, request: Request, background: BackgroundTasks, db: Session = Depends(get_db),
             settings: Settings = Depends(get_settings), lang: str = Depends(get_lang),
             limiter=Depends(get_limiter), captcha=Depends(get_captcha), mailer=Depends(get_mailer)):
    ip = client_ip(request)
    limiter.hit("register_ip", ip)
    _check_consent(body.accept_consent_version, body.confirm_adult)
    require_captcha(captcha, body.captcha_token, ip)
    email = body.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status.HTTP_409_CONFLICT, "An account with this email already exists.")
    now = utcnow()
    user = User(email=email, password_hash=hash_password(body.password),
                terms_version=CONSENT_VERSION, terms_accepted_at=now, adult_confirmed=True,
                consent_storage=body.consent_storage, consent_storage_at=now if body.consent_storage else None,
                consent_location=body.consent_location, consent_location_at=now if body.consent_location else None,
                email_verification_required=settings.email_verification or None)
    db.add(user)
    db.flush()                                          # gives user.id, which the code hash is tied to
    if settings.email_verification:
        code = issue_code(user, settings)
        background.add_task(send_code, mailer, email, code, lang, settings)
    db.commit()
    # A token even before the email is confirmed: the app can then show "check your email" and resend the code.
    return TokenOut(access_token=create_token(user.id, settings.jwt_secret, settings.jwt_expire_days))


@router.post("/auth/login", response_model=TokenOut)
def login(request: Request, form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db),
          settings: Settings = Depends(get_settings), limiter=Depends(get_limiter)):
    """Form fields `username` (the email) and `password`, the standard OAuth2 shape."""
    limiter.hit("login_ip", client_ip(request))
    limiter.hit("login_email", form.username.lower())
    user = db.scalar(select(User).where(User.email == form.username.lower()))
    if user is None or not verify_password(form.password, user.password_hash):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong email or password.")
    return TokenOut(access_token=create_token(user.id, settings.jwt_secret, settings.jwt_expire_days))


@router.post("/auth/verify", response_model=UserOut)
def verify_email(body: VerifyIn, user: User = Depends(current_user), db: Session = Depends(get_db),
                 settings: Settings = Depends(get_settings), limiter=Depends(get_limiter)):
    """The 6-digit code from the sign-up email. Already confirmed: answers with the account as it is."""
    limiter.hit("verify_user", str(user.id))
    try:
        check_code(user, body.code, settings)
    finally:
        db.commit()                                     # a wrong try is counted even though the request fails
    return _user_out(user)


@router.post("/auth/verify/resend", response_model=ResendOut, status_code=status.HTTP_202_ACCEPTED)
def resend_code(background: BackgroundTasks, user: User = Depends(current_user), db: Session = Depends(get_db),
                settings: Settings = Depends(get_settings), lang: str = Depends(get_lang),
                limiter=Depends(get_limiter), mailer=Depends(get_mailer)):
    """A new code (the old one stops working). At most one a minute, and a few an hour."""
    if user.email_verified:
        return ResendOut(resend_after=0)
    wait = seconds_until_resend(user)
    if wait:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                            {"code": "resend_too_soon", "retry_after": wait,
                             "message": "Please wait a moment before asking for another code."},
                            headers={"Retry-After": str(wait)})
    limiter.hit("resend_user", str(user.id))
    code = issue_code(user, settings)
    db.commit()
    background.add_task(send_code, mailer, user.email, code, lang, settings)
    return ResendOut(resend_after=RESEND_AFTER_SECONDS)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(current_user)):
    return _user_out(user)


@router.patch("/me/consent", response_model=UserOut)
def update_consent(body: ConsentIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Each change is time-stamped, so consent is logged before location is used (NFR4).
    Turning storage off does not delete past images; the user deletes screenings for that (FR10)."""
    if body.consent_storage is not None and body.consent_storage != user.consent_storage:
        user.consent_storage, user.consent_storage_at = body.consent_storage, utcnow()
    if body.consent_location is not None and body.consent_location != user.consent_location:
        user.consent_location, user.consent_location_at = body.consent_location, utcnow()
    db.commit()
    return _user_out(user)


@router.post("/me/consent/accept", response_model=UserOut)
def accept_consent(body: AcceptConsentIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    """Agree to the current consent text (after it changed, or for an account made before consent existed)."""
    _check_consent(body.version, body.confirm_adult)
    user.terms_version, user.terms_accepted_at, user.adult_confirmed = CONSENT_VERSION, utcnow(), True
    db.commit()
    return _user_out(user)


@router.delete("/me", status_code=status.HTTP_204_NO_CONTENT)
def delete_account(user: User = Depends(current_user), db: Session = Depends(get_db),
                   storage: ImageStorage = Depends(get_storage)):
    """Deletes the account, every screening and every stored image. This is also how consent is withdrawn."""
    for s in user.screenings:
        if s.image_reference:
            storage.delete(s.image_reference)
    db.delete(user)
    db.commit()
