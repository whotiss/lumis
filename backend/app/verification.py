"""v1.2: email verification, CAPTCHA and rate limits at sign-up (suggested by Ms Foo, December 2026).

Email verification (EMAIL_VERIFICATION=true):
  - On sign-up Lumis emails a 6-digit code. Only an HMAC of it is stored, with an expiry (VERIFY_CODE_HOURS, 24 by
    default). A code works once; 5 wrong tries cancel it and a new one must be asked for.
  - A code rather than a link: the app is sideloaded on iPhone and has no web domain, so a link could not open it.
  - The person can still log in before verifying (the app then shows "check your email"), but cannot screen.
  - Accounts made before verification was switched on keep working without a code (email_verification_required
    is None for them).

CAPTCHA (TURNSTILE_SECRET set): Cloudflare Turnstile. The app shows the widget and sends its token with the
sign-up; the server checks the token with Cloudflare before creating the account, and refuses if Cloudflare cannot
be reached (fails closed).

Rate limits (RATE_LIMITS, on by default): counted in each server's memory. Cloud Run runs at most 2 instances, so
the real limit is at most twice the number here; that is enough to stop scripted sign-ups and password guessing.

Nothing here logs an email address. In development (no SMTP_HOST) the code is written to the log instead of sent,
so sign-up can be tried locally; production refuses to start with verification on and no SMTP settings.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import logging
import secrets
import smtplib
import ssl
import threading
import time
import urllib.parse
import urllib.request
from collections import defaultdict, deque
from datetime import timedelta
from email.message import EmailMessage
from typing import Protocol

from fastapi import HTTPException, Request, status

from .config import Settings
from .models import User, as_utc, utcnow

log = logging.getLogger("lumis.verification")

CODE_DIGITS = 6
MAX_WRONG_CODES = 5
RESEND_AFTER_SECONDS = 60


# ---------------------------------------------------------------- codes

def new_code() -> str:
    return f"{secrets.randbelow(10 ** CODE_DIGITS):0{CODE_DIGITS}d}"


def code_hash(user_id: int, code: str, secret: str) -> str:
    """Keyed with the server secret and tied to the account, so a copied database row reveals nothing usable."""
    return hmac.new(secret.encode(), f"{user_id}:{code}".encode(), hashlib.sha256).hexdigest()


def issue_code(user: User, settings: Settings) -> str:
    """A new code for this account; any earlier code stops working. The caller commits and sends it."""
    code = new_code()
    now = utcnow()
    user.verify_code_hash = code_hash(user.id, code, settings.jwt_secret)
    user.verify_code_expires_at = now + timedelta(hours=settings.verify_code_hours)
    user.verify_code_sent_at = now
    user.verify_code_attempts = 0
    return code


def check_code(user: User, code: str, settings: Settings) -> None:
    """Marks the account verified, or raises 400 with a code the app can show. The caller commits either way
    (a wrong try is counted)."""
    if user.email_verified:
        return
    if not user.verify_code_hash or (user.verify_code_attempts or 0) >= MAX_WRONG_CODES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            {"code": "code_used_up", "message": "Too many wrong codes. Ask for a new one."})
    if user.verify_code_expires_at is None or as_utc(user.verify_code_expires_at) < utcnow():
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            {"code": "code_expired", "message": "That code has expired. Ask for a new one."})
    if not hmac.compare_digest(user.verify_code_hash, code_hash(user.id, code.strip(), settings.jwt_secret)):
        user.verify_code_attempts = (user.verify_code_attempts or 0) + 1
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            {"code": "wrong_code", "message": "That code is not right. Check the email and try again.",
                             "attempts_left": MAX_WRONG_CODES - user.verify_code_attempts})
    user.email_verified_at = utcnow()
    user.verify_code_hash = user.verify_code_expires_at = None
    user.verify_code_attempts = 0


def seconds_until_resend(user: User) -> int:
    if user.verify_code_sent_at is None:
        return 0
    waited = (utcnow() - as_utc(user.verify_code_sent_at)).total_seconds()
    return max(0, int(RESEND_AFTER_SECONDS - waited + 0.999))


# ---------------------------------------------------------------- the email

_EMAIL = {
    "en": {
        "subject": "Your Lumis code: {code}",
        "body": "Your Lumis verification code is:\n\n    {code}\n\n"
                "Enter it in the Lumis app to finish creating your account. It works for {hours} hours.\n\n"
                "If you did not sign up for Lumis, you can ignore this email; no account will be usable "
                "without the code.\n\n"
                "Lumis is a final-year student project at Sunway University. Questions: {contact}",
    },
    # Drafted by Claude for the project; to be checked by a fluent Malay speaker, like the rest of the Malay text.
    "ms": {
        "subject": "Kod Lumis anda: {code}",
        "body": "Kod pengesahan Lumis anda ialah:\n\n    {code}\n\n"
                "Masukkan kod ini dalam aplikasi Lumis untuk melengkapkan pendaftaran akaun anda. Ia sah selama "
                "{hours} jam.\n\n"
                "Jika anda tidak mendaftar untuk Lumis, abaikan e-mel ini; akaun tidak boleh digunakan tanpa kod "
                "ini.\n\n"
                "Lumis ialah projek tahun akhir pelajar di Sunway University. Pertanyaan: {contact}",
    },
    # Drafted by Claude for the project; to be checked by a fluent Chinese speaker.
    "zh": {
        "subject": "你的 Lumis 验证码：{code}",
        "body": "你的 Lumis 验证码是：\n\n    {code}\n\n"
                "请在 Lumis 应用中输入此验证码以完成注册。验证码在 {hours} 小时内有效。\n\n"
                "如果你没有注册 Lumis，请忽略这封邮件；没有验证码，账户无法使用。\n\n"
                "Lumis 是双威大学（Sunway University）的毕业班学生项目。如有疑问：{contact}",
    },
}


def verification_email(code: str, lang: str, settings: Settings) -> tuple[str, str]:
    t = _EMAIL.get(lang, _EMAIL["en"])
    fill = {"code": code, "hours": settings.verify_code_hours, "contact": settings.contact_email or "lumisapp@proton.me"}
    return t["subject"].format(**fill), t["body"].format(**fill)


class Mailer(Protocol):
    def send(self, to: str, subject: str, body: str) -> None: ...


class SmtpMailer:
    """Any transactional email service with SMTP (for example Brevo or Resend). Port 465 uses TLS from the start,
    any other port upgrades with STARTTLS."""

    def __init__(self, host: str, port: int, username: str | None, password: str | None, sender: str):
        self.host, self.port, self.username, self.password, self.sender = host, port, username, password, sender

    def send(self, to: str, subject: str, body: str) -> None:
        msg = EmailMessage()
        msg["From"], msg["To"], msg["Subject"] = self.sender, to, subject
        msg.set_content(body)
        context = ssl.create_default_context()
        if self.port == 465:
            server = smtplib.SMTP_SSL(self.host, self.port, timeout=15, context=context)
        else:
            server = smtplib.SMTP(self.host, self.port, timeout=15)
            server.starttls(context=context)
        with server:
            if self.username:
                server.login(self.username, self.password or "")
            server.send_message(msg)


class LogMailer:
    """Development only: writes the code to the log so sign-up can be tried without an email service."""

    def send(self, to: str, subject: str, body: str) -> None:
        log.warning("development: email not sent (no SMTP_HOST). Subject: %s", subject)


def make_mailer(settings: Settings) -> Mailer | None:
    if settings.smtp_host and settings.email_from:
        return SmtpMailer(settings.smtp_host, settings.smtp_port, settings.smtp_username, settings.smtp_password,
                          settings.email_from)
    return LogMailer() if settings.environment != "production" else None


def send_code(mailer: Mailer | None, to: str, code: str, lang: str, settings: Settings) -> None:
    """Runs after the response has gone (a background task), so a slow email service does not slow sign-up.
    A failure is logged; the person can ask for a new code."""
    if mailer is None:
        log.error("verification email not sent: no email service configured")
        return
    subject, body = verification_email(code, lang, settings)
    try:
        mailer.send(to, subject, body)
    except Exception as e:                    # noqa: BLE001  any SMTP or network error: log it, never the address
        log.error("verification email failed: %s", type(e).__name__)


# ---------------------------------------------------------------- CAPTCHA

class Captcha(Protocol):
    def verify(self, token: str | None, ip: str | None) -> bool: ...


class TurnstileCaptcha:
    URL = "https://challenges.cloudflare.com/turnstile/v0/siteverify"

    def __init__(self, secret: str, timeout: float = 5.0):
        self.secret, self.timeout = secret, timeout

    def verify(self, token: str | None, ip: str | None) -> bool:
        """True if Cloudflare accepts the token. Raises OSError if Cloudflare cannot be reached."""
        if not token:
            return False
        data = {"secret": self.secret, "response": token}
        if ip:
            data["remoteip"] = ip
        req = urllib.request.Request(self.URL, data=urllib.parse.urlencode(data).encode(), method="POST")
        with urllib.request.urlopen(req, timeout=self.timeout) as r:      # noqa: S310  fixed https address
            return bool(json.loads(r.read()).get("success"))


def make_captcha(settings: Settings) -> Captcha | None:
    return TurnstileCaptcha(settings.turnstile_secret) if settings.turnstile_secret else None


_CAPTCHA_LANG = {"en": "en", "ms": "ms", "zh": "zh-cn"}
_CAPTCHA_TITLE = {"en": "Quick check that you are not a robot", "ms": "Semakan pantas bahawa anda bukan robot",
                  "zh": "快速确认你不是机器人"}


def captcha_page(site_key: str, lang: str, theme: str = "auto") -> str:
    """The Turnstile widget alone, sized to sit under the password field on the sign-up screen (the app shows
    it in a 70-pixel web view). The app reads the result from the LumisCaptcha channel: "token:<token>",
    "expired" or "error:<code>". theme is light, dark or auto, to match the app."""
    import html
    key = html.escape(site_key, quote=True)
    title = html.escape(_CAPTCHA_TITLE.get(lang, _CAPTCHA_TITLE["en"]))
    theme = theme if theme in ("light", "dark", "auto") else "auto"
    return f"""<!DOCTYPE html>
