"""v1.2: email verification, CAPTCHA and rate limits at sign-up (app/verification.py)."""
import re
from datetime import timedelta

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from app.config import Settings
from app.main import create_app
from app.models import User
from app.verification import RateLimiter, SmtpMailer, code_hash, make_mailer, verification_email
from tests.test_api import CONSENT, FakePredictor, photo


class Outbox:
    def __init__(self):
        self.sent = []

    def send(self, to, subject, body):
        self.sent.append((to, subject, body))

    def last_code(self):
        return re.search(r"\b(\d{6})\b", self.sent[-1][2]).group(1)


class FakeCaptcha:
    def __init__(self, ok=True, down=False):
        self.ok, self.down, self.calls = ok, down, []

    def verify(self, token, ip):
        self.calls.append((token, ip))
        if self.down:
            raise OSError("unreachable")
        return self.ok and token == "good-token"


def make_client(tmp_path, captcha=None, **overrides):
    settings = Settings(database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}", image_dir=tmp_path / "img",
                        jwt_secret="test-secret-at-least-32-characters-long", **overrides)
    outbox = Outbox()
    client = TestClient(create_app(settings, predictor=FakePredictor(), mailer=outbox, captcha=captcha))
    return client, outbox


@pytest.fixture
def verify_env(tmp_path):
    client, outbox = make_client(tmp_path, email_verification=True)
    with client:
        yield client, outbox


def register(client, email="new@example.com", **extra):
    return client.post("/auth/register", json={**CONSENT, "email": email, "password": "correct horse", **extra})


def auth(r):
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def screen(client, headers):
    return client.post("/screenings", headers=headers, files={"image": ("p.jpg", photo(), "image/jpeg")})


# ---------------------------------------------------------------- off by default: nothing changes

def test_off_by_default_no_email_and_screening_works(tmp_path):
    client, outbox = make_client(tmp_path)
    with client:
        r = register(client)
        assert r.status_code == 201
        h = auth(r)
        assert client.get("/me", headers=h).json()["email_verified"] is True
        assert screen(client, h).status_code == 201
        assert outbox.sent == []


# ---------------------------------------------------------------- the code

def test_signup_sends_code_and_blocks_screening_until_verified(verify_env):
    client, outbox = verify_env
    h = auth(register(client))
    assert len(outbox.sent) == 1 and outbox.sent[0][0] == "new@example.com"
    assert client.get("/me", headers=h).json()["email_verified"] is False
    r = screen(client, h)
    assert r.status_code == 403 and r.json()["detail"]["code"] == "email_unverified"
    # History and settings still work, so the app can show its screens
    assert client.get("/screenings", headers=h).status_code == 200

    r = client.post("/auth/verify", headers=h, json={"code": outbox.last_code()})
    assert r.status_code == 200 and r.json()["email_verified"] is True
    assert screen(client, h).status_code == 201
    # A second verify is harmless
    assert client.post("/auth/verify", headers=h, json={"code": "000000"}).status_code == 200


def test_login_works_before_verifying(verify_env):
    client, _ = verify_env
    register(client)
    r = client.post("/auth/login", data={"username": "new@example.com", "password": "correct horse"})
    assert r.status_code == 200
    assert client.get("/me", headers=auth(r)).json()["email_verified"] is False


def test_wrong_codes_are_counted_then_the_code_is_used_up(verify_env):
    client, outbox = verify_env
    h = auth(register(client))
    good = outbox.last_code()
    bad = "111111" if good != "111111" else "222222"
    for left in (4, 3, 2, 1, 0):
        r = client.post("/auth/verify", headers=h, json={"code": bad})
        assert r.status_code == 400 and r.json()["detail"]["code"] == "wrong_code"
        assert r.json()["detail"]["attempts_left"] == left
    r = client.post("/auth/verify", headers=h, json={"code": good})        # even the right code no longer works
    assert r.status_code == 400 and r.json()["detail"]["code"] == "code_used_up"


def test_code_expires(verify_env, monkeypatch):
    client, outbox = verify_env
    h = auth(register(client))
    code = outbox.last_code()
    with client.app.state.session_factory() as db:
        u = db.query(User).one()
        u.verify_code_expires_at = u.verify_code_expires_at - timedelta(hours=25)
        db.commit()
    r = client.post("/auth/verify", headers=h, json={"code": code})
    assert r.status_code == 400 and r.json()["detail"]["code"] == "code_expired"


