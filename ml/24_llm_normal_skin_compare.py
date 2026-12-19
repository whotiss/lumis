"""Lumis 24: can a larger multimodal model tell normal skin from a skin problem? (Claude, Gemini, GPT)

NOT RUN YET. Written 2026-12-14, to be run after the CP2 report is submitted (2026-12-24). Nothing here is used by the
backend: the live app keeps Claude Haiku and the settings decided in notebooks 21 to 23.

Why: the model has no "normal skin" class, so a photo of healthy skin still gets one of the five conditions. Notebook 22
asked Claude Haiku whether there was a visible skin change; it called 71% of 31 healthy photos normal against a rule of
80%, so the change gate stayed off and notebook 23 added a note instead. This script asks the same question of other
models, on the same photos, under one rule fixed before any of them is run.

RULE (fixed 2026-12-14, before running; do not change it after seeing results)
A model passes only if, on the photos below:
  1. it answers NO (normal skin) for at most 2% of the condition photos;   <- calling a real condition normal is the
                                                                            costly error, so this limit is strict
  2. it answers NO for at least 50% of the healthy-skin photos;
  3. at least 95% of calls give a usable answer on the first try.
Only a clear NO counts as "normal". UNSURE counts as not normal. If no model passes, the result is reported as tested
and not good enough, and nothing in the app changes. If more than one passes, the one with the fewest NO answers on
condition photos is preferred; ties go to the higher healthy-skin rate.

PHOTOS (manifest CSV with columns: path,group   where group is "condition" or "healthy")
  - condition: SCIN validation photos (all show one of the five conditions). Do NOT use SCIN test photos: notebook 23
    already used them for a one-time decision.
  - healthy: a NEW set of at least 50 healthy-skin photos, taken with consent and not the 31 in photo_check/healthy_skin/
    (those were used to choose notebook 23's rule, so they would flatter every model). Fewer than 50 means no decision.

Using Gemini or GPT in the app would also mean sending users' photos to another company, so the PDPA consent text
(backend/app/consent.py) and the report would have to name it before any switch.

Usage (keys come from the environment and are never printed):
    set ANTHROPIC_API_KEY / GEMINI_API_KEY / OPENAI_API_KEY for the providers you test
    python 24_llm_normal_skin_compare.py manifest.csv --out results_24 \
        --claude claude-opus-5-5 --claude claude-haiku-5-5 --gemini <gemini model id> --openai <gpt model id>

Answers are cached in <out>/cache.json, so an interrupted run continues where it stopped. The decision is saved once
in <out>/decision.json; running again shows it and does not overwrite it (use --rerun-label to save a separate rerun).
"""
import argparse
import base64
import csv
import json
import mimetypes
import os
import sys
import time
from pathlib import Path

RULE = {"max_no_on_condition": 0.02, "min_no_on_healthy": 0.50, "min_first_try": 0.95, "min_healthy_photos": 50,
        "fixed_on": "2026-12-14"}

PROMPT = (
    "This is a photo submitted to a skin-screening app. Look only at the skin in the photo. "
    "Is there a visible skin change, such as a rash, spots, bumps, a patch, scaling, blisters or discoloration? "
    "Answer with exactly one word: YES if there is a visible skin change, NO if the skin looks normal, "
    "or UNSURE if you cannot tell. Do not name a condition."
)


def parse_answer(text: str) -> str | None:
    """First word of the reply, if it is one of the three allowed answers."""
    if not text:
        return None
    word = text.strip().split()[0].strip(".,:;!*\"'").upper() if text.strip() else ""
    return word if word in {"YES", "NO", "UNSURE"} else None


def load_image(path: str) -> tuple[bytes, str]:
    data = Path(path).read_bytes()
    mime = mimetypes.guess_type(path)[0] or "image/jpeg"
    return data, mime


# ---------- providers: each returns the raw reply text ----------

def ask_claude(model: str, data: bytes, mime: str) -> str:
    import anthropic
    client = anthropic.Anthropic()  # reads ANTHROPIC_API_KEY
    msg = client.messages.create(
        model=model, max_tokens=5, temperature=0,
        messages=[{"role": "user", "content": [
            {"type": "image", "source": {"type": "base64", "media_type": mime,
                                         "data": base64.b64encode(data).decode()}},
            {"type": "text", "text": PROMPT}]}])
    return "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")


def ask_gemini(model: str, data: bytes, mime: str) -> str:
    from google import genai
    from google.genai import types
    client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY"))
    resp = client.models.generate_content(
        model=model, contents=[types.Part.from_bytes(data=data, mime_type=mime), PROMPT],
        config=types.GenerateContentConfig(temperature=0, max_output_tokens=5))
    return resp.text or ""