<html lang="{lang}"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<style>html,body{{margin:0;padding:0;background:transparent;overflow:hidden}}</style>
<script>
function send(m){{ if (window.LumisCaptcha) LumisCaptcha.postMessage(m); }}
function onToken(t){{ send("token:" + t); }}
function onExpired(){{ send("expired"); }}
function onError(c){{ send("error:" + c); return true; }}
</script>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
</head><body>
<div class="cf-turnstile" data-sitekey="{key}" data-language="{_CAPTCHA_LANG.get(lang, "en")}"
     data-callback="onToken" data-expired-callback="onExpired" data-error-callback="onError"
     data-theme="{theme}" data-size="flexible"></div>
</body></html>"""


def require_captcha(captcha: Captcha | None, token: str | None, ip: str | None) -> None:
    if captcha is None:
        return
    try:
        ok = captcha.verify(token, ip)
    except OSError:
        raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE,
                            {"code": "captcha_unavailable",
                             "message": "The robot check could not be reached. Please try again in a moment."})
    if not ok:
        raise HTTPException(status.HTTP_400_BAD_REQUEST,
                            {"code": "captcha_failed", "message": "Please complete the check that you are not a robot."})


# ---------------------------------------------------------------- rate limits

class RateLimiter:
    """Sliding-window counters kept in memory, one per (rule, key)."""

    RULES = {                                    # rule: (most attempts, per seconds)
        "register_ip": (10, 3600),
        "login_ip": (30, 600),
        "login_email": (10, 600),
        "verify_user": (10, 600),
        "resend_user": (6, 3600),
    }

    def __init__(self, enabled: bool = True, rules: dict[str, tuple[int, int]] | None = None,
                 clock=time.monotonic):
        self.enabled, self.rules, self.clock = enabled, {**self.RULES, **(rules or {})}, clock
        self._hits: dict[tuple[str, str], deque] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, rule: str, key: str) -> None:
        """Counts one attempt, or raises 429 if the limit is already reached."""
        if not self.enabled or not key:
            return
        most, per = self.rules[rule]
        now = self.clock()
        with self._lock:
            q = self._hits[(rule, key)]
            while q and q[0] <= now - per:
                q.popleft()
            if len(q) >= most:
                retry = int(q[0] + per - now) + 1
                raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS,
                                    {"code": "rate_limited", "retry_after": retry,
                                     "message": "Too many attempts. Please wait a few minutes and try again."},
                                    headers={"Retry-After": str(retry)})
            q.append(now)
            if len(self._hits) > 50_000:          # keep memory bounded: drop keys with nothing recent
                for k in [k for k, v in self._hits.items() if not v or v[-1] <= now - 3600]:
                    del self._hits[k]


def client_ip(request: Request) -> str | None:
    """Cloud Run puts the caller's address last in X-Forwarded-For (anything before it came from the caller and
    could be made up)."""
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[-1].strip() or None
    return request.client.host if request.client else None
