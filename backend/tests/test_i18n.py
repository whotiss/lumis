"""Languages (app/i18n.py): English, Bahasa Malaysia and Simplified Chinese, chosen by the app's Accept-Language."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from app.i18n import CLINIC_ACCESS, CONDITION_FIELDS, LANGS, MESSAGES, WORDING, lang_from
from app.main import CONDITIONS_FILE
from app.wording import _EN, BAND_LABELS, CHANGE_NOTE, PHOTO_CHECK_TEXT

from .test_api import env, screen, signup  # noqa: F401  (env is a fixture)

CONDITIONS = json.loads(CONDITIONS_FILE.read_text(encoding="utf-8"))
I18N = json.loads((Path(CONDITIONS_FILE).parent / "conditions_i18n.json").read_text(encoding="utf-8"))
CLINICS = json.loads((Path(CONDITIONS_FILE).parent / "clinics.json").read_text(encoding="utf-8"))["clinics"]


@pytest.mark.parametrize("override,header,want", [
    (None, None, "en"), (None, "ms-MY,ms;q=0.9,en;q=0.8", "ms"), (None, "zh-CN", "zh"), (None, "zh-Hans-MY", "zh"),
    (None, "fr-FR,zh;q=0.5", "zh"), (None, "en-GB", "en"), (None, "mss", "en"), ("ms", "zh-CN", "ms"),
    ("fr", "zh-CN", "zh")])
def test_language_choice(override, header, want):
    assert lang_from(override, header) == want


def english_wording_keys():
    keys = set(_EN) | {f"band_{b}" for b in BAND_LABELS} | {"disclaimer", "result_disclaimer"}
    keys |= {f"{code}_{part}" for code in PHOTO_CHECK_TEXT for part in ("headline", "advice")}
    keys |= {f"change_note_{k}" for k in CHANGE_NOTE}
    return keys


@pytest.mark.parametrize("lang", ["ms", "zh"])
def test_every_sentence_is_translated(lang):
    assert set(WORDING[lang]) == english_wording_keys()
    for key, text in WORDING[lang].items():
        assert text.strip(), key
        assert ("{name}" in text) == ("{name}" in _EN.get(key, "")), key      # same placeholders as English
        assert "Claude" not in text and "Claude" not in _EN.get(key, "")


@pytest.mark.parametrize("lang", ["ms", "zh"])
def test_every_condition_is_translated(lang):
    for c in CONDITIONS:
        tr = I18N[c["id"]][lang]
        assert set(tr) == set(CONDITION_FIELDS), c["id"]
        assert all(v.strip() for v in tr.values()), c["id"]


def test_every_clinic_note_and_message_is_translated():
    assert {c["access"] for c in CLINICS} <= set(CLINIC_ACCESS)
    for table in (CLINIC_ACCESS, MESSAGES):
        for english, tr in table.items():
            assert set(tr) == set(LANGS) - {"en"}, english


@pytest.mark.parametrize("lang,headline,name,band", [
    ("ms", "Ini paling menyerupai Jerawat.", "Jerawat", "Keyakinan tinggi"),
    ("zh", "这看起来最像痤疮（暗疮）。", "痤疮（暗疮）", "可信度高")])
def test_result_in_the_person_language(env, lang, headline, name, band):
    client, fake, _ = env
    h = signup(client)
    fake.logits = np.array([5.0, 0, 0, 0, 0])                      # acne, high
    body = screen(client, {**h, "Accept-Language": lang}).json()
    assert body["headline"] == headline and body["condition"]["name"] == name and body["band_label"] == band
    assert body["disclaimer"] == WORDING[lang]["result_disclaimer"]
    assert body["explanation"]["what_it_is"] == I18N["acne"][lang]["about"]
    # History follows the language of each request
    assert client.get("/screenings", headers=h).json()[0]["headline"] == "This looks most like Acne."
    assert client.get("/screenings", headers={**h, "Accept-Language": lang}).json()[0]["headline"] == headline


def test_photo_check_and_errors_in_the_person_language(env):
    client, fake, _ = env
    h = signup(client)
    fake.status = "no_skin"
    d = screen(client, {**h, "Accept-Language": "zh-CN"}).json()["detail"]
    assert d["headline"] == "未检测到皮肤。" and d["disclaimer"] == WORDING["zh"]["disclaimer"]
    r = client.post("/auth/login", data={"username": "zan@example.com", "password": "wrong"},
                    headers={"Accept-Language": "ms"})
    assert r.status_code == 401 and r.json()["detail"] == "E-mel atau kata laluan salah."


def test_conditions_and_clinics_in_the_person_language(env):
    client, _, _ = env
    zh = client.get("/conditions", headers={"Accept-Language": "zh"}).json()
    assert {c["id"]: c["name"] for c in zh}["scabies"] == "疥疮"
    assert [c["id"] for c in zh] == [c["id"] for c in client.get("/conditions").json()]     # same order
    notes = {c["access"] for c in client.get("/clinics", headers={"Accept-Language": "ms"}).json()["clinics"]}
    assert notes <= {tr["ms"] for tr in CLINIC_ACCESS.values()}
    assert not any(re.search(r"[A-Za-z]{4,} to book", n) for n in notes)