def ask_openai(model: str, data: bytes, mime: str) -> str:
    from openai import OpenAI
    client = OpenAI()  # reads OPENAI_API_KEY
    url = f"data:{mime};base64,{base64.b64encode(data).decode()}"
    resp = client.chat.completions.create(
        model=model, temperature=0, max_tokens=5,
        messages=[{"role": "user", "content": [
            {"type": "image_url", "image_url": {"url": url}},
            {"type": "text", "text": PROMPT}]}])
    return resp.choices[0].message.content or ""


ASK = {"claude": ask_claude, "gemini": ask_gemini, "openai": ask_openai}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("manifest")
    ap.add_argument("--out", default="results_24")
    for p in ASK:
        ap.add_argument(f"--{p}", action="append", default=[], metavar="MODEL_ID")
    ap.add_argument("--rerun-label", help="save a separate rerun instead of the one-time decision")
    args = ap.parse_args()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    decision_path = out / (f"rerun_{args.rerun_label}.json" if args.rerun_label else "decision.json")
    if decision_path.exists():
        print(f"A decision is already saved in {decision_path}; it is shown and kept:\n")
        print(decision_path.read_text())
        return

    rows = list(csv.DictReader(open(args.manifest, newline="", encoding="utf-8")))
    groups = {r["group"] for r in rows}
    if not rows or not groups <= {"condition", "healthy"}:
        sys.exit("The manifest needs columns path,group with group = condition or healthy.")
    n_healthy = sum(r["group"] == "healthy" for r in rows)
    if n_healthy < RULE["min_healthy_photos"]:
        sys.exit(f"Only {n_healthy} healthy-skin photos; the rule needs at least {RULE['min_healthy_photos']}. "
                 "No decision.")

    models = [(p, m) for p in ASK for m in getattr(args, p)]
    if not models:
        sys.exit("Name at least one model, e.g. --claude claude-opus-5-5")

    cache_path = out / "cache.json"
    cache = json.loads(cache_path.read_text()) if cache_path.exists() else {}

    for provider, model in models:
        key = f"{provider}:{model}"
        answers = cache.setdefault(key, {})
        for i, r in enumerate(rows, 1):
            if r["path"] in answers:
                continue
            data, mime = load_image(r["path"])
            first_try, answer, raw = True, None, ""
            for attempt in range(3):
                try:
                    raw = ASK[provider](model, data, mime)
                    answer = parse_answer(raw)
                except Exception as exc:  # network or API error: try again, never print the key
                    raw = f"error: {type(exc).__name__}"
                if answer:
                    break
                first_try = False
                time.sleep(2 * (attempt + 1))
            answers[r["path"]] = {"answer": answer, "first_try": first_try and answer is not None,
                                  "group": r["group"], "raw": raw[:40]}
            if i % 20 == 0:
                cache_path.write_text(json.dumps(cache, indent=1))
                print(f"{key}: {i}/{len(rows)}")
        cache_path.write_text(json.dumps(cache, indent=1))

    results = {}
    for provider, model in models:
        key = f"{provider}:{model}"
        a = cache[key]
        cond = [v for v in a.values() if v["group"] == "condition"]
        healthy = [v for v in a.values() if v["group"] == "healthy"]
        no_cond = sum(v["answer"] == "NO" for v in cond) / max(len(cond), 1)
        no_healthy = sum(v["answer"] == "NO" for v in healthy) / max(len(healthy), 1)
        first = sum(v["first_try"] for v in a.values()) / max(len(a), 1)
        passed = (no_cond <= RULE["max_no_on_condition"] and no_healthy >= RULE["min_no_on_healthy"]
                  and first >= RULE["min_first_try"])
        results[key] = {"n_condition": len(cond), "n_healthy": len(healthy),
                        "no_on_condition": round(no_cond, 4), "no_on_healthy": round(no_healthy, 4),
                        "first_try": round(first, 4), "passes_rule": passed}

    passing = sorted((k for k, v in results.items() if v["passes_rule"]),
                     key=lambda k: (results[k]["no_on_condition"], -results[k]["no_on_healthy"]))
    decision = {"rule": RULE, "prompt": PROMPT, "results": results,
                "chosen": passing[0] if passing else None,
                "note": "Reported as tested; the app changes only after the consent text names any new provider."}
    decision_path.write_text(json.dumps(decision, indent=1))
    print(json.dumps(decision, indent=1))


if __name__ == "__main__":
    main()