def test_code_must_be_six_digits(verify_env):
    client, _ = verify_env
    h = auth(register(client))
    for bad in ("12345", "1234567", "abcdef", ""):
        assert client.post("/auth/verify", headers=h, json={"code": bad}).status_code == 422


def test_only_a_keyed_hash_is_stored(verify_env):
    client, outbox = verify_env
    register(client)
    code = outbox.last_code()
    with client.app.state.session_factory() as db:
        u = db.query(User).one()
        assert code not in u.verify_code_hash
        assert u.verify_code_hash == code_hash(u.id, code, "test-secret-at-least-32-characters-long")
        assert code_hash(u.id, code, "another-secret") != u.verify_code_hash


def test_resend_replaces_the_code_and_waits_a_minute(verify_env):
    client, outbox = verify_env
    h = auth(register(client))
    first = outbox.last_code()
    r = client.post("/auth/verify/resend", headers=h)
    assert r.status_code == 429 and r.json()["detail"]["code"] == "resend_too_soon"
    assert 0 < r.json()["detail"]["retry_after"] <= 60
    with client.app.state.session_factory() as db:          # pretend the minute has passed
        u = db.query(User).one()
        u.verify_code_sent_at = u.verify_code_sent_at - timedelta(seconds=61)
        db.commit()
    r = client.post("/auth/verify/resend", headers=h)
    assert r.status_code == 202 and r.json()["resend_after"] == 60
    assert len(outbox.sent) == 2
    second = outbox.last_code()
    if second != first:                                      # one in a million they match
        assert client.post("/auth/verify", headers=h, json={"code": first}).status_code == 400
    assert client.post("/auth/verify", headers=h, json={"code": second}).status_code == 200


def test_email_in_the_person_language(verify_env):
    client, outbox = verify_env
    client.post("/auth/register?lang=ms", json={**CONSENT, "email": "ms@example.com", "password": "correct horse"})
    assert outbox.sent[-1][1].startswith("Kod Lumis anda")
    client.post("/auth/register", headers={"Accept-Language": "zh-CN"},
                json={**CONSENT, "email": "zh@example.com", "password": "correct horse"})
    assert "验证码" in outbox.sent[-1][1]


def test_unverified_error_in_the_person_language(verify_env):
    client, _ = verify_env
    h = auth(register(client))
    r = client.post("/screenings?lang=ms", headers=h, files={"image": ("p.jpg", photo(), "image/jpeg")})
    assert r.status_code == 403 and r.json()["detail"]["message"].startswith("Sila sahkan")


def test_accounts_from_before_verification_keep_working(tmp_path):
    """The live database: accounts made with v1.1 must not be locked out when verification is switched on."""
    client, _ = make_client(tmp_path)
    with client:
        h = auth(register(client, "old@example.com"))
    client2, outbox = make_client(tmp_path, email_verification=True)     # same database, verification now on
    with client2:
        assert client2.get("/me", headers=h).json()["email_verified"] is True
        assert screen(client2, h).status_code == 201
        assert outbox.sent == []


def test_email_failure_does_not_break_signup(tmp_path):
    class Broken:
        def send(self, *a):
            raise ConnectionRefusedError()
    settings = Settings(database_url=f"sqlite:///{(tmp_path / 'test.db').as_posix()}", image_dir=tmp_path / "img",
                        jwt_secret="test-secret-at-least-32-characters-long", email_verification=True)
    with TestClient(create_app(settings, predictor=FakePredictor(), mailer=Broken())) as client:
        assert register(client).status_code == 201


# ---------------------------------------------------------------- CAPTCHA

def test_captcha_required_when_configured(tmp_path):
    captcha = FakeCaptcha()
    client, _ = make_client(tmp_path, captcha=captcha)
    with client:
        r = register(client)
        assert r.status_code == 400 and r.json()["detail"]["code"] == "captcha_failed"
        r = register(client, captcha_token="bad")
        assert r.status_code == 400
        assert register(client, captcha_token="good-token").status_code == 201
        assert captcha.calls[-1][0] == "good-token"


def test_captcha_down_fails_closed(tmp_path):
    client, _ = make_client(tmp_path, captcha=FakeCaptcha(down=True))
    with client:
        r = register(client, captcha_token="good-token")
        assert r.status_code == 503 and r.json()["detail"]["code"] == "captcha_unavailable"
        with client.app.state.session_factory() as db:
            assert db.query(User).count() == 0


