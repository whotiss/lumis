"""Settings, read from environment variables or backend/.env (never committed). See .env.example."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parents[1]
DEV_SECRET = "dev-only-not-a-secret-set-JWT_SECRET-in-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", env_file_encoding="utf-8",
                                      extra="ignore", protected_namespaces=(),
                                      str_strip_whitespace=True)   # a stray newline in a secret must not break it

    environment: str = "development"                 # 'development' or 'production'
    database_url: str = f"sqlite:///{(BACKEND_DIR / 'lumis_dev.db').as_posix()}"
    jwt_secret: str = DEV_SECRET
    jwt_expire_days: int = 7
    model_dir: Path = BACKEND_DIR / "models"
    model_config_file: str = "lumis_model_config_v3.json"   # MODEL_CONFIG_FILE; v1: lumis_model_config.json
    photo_check_file: str = "photo_check_v3.json"           # PHOTO_CHECK_FILE; v1: photo_check.json
    onnx_threads: int | None = None                    # ONNX_THREADS; default: ONNX Runtime decides (all cores)
    image_dir: Path = BACKEND_DIR / "uploads"         # local image store for development
    image_bucket: str | None = None                  # IMAGE_BUCKET: Cloud Storage bucket for photos (production)
    log_level: str = "INFO"
    contact_email: str | None = None                 # CONTACT_EMAIL: shown in the consent text (data requests)
    max_upload_mb: int = 10
    anthropic_api_key: str | None = None             # ANTHROPIC_API_KEY; the Claude check runs only if set
    claude_wait_seconds: float = 4.5                 # CLAUDE_WAIT_SECONDS: longest wait for Claude, from the upload

    # ---- v1.2: email verification and CAPTCHA at sign-up (app/verification.py). Both start off, so deploying this
    # server changes nothing until they are switched on (and the v1.2 app, which shows the new screens, is out).
    email_verification: bool = False                 # EMAIL_VERIFICATION: new accounts must enter a code from email
    verify_code_hours: int = 24                      # VERIFY_CODE_HOURS: how long a code works
    email_from: str | None = None                    # EMAIL_FROM: sender, e.g. "Lumis <lumisapp@proton.me>"
    smtp_host: str | None = None                     # SMTP_HOST: the email service's SMTP server
    smtp_port: int = 587                             # SMTP_PORT: 587 with STARTTLS (465 = TLS from the start)
    smtp_username: str | None = None                 # SMTP_USERNAME
    smtp_password: str | None = None                 # SMTP_PASSWORD: a secret, from Secret Manager in production
    turnstile_secret: str | None = None              # TURNSTILE_SECRET: Cloudflare Turnstile; CAPTCHA is on if set
    turnstile_site_key: str | None = None            # TURNSTILE_SITE_KEY: public, shown in the /auth/captcha page
    rate_limits: bool = True                         # RATE_LIMITS: per-IP and per-email limits on sign-up and log-in

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * 1024 * 1024

    def check(self) -> None:
        """Refuse to run in production with development defaults."""
        if self.environment == "production":
            if self.jwt_secret == DEV_SECRET or len(self.jwt_secret) < 32:
                raise RuntimeError("Set JWT_SECRET to a long random value in production.")
            if self.database_url.startswith("sqlite"):
                raise RuntimeError("Production must use PostgreSQL (DATABASE_URL).")
            if not self.contact_email:
                raise RuntimeError("Set CONTACT_EMAIL in production: the consent text must tell people whom to "
                                   "contact about their data.")
            if not self.image_bucket:
                raise RuntimeError("Set IMAGE_BUCKET in production: the server's own disk is temporary, "
                                   "so photos saved there would be lost.")
            if self.email_verification and not (self.smtp_host and self.email_from):
                raise RuntimeError("EMAIL_VERIFICATION is on: set SMTP_HOST and EMAIL_FROM (and SMTP_USERNAME / "
                                   "SMTP_PASSWORD), or nobody could finish signing up.")
        if bool(self.turnstile_secret) != bool(self.turnstile_site_key):
            raise RuntimeError("Set both TURNSTILE_SECRET and TURNSTILE_SITE_KEY for the robot check, or neither.")


@lru_cache
def get_settings() -> Settings:
    return Settings()
