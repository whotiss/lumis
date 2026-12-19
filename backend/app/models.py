"""Database tables, following CP1 Table 4 (Explanation_Log and Clinic are added with their features)."""
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def as_utc(dt: datetime) -> datetime:
    """The API always answers in UTC. SQLite returns times without a time zone (they are stored as UTC, so
    they are labeled UTC); PostgreSQL returns them in the database session's time zone (converted to UTC)."""
    return dt.astimezone(timezone.utc) if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


class User(Base):
    """Transactional. Account plus the consent states required by NFR4."""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))          # Argon2id, salted (FR11)
    consent_storage: Mapped[bool] = mapped_column(Boolean, default=False)
    consent_storage_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    consent_location: Mapped[bool] = mapped_column(Boolean, default=False)
    consent_location_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    # The consent text version the person explicitly agreed to (app/consent.py) and when; None = not yet.
    terms_version: Mapped[str | None] = mapped_column(String(20))
    terms_accepted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    adult_confirmed: Mapped[bool | None] = mapped_column(Boolean)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    # v1.2 email verification. All nullable, so add_missing_columns can add them to the live database: accounts made
    # before v1.2 get None in email_verification_required and keep working without a code.
    email_verification_required: Mapped[bool | None] = mapped_column(Boolean)
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verify_code_hash: Mapped[str | None] = mapped_column(String(64))     # HMAC-SHA256 of the code, never the code
    verify_code_expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verify_code_sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    verify_code_attempts: Mapped[int | None] = mapped_column(Integer)

    @property
    def email_verified(self) -> bool:
        """True unless this account was made with verification on and the code has not been entered yet."""
        return not self.email_verification_required or self.email_verified_at is not None

    screenings: Mapped[list["Screening"]] = relationship(back_populates="user", cascade="all, delete-orphan",
                                                         passive_deletes=True)


class Condition(Base):
    """Master data. Reference content for FR8, seeded from app/data/conditions.json."""
    __tablename__ = "conditions"

    id: Mapped[str] = mapped_column(String(32), primary_key=True)    # same keys as the model classes
    name: Mapped[str] = mapped_column(String(100))
    category: Mapped[str] = mapped_column(String(100))
    plain_name: Mapped[str | None] = mapped_column(String(100))         # for sentences: "signs of eczema"
    about: Mapped[str | None] = mapped_column(Text)                     # what it is, in plain words (Phase 5)
    typical_presentation: Mapped[str] = mapped_column(Text, default="")
    general_guidance: Mapped[str] = mapped_column(Text, default="")
    urgency_default: Mapped[str] = mapped_column(String(20))           # 'routine' or 'see_doctor'


class Screening(Base):
    """Transactional. One row per screening (FR7). Also the record of how the model behaves in use."""
    __tablename__ = "screenings"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), index=True)
    image_reference: Mapped[str | None] = mapped_column(String(255))   # None if the user did not consent to storage
    symptom_details: Mapped[dict | None] = mapped_column(JSON)         # FR2
    predicted_condition_id: Mapped[str] = mapped_column(ForeignKey("conditions.id"))
    confidence_value: Mapped[float] = mapped_column(Float)             # calibrated
    band: Mapped[str] = mapped_column(String(10))                      # high / moderate / refer
    capped: Mapped[bool] = mapped_column(Boolean, default=False)
    recommended_action: Mapped[str] = mapped_column(String(20))        # see_doctor / monitor
    probabilities: Mapped[dict] = mapped_column(JSON)
    model_version: Mapped[str] = mapped_column(String(50))
    model_band: Mapped[str | None] = mapped_column(String(10))           # band before the Claude check
    claude_check: Mapped[dict | None] = mapped_column(JSON)               # Claude's structured answer, or None
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, index=True)

    user: Mapped[User] = relationship(back_populates="screenings")
    condition: Mapped[Condition] = relationship()