def test_no_captcha_without_secret(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        assert client.app.state.captcha is None
        assert register(client).status_code == 201


# ---------------------------------------------------------------- rate limits

def test_rate_limiter_window():
    now = [0.0]
    limiter = RateLimiter(rules={"t": (3, 60)}, clock=lambda: now[0])
    for _ in range(3):
        limiter.hit("t", "k")
    with pytest.raises(HTTPException) as e:
        limiter.hit("t", "k")
    assert e.value.status_code == 429 and e.value.detail["retry_after"] == 61
    limiter.hit("t", "other")                    # other keys are counted apart
    now[0] = 61
    limiter.hit("t", "k")                        # the window moved on


def test_rate_limiter_off():
    limiter = RateLimiter(enabled=False, rules={"t": (1, 60)})
    for _ in range(5):
        limiter.hit("t", "k")


def test_login_limited_per_email(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        register(client)
        for _ in range(10):
            r = client.post("/auth/login", data={"username": "new@example.com", "password": "wrong password"})
            assert r.status_code == 401
        r = client.post("/auth/login", data={"username": "new@example.com", "password": "correct horse"})
        assert r.status_code == 429 and r.json()["detail"]["code"] == "rate_limited"
        assert "Retry-After" in r.headers


def test_register_limited_per_ip_using_the_last_forwarded_address(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        for i in range(10):
            # the first address is made up by the caller each time; the last one is what Cloud Run saw
            hdr = {"X-Forwarded-For": f"10.0.0.{i}, 203.0.113.7"}
            assert client.post("/auth/register", headers=hdr, json={**CONSENT, "email": f"u{i}@example.com",
                                                                     "password": "correct horse"}).status_code == 201
        r = client.post("/auth/register", headers={"X-Forwarded-For": "10.9.9.9, 203.0.113.7"},
                        json={**CONSENT, "email": "u99@example.com", "password": "correct horse"})
        assert r.status_code == 429
        r = client.post("/auth/register", headers={"X-Forwarded-For": "198.51.100.1"},
                        json={**CONSENT, "email": "u100@example.com", "password": "correct horse"})
        assert r.status_code == 201


# ---------------------------------------------------------------- settings and email

def test_production_refuses_verification_without_smtp():
    s = Settings(environment="production", jwt_secret="x" * 40, database_url="postgresql://h/db",
                 contact_email="lumisapp@proton.me", image_bucket="b", email_verification=True)
    with pytest.raises(RuntimeError, match="SMTP_HOST"):
        s.check()
    Settings(environment="production", jwt_secret="x" * 40, database_url="postgresql://h/db",
             contact_email="lumisapp@proton.me", image_bucket="b", email_verification=True,
             smtp_host="smtp.example.com", email_from="Lumis <a@example.com>").check()


def test_mailer_choice():
    assert isinstance(make_mailer(Settings(smtp_host="smtp.example.com", email_from="a@example.com")), SmtpMailer)
    assert make_mailer(Settings(environment="production")) is None
    assert make_mailer(Settings()) is not None                        # development: written to the log


@pytest.mark.parametrize("lang", ["en", "ms", "zh"])
def test_email_text(lang):
    subject, body = verification_email("042917", lang, Settings(contact_email="lumisapp@proton.me"))
    assert "042917" in subject and "042917" in body and "lumisapp@proton.me" in body and "24" in body


# ---------------------------------------------------------------- what the app is told, and the widget page

def test_auth_options(tmp_path):
    client, _ = make_client(tmp_path)
    with client:
        assert client.get("/auth/options").json() == {"captcha": False, "email_verification": False}
        assert client.get("/auth/captcha").status_code == 404
    client, _ = make_client(tmp_path, captcha=FakeCaptcha(), email_verification=True,
                            turnstile_secret="s", turnstile_site_key="0x4AAA-site-key")
    with client:
        assert client.get("/auth/options").json() == {"captcha": True, "email_verification": True}
        r = client.get("/auth/captcha?lang=zh")
        assert r.status_code == 200 and 'data-sitekey="0x4AAA-site-key"' in r.text and 'data-language="zh-cn"' in r.text
        assert "LumisCaptcha.postMessage" in r.text and 'data-theme="auto"' in r.text and 'data-size="flexible"' in r.text
        assert 'data-theme="dark"' in client.get("/auth/captcha?theme=dark").text
        assert 'data-theme="auto"' in client.get("/auth/captcha?theme=%22%3E").text  # anything else: auto
        assert "challenges.cloudflare.com" in r.headers["content-security-policy"]


def test_turnstile_keys_come_in_pairs():
    with pytest.raises(RuntimeError, match="TURNSTILE"):
        Settings(turnstile_secret="s").check()
