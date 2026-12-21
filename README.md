<p align="center">
  <img src="docs/readme/hero.png" alt="Lumis: a skin-screening aid for Malaysia. Home, result and dermatologist screens of the app." width="100%">
</p>

<p align="center">
  <img alt="Flutter" src="https://img.shields.io/badge/Flutter-Android%20%26%20iOS-4C46D1?style=flat-square&logo=flutter&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Python-4C46D1?style=flat-square&logo=fastapi&logoColor=white">
  <img alt="Model" src="https://img.shields.io/badge/Model-MedSigLIP--448%20%2B%20calibrated%20classifier-4C46D1?style=flat-square">
  <img alt="Claude" src="https://img.shields.io/badge/Explanations-Claude%20Haiku%205.5-4C46D1?style=flat-square&logo=anthropic&logoColor=white">
  <img alt="Cloud Run" src="https://img.shields.io/badge/Google%20Cloud%20Run-Singapore-4C46D1?style=flat-square&logo=googlecloud&logoColor=white">
  <img alt="Languages" src="https://img.shields.io/badge/Languages-English%20%C2%B7%20Melayu%20%C2%B7%20%E4%B8%AD%E6%96%87-4C46D1?style=flat-square">
  <img alt="Version" src="https://img.shields.io/badge/version-1.2.0-1C1B3A?style=flat-square">
</p>

<p align="center">
  <a href="#-at-a-glance"><b>At a glance</b></a> ·
  <a href="#-the-app"><b>The app</b></a> ·
  <a href="#-how-it-works"><b>How it works</b></a> ·
  <a href="#-the-data"><b>The data</b></a> ·
  <a href="#-how-the-model-was-refined"><b>Refining the model</b></a> ·
  <a href="#-usability-study"><b>Usability</b></a> ·
  <a href="#-run-it-yourself"><b>Run it</b></a>
</p>

> [!IMPORTANT]
> **Lumis is a screening aid, not a medical diagnosis.** It always picks the closest of five conditions, even for
> normal skin, and it cannot recognize skin cancer or any condition outside the five. Only a doctor can diagnose a
> skin condition.

**Lumis** is a final-year Capstone project at Sunway University. You photograph a skin concern, and Lumis tells you
which of five conditions common in Malaysia it looks most like (**acne, eczema, psoriasis, scabies or a fungal
infection**), how sure it is, what is visible in the photo, and where the nearest dermatologist is. It runs on
Android and iPhone in English, Malay and Chinese, against a server in Singapore.

<br>

## ✦ At a glance

<table>
  <tr>
    <td align="center" width="33%"><h1>69.4%</h1><sub><b>accuracy on 121 held-out phone photos</b><br>vs 45.5% for the first model and 55.4% for Claude asked directly</sub></td>
    <td align="center" width="33%"><h1>87.8%</h1><sub><b>right when Lumis says “High confidence”</b><br>which it says for 68% of phone photos</sub></td>
    <td align="center" width="33%"><h1>91.8</h1><sub><b>System Usability Scale, 21 participants</b><br>benchmark 68 · all 21 above it</sub></td>
  </tr>
  <tr>
    <td align="center"><h1>73</h1><sub><b>dermatology places in the Klang Valley</b><br>each linked to a dermatologist in the PDM directory</sub></td>
    <td align="center"><h1>~4 s</h1><sub><b>per screening, photo to result</b><br>median 4.10 s on the server, 3.88 s on an iPhone</sub></td>
    <td align="center"><h1>190 / 190</h1><sub><b>non-skin photos stopped by the skin gate</b><br>and 0 of 121 real phone photos wrongly turned away</sub></td>
  </tr>
</table>

<br>

## ✦ The app

Every screen below is the real Flutter app (dark theme). The result screen is the Figma redraw from the report, which
shows a placeholder where the user's photo would be.

#### Getting started

<table>
  <tr>
    <td align="center"><img src="docs/readme/screens/welcome.png" width="170" alt="Welcome screen"><br><sub><b>Welcome</b><br>language picker</sub></td>
    <td align="center"><img src="docs/readme/screens/consent.png" width="170" alt="Consent screen"><br><sub><b>Consent</b><br>versioned, PDPA</sub></td>
    <td align="center"><img src="docs/readme/screens/create_account.png" width="170" alt="Create account with robot check"><br><sub><b>Create account</b><br>robot check (v1.2)</sub></td>
    <td align="center"><img src="docs/readme/screens/check_email.png" width="170" alt="Check your email screen"><br><sub><b>Check your email</b><br>6-digit code (v1.2)</sub></td>
  </tr>
</table>

#### A screening

<table>
  <tr>
    <td align="center"><img src="docs/readme/screens/home.png" width="170" alt="Home screen"><br><sub><b>Home</b></sub></td>
    <td align="center"><img src="docs/readme/screens/what_checking.png" width="170" alt="What are you checking"><br><sub><b>What are you checking?</b><br>asked before the camera</sub></td>
    <td align="center"><img src="docs/readme/screens/camera.png" width="170" alt="Camera with square guide"><br><sub><b>Camera</b><br>square guide, light and steadiness hints</sub></td>
    <td align="center"><img src="docs/readme/screens/camera_front.png" width="170" alt="Front camera"><br><sub><b>Front camera</b><br>20 to 30 cm tip (v1.2)</sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/readme/screens/questions.png" width="170" alt="Optional questions"><br><sub><b>A few questions</b><br>optional, shown to the doctor</sub></td>
    <td align="center"><img src="docs/readme/screens/analyzing.png" width="170" alt="Analyzing screen"><br><sub><b>Analyzing</b><br>about 4 seconds</sub></td>
    <td align="center"><img src="docs/readme/screens/result.png" width="170" alt="Result screen"><br><sub><b>Result</b><br>condition, band, advice, PDF</sub></td>
    <td align="center"><img src="docs/readme/screens/explanation.png" width="170" alt="Result explanation"><br><sub><b>Explanation</b><br>“In your photo” by Claude</sub></td>
  </tr>
</table>

#### Everything around it

<table>
  <tr>
    <td align="center"><img src="docs/readme/screens/clinics.png" width="170" alt="Dermatologists near you"><br><sub><b>Dermatologists near you</b><br>map, call, directions</sub></td>
    <td align="center"><img src="docs/readme/screens/photo_check.png" width="170" alt="No skin detected"><br><sub><b>Photo check</b><br>no skin, no result</sub></td>
    <td align="center"><img src="docs/readme/screens/history.png" width="170" alt="History"><br><sub><b>History</b></sub></td>
    <td align="center"><img src="docs/readme/screens/conditions.png" width="170" alt="About the conditions"><br><sub><b>About the conditions</b></sub></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/readme/screens/settings.png" width="170" alt="Settings"><br><sub><b>Settings</b><br>theme, language, privacy</sub></td>
    <td align="center"><img src="docs/readme/screens/consent_notice.png" width="170" alt="Consent notice"><br><sub><b>Consent notice</b><br>EN · MS · 中文</sub></td>
    <td colspan="2" valign="middle">
      <sub>
      <b>Design notes</b><br>
      • Confidence is a three-step star scale, never a percentage, and never red or green.<br>
      • The photo is cropped to the square guide: the first real phone photo was a small patch in a big frame.<br>
      • The clinic list shows A to Z at once and re-sorts by distance when the phone finds its location.<br>
      • Every result says Lumis always picks one of five, even for normal skin.<br>
      • The app holds no clinical wording: every sentence about a result comes from the server.
      </sub>
    </td>
  </tr>
</table>

<br>

## ✦ How it works

<p align="center">
  <img src="docs/readme/how_it_works.png" alt="Lumis system design: capture on the phone, screen on Cloud Run with the model and Claude in parallel, explain, refer to a clinic; model development in Colab; data and security." width="100%">
</p>

### One screening, step by step

```mermaid
sequenceDiagram
    autonumber
    participant App as 📱 Lumis app
    participant API as ⚙️ FastAPI · Cloud Run
    participant Model as ✦ Model v3 · ONNX
    participant Claude as 💬 Claude Haiku 5.5
    participant DB as 🗄️ Neon PostgreSQL

    App->>API: POST /screenings (cropped photo, optional answers)
    API->>API: Consent version current? Photo check (skin pixels, energy score)
    par runs side by side
        API->>Model: MedSigLIP embedding → PCA 256 → logistic regression → temperature
    and
        API->>Claude: Is skin visible? Describe it. How typical is it of each of the five?
    end
    Claude-->>API: Structured JSON (waited for at most 4.5 s)
    Model-->>API: Top condition and calibrated probability
    API->>API: Band rules (High ≥ 0.64, scabies never High), wording filter on Claude's text
    alt Claude sees no skin
        API-->>App: "No skin detected" · nothing shown, nothing saved
    else skin
        API->>DB: Save the screening (photo only if the user agreed)
        API-->>App: Condition, band, advice, explanation, screening-aid statement
    end
    App->>API: POST /clinics/nearby (location in the body, never stored or logged)
    API-->>App: 73 PDM-listed places, nearest first
```

### What a result can say

| Band | When | Headline | Advice |
|---|---|---|---|
| ✦ **High confidence** | calibrated top probability ≥ 0.64, and never for scabies | *This looks most like [condition].* | If it does not improve, spreads or worries you, please see a doctor. |
| ✧ **Low confidence** | below 0.64 | *Possibly [condition], but Lumis isn't sure.* | Please don't rely on it; have it checked by a doctor, ideally a dermatologist. Clinics offered. |
| ◌ **Inconclusive** | below the referral threshold (model v1; v3's 0.20 can't be reached with five classes) | *Lumis can't tell what this is from this photo.* | No condition named. See a doctor or retake the photo. |
| **Scabies, any band** | predicted condition is scabies | as above, never High | Needs a doctor to confirm and treat, and can spread, so see a doctor soon. |
| **Claude: not typical** | Claude judges the photo not typical of the condition | unchanged | The photo does not look typical for this; have a doctor check it. |

The app never shows a percentage. The probability is still computed and stored with every screening.

### What Claude is allowed to do (and not)

Claude Haiku 5.5 sees the photo, but in a role fixed in writing before any code was written:

| Rule | How it is enforced |
|---|---|
| Claude never chooses or changes the condition or the band | The model's output is final; Claude can only add caution |
| **Skin gate:** no skin, no result | Adopted only after catching ≥ 80% of non-skin images with ≤ 2% of real photos rejected. Result: **190 of 190** caught, **0%** of SCIN photos rejected |
| **Description:** one or two sentences about what is visible | Code filter: ≤ 2 sentences, ≤ 50 words, about 60 condition, cause and treatment words blocked. Shown for **99.2%** of photos, median reading grade **7.2** |
| **Fit:** asked about all five conditions in alphabetical order | So the question never reveals Lumis's pick. Only a fixed sentence is shown |
| The result never waits long | Runs in parallel with the model, cut off at 4.5 s. Median **1.93 s**; it finished first in every measured run |
| Everything is recorded | Each screening stores Claude's answer, the prompt version, the filter outcome and the time taken |

Two ideas that would have given Claude more say were tested and rejected on their own pre-declared rules: letting
Claude lower the band when it disagreed (shown results would fall from 46.3% to 19.0%), and combining Claude's own
pick with the model (average sensitivity −3.3 points).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/latency-dark.svg">
  <img alt="Timing of one screening: photo check in milliseconds, model 2.5 to 4.2 seconds, Claude median 1.93 seconds in parallel; total median 4.10 seconds." src="docs/readme/charts/latency-light.svg" width="100%">
</picture>

<details>
<summary><b>Architecture, screen flow and database diagrams</b></summary>
<br>

| Three-tier architecture | Sequence of one screening |
|---|---|
| <img src="docs/report/figures/fig_architecture.png" alt="Architecture" width="420"> | <img src="docs/report/figures/fig_sequence.png" alt="Sequence" width="420"> |
| **Screen flow** | **Database (ERD)** |
| <img src="docs/report/figures/fig_flow.png" alt="Screen flow" width="420"> | <img src="docs/report/figures/fig_erd.png" alt="Entity relationship diagram" width="420"> |

</details>

<br>

## ✦ The data

Two public datasets, used very differently. **DermNet** is an atlas of clinical photographs taken by professionals.
**SCIN** (Skin Condition Image Network, Google) holds phone photos that adults in the United States took of their own
skin, with dermatologist labels and skin-type estimates. Images are never bundled in the app or in this repository.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/data_pipeline-dark.svg">
  <img alt="DermNet: about 19,500 images, 7,229 in the five categories, 6,657 after cleaning, 6,492 after removing non-skin images, 972 test images checked by hand. SCIN: 10,408 images, 1,268 photos in 603 labeled cases, 121 test cases." src="docs/readme/charts/data_pipeline-light.svg" width="100%">
</picture>

**Cleaning DermNet.** Unreadable and tiny images were dropped, byte-identical duplicates removed (and dropped as label
conflicts when their labels differed), and near-duplicates grouped with a 64-bit perceptual hash so a group never
spans training and test. Grad-CAM heatmaps then showed the scabies class held photos of insects with no skin in them,
so 165 non-skin images were found (skin-color share plus file-name search) and removed. The split is 70 / 15 / 15
per class with a fixed seed, and no test image ever moved into training.

**Splitting SCIN by case.** A case joins a Lumis class when at least half of the dermatologists' weight falls on that
class. Photos of the same case, and identical photos shared between cases, always stay in the same split.
221 lower-agreement cases (0.25 to 0.5) were used for training only, weighted by their agreement.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/classes-dark.svg">
  <img alt="DermNet images per condition: eczema 1,998, psoriasis 1,677, tinea 1,472, acne 855, scabies 490. SCIN cases: eczema 385, tinea 93, psoriasis 66, acne 51, scabies 8." src="docs/readme/charts/classes-light.svg" width="100%">
</picture>

<details>
<summary><b>Split tables</b></summary>
<br>

| DermNet split v2 | Train | Validation | Test | Total |
|---|---:|---:|---:|---:|
| Acne and rosacea | 597 | 129 | 129 | 855 |
| Eczema (incl. atopic dermatitis) | 1,402 | 299 | 297 | 1,998 |
| Psoriasis and related | 1,172 | 250 | 255 | 1,677 |
| Scabies and infestations | 344 | 71 | 75 | 490 |
| Tinea and fungal infections | 1,026 | 225 | 221 | 1,472 |
| **Total** | **4,541** | **974** | **977** | **6,492** |

Five more non-skin images were found in the test split during skin-tone labeling, leaving **972** test images.

| SCIN (cases) | Train | Validation | Test | Photos, all splits |
|---|---:|---:|---:|---:|
| Acne | 31 | 10 | 10 | 102 |
| Eczema | 231 | 77 | 77 | 824 |
| Psoriasis | 40 | 13 | 13 | 131 |
| Scabies | 4 | 2 | 2 | 18 |
| Tinea | 55 | 19 | 19 | 193 |
| **Total** | **361** | **121** | **121** | **1,268** |

</details>

**A Malaysian case mix.** Balanced class weights make a model treat all five conditions as equally common, which
over-predicts the rarest one. A study of about 58,000 patients at Hospital Kuala Lumpur gave a local mix, used as an
independent check on the prior adjustment rather than applied directly (it would have traded tinea sensitivity for
eczema accuracy, and tinea mistaken for eczema can lead to steroid cream on a fungal infection).

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/case_mix-dark.svg">
  <img alt="Share of each condition: DermNet eczema 31%, psoriasis 26%, tinea 23%, acne 13%, scabies 8%. Malaysian case mix: eczema 55%, psoriasis 14%, tinea 12%, acne 14%, scabies 5%." src="docs/readme/charts/case_mix-light.svg" width="100%">
</picture>

**Skin tone.** DermNet records no skin tone, so all 972 test images were labeled by hand into Fitzpatrick groups,
blind to the diagnosis. A computed measure (ITA) was tried first and failed (23% exact agreement), and is reported as
a negative result. Relabeling 100 images 24 days later gave 85.7% agreement, but against SCIN's dermatologists the
manual labels agreed only 54% of the time and leaned lighter in 44 of 46 disagreements. The headline fairness results
therefore use the dermatologists' own labels on SCIN.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/skin_tone-dark.svg">
  <img alt="Skin types: DermNet test images 88% types I to II, 9% III to IV, 2% V to VI. SCIN test cases 36% I to II, 45% III to IV, 13% V to VI, 7% not judged." src="docs/readme/charts/skin_tone-light.svg" width="100%">
</picture>

<br>

## ✦ How the model was refined

Every step ended with a measurement, and that measurement decided the next step.

```mermaid
flowchart LR
    A["<b>Model v1</b><br>EfficientNet-B0 on DermNet<br>65.5% on DermNet test"] --> B["<b>Phone-photo check</b><br>v1 falls to 37.7%<br>on 517 SCIN cases"]
    B --> C["<b>Model v2</b><br>fine-tuned on phone photos<br>❌ learned a shortcut"]
    C --> D["<b>Foundation encoders</b><br>MedSigLIP-448 + classifier<br>vs v1 vs Claude"]
    D --> E["<b>Add-on round</b><br>5 add-ons<br>❌ none adopted"]
    E --> F["<b>Model v3</b><br>one-time test<br>✅ 69.4% on phone photos"]
    style F fill:#4C46D1,color:#fff,stroke:#4C46D1
```

**Three rules held throughout.** Every choice a result could influence was written down, with its threshold and date,
before the evaluation that applied it. Each test set was opened once: the notebooks that use one stop if run a second
time and show the saved result instead. And results that went against the plan are reported as they came out.

### Step 1 · Model v1: transfer learning on DermNet

Three ImageNet backbones, the same pipeline (224 px, head first, then the top 35% fine-tuned), compared on validation:

| Backbone | Parameters | Accuracy | Macro F1 | Macro sensitivity | Macro specificity |
|---|---:|---:|---:|---:|---:|
| MobileNetV2 | 2.26 M | 61.7% | 0.615 | 63.4% | 90.0% |
| **EfficientNet-B0** ✓ | **4.06 M** | 65.4% | 0.652 | **68.0%** | 91.1% |
| ResNet50 | 23.60 M | 66.4% | 0.656 | 65.9% | 91.2% |

EfficientNet-B0 won on macro sensitivity, the measure a screening tool should put first, with about a sixth of
ResNet50's parameters. Then came temperature scaling (calibration error 0.065 → 0.031), prior adjustment (tau 0.75),
confidence bands set by a rule fixed in advance, and a **scabies rule** after Grad-CAM showed a single small central
lesion being read as scabies at up to 97% confidence. On the one-time DermNet test v1 reached **65.5% accuracy,
66.1% macro sensitivity and 91.0% macro specificity**.

### Step 2 · The phone-photo gap

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/domain_gap-dark.svg">
  <img alt="Model v1 on DermNet vs phone photos: accuracy 65.5% to 37.7%, average sensitivity 66.1% to 37.2%, results rated High 32.3% to 7.0%." src="docs/readme/charts/domain_gap-light.svg" width="100%">
</picture>

### Step 3 · Model v2, and why it was rejected

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/v2_shortcut-dark.svg">
  <img alt="SCIN validation: always eczema 63.6% accuracy, 20% average sensitivity; v1 37.2% and 46.7%; v2 64.5% and 35.6%; v2b 52.9% and 35.0%. Tinea caught: 0, 6, 3, 2 of 19." src="docs/readme/charts/v2_shortcut-light.svg" width="100%">
</picture>

Class weights had been balanced over both datasets together while 64% of SCIN photos are eczema, so “looks like a
phone photo” predicted eczema. v2 passed its first rule on accuracy, the rule was extended (before the next run) to
protect tinea and average sensitivity, and both v2 runs were rejected. The SCIN test split stayed unused.

### Step 4 · A medical foundation encoder

Following Google's finding that freezing a strong encoder and retraining only the classifier closes most of the gap,
each photo goes through **MedSigLIP-448** (a medical image encoder released with MedGemma), is reduced to 256 dimensions
with PCA and classified with logistic regression trained on DermNet and SCIN together. Candidates were compared with
five-fold cross-validation over 482 SCIN cases, and Claude Haiku 5.5 was asked the same question directly as a
baseline. (Derm Foundation was dropped before any result existed: its CPU-only export needed about 22 hours.)

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/foundation_cv-dark.svg">
  <img alt="Cross-validation on 482 cases: accuracy v1 37.1%, Claude 60.2%, MedSigLIP 76.1%; average sensitivity 34.5%, 55.0%, 67.0%; per condition MedSigLIP acne 88, eczema 79, psoriasis 70, tinea 65, scabies 2 of 6." src="docs/readme/charts/foundation_cv-light.svg" width="100%">
</picture>

### Step 5 · Add-ons: none earned their place

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/addons-dark.svg">
  <img alt="Change in average sensitivity: A +3.9 (-1.0 to +12.3), B -2.4, C -1.1, D -0.7 (-2.7 to +1.0), E -3.3 (-6.5 to -0.1). None adopted." src="docs/readme/charts/addons-light.svg" width="100%">
</picture>

The intake questions alone reached 35.6% average sensitivity (guessing is 20%), so they carry some signal, but not
once the photo model is this strong. The app keeps them because doctors see the answers in the PDF, and says honestly
that they do not change the result.

### Step 6 · Model v3 and the one-time test

v3 was fitted on all 6,076 development photos. Its image tower was exported to ONNX (1.71 GB) and the classifier to
NumPy arrays (1.2 MB), with three parity checks: preprocessing, ONNX against PyTorch (64 of 64 identical predictions)
and NumPy against scikit-learn (largest logit difference 0.000002). Then the SCIN test split was opened, once.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/final_test-dark.svg">
  <img alt="SCIN test, 121 cases: accuracy v1 45.5%, Claude 55.4%, v3 69.4%; average sensitivity 48.5%, 64.5%, 65.7%; per condition v3 acne 90, eczema 71, psoriasis 54, tinea 63, scabies 50." src="docs/readme/charts/final_test-light.svg" width="100%">
</picture>

<details>
<summary><b>Full table of the one-time test</b></summary>
<br>

| Test set | Model | Accuracy | Avg sensitivity | Macro F1 | Acne | Eczema | Psoriasis | Scabies | Tinea | Rated High (share, right) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| SCIN, 121 cases | v1 | 45.5% | 48.5% | 0.399 | 60.0% | 44.2% | 46.2% | 50.0% | 42.1% | 6.6%, 50.0% |
| SCIN, 121 cases | Claude Haiku 5.5 asked directly | 55.4% | 64.5% | n/a | 90.0% | 57.1% | 38.5% | 100% | 36.8% | n/a |
| SCIN, 121 cases | **v3** | **69.4%** | **65.7%** | **0.602** | 90.0% | 71.4% | 53.8% | 50.0% | 63.2% | **67.8%, 87.8%** |
| DermNet, 972 images (second use, disclosed) | v1 | 65.5% | 66.1% | 0.653 | 76.6% | 70.4% | 57.6% | 63.9% | 62.3% | 32.3%, 89.2% |
| DermNet, 972 images (second use, disclosed) | **v3** | **70.4%** | **72.2%** | **0.712** | 89.8% | 71.0% | 65.9% | 70.8% | 63.2% | 60.0%, 79.9% |

SCIN test cases per condition: acne 10, eczema 77, psoriasis 13, scabies 2, tinea 19. v3 minus v1 (paired bootstrap
95% interval): SCIN accuracy +13.2 to +34.7 points, average sensitivity +4.4 to +30.8; DermNet accuracy +1.5 to +8.1,
average sensitivity +2.5 to +9.7.

</details>

### Step 7 · Confidence that means something

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/bands-dark.svg">
  <img alt="Bands. Model v1 on DermNet: High 32% of images, 89% right; Moderate 36%, 64% right; Inconclusive 31%, 42% right if answered. Model v3 on phone photos: High 68%, 88% right; Low 32%, 31% right." src="docs/readme/charts/bands-light.svg" width="100%">
</picture>

The v3 thresholds were not changed after the test. Instead the middle band was renamed **Low confidence** and
reworded to say Lumis is not sure, which turns confidence into a routing signal: settle it, or see a doctor.

### Step 8 · Fairness across skin types

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/skin_type-dark.svg">
  <img alt="Accuracy by skin type on SCIN test, v1 to v3: types I to II 58.1% to 67.4% (43 cases), III to IV 42.6% to 79.6% (54), V to VI 31.2% to 56.2% (16)." src="docs/readme/charts/skin_type-light.svg" width="100%">
</picture>

The local photo check was deliberately left loose: at a 95% pass target it would have turned away 35.3% of type V to
VI photos, so the skin gate's job went to Claude instead, which rejected none of the 121 real test photos.

<br>

## ✦ Usability study

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/charts/usability-dark.svg">
  <img alt="SUS mean 91.8 (range 87.5 to 97.5) against a benchmark of 68. Tasks: photo A 21 of 21, photo B 21 of 21, explained Low confidence 14 of 21, would see a doctor 20 of 21, found a clinic 21 of 21. USE: usefulness 4.35, ease of use 4.38, ease of learning 4.40, satisfaction 4.40." src="docs/readme/charts/usability-light.svg" width="100%">
</picture>

Twenty-one adults (15 aged 18 to 24, 5 aged 25 to 34, 1 aged 35 to 44; 13 students, 7 members of the public, 1
healthcare worker) used Lumis in person on one iPhone running v1.2 against the live server, each with a fresh test
account deleted afterwards. Nobody photographed their own skin: everyone screened two supplied SCIN sample photos, one
that gives a High result and one that gives a Low result. Seventeen used English, two Malay and two Chinese.
The SUS 95% confidence interval is 90.6 to 93.0.

<br>

## ✦ Built with

| Part | Technology | Why |
|---|---|---|
| Mobile app | Flutter 3 (Dart), Provider, camera, geolocator, flutter_map, pdf, flutter_secure_storage | One codebase for Android and iOS; no clinical logic in the client |
| Backend | Python, FastAPI, SQLAlchemy, Pydantic, Argon2id, JWT | Typed REST API; the model can change without an app release |
| Model v3 | MedSigLIP-448 (embeddings), scikit-learn (PCA + logistic regression) | Medical encoder; a small calibrated classifier that is easy to audit |
| Baseline v1 | TensorFlow / Keras EfficientNet-B0, exported with tf2onnx | Kept as a selectable baseline (a server setting) |
| Serving | ONNX Runtime + NumPy preprocessing | No TensorFlow or PyTorch on the server; preprocessing tested pixel for pixel |
| Explanations | Claude API, Claude Haiku 5.5, structured JSON, thinking off | Fast vision model confined to describing the photo |
| Data | PostgreSQL 16 on Neon (Singapore); SQLite locally | Wakes by itself after idle time |
| Cloud | Cloud Run (8 vCPU, 4 GiB, 0 to 2 instances), Cloud Build, Cloud Storage, Secret Manager | Scales to zero; private photo bucket; secrets never in code |
| Sign-up (v1.2) | Emailed 6-digit code (Gmail SMTP), Cloudflare Turnstile, rate limits | Requested at supervisor review |
| Maps | OpenStreetMap tiles, Nominatim geocoding | Coordinates may be stored under the ODbL |
| Model development | Google Colab (T4 GPU), Google Drive | Notebooks in this repository, in run order |
| iOS build | Codemagic (cloud Mac), Sideloadly | No Mac needed |

<br>

## ✦ Repository

```text
lumis/
├── app/                 Flutter app (Android + iOS): screens, theme, glass buttons, EN / MS / ZH strings
├── backend/
│   ├── app/             FastAPI service: routers, predictor, Claude check, wording, consent, clinics
│   │   └── data/        clinic directory (73 places) and condition texts
│   ├── models/          configs, classifier head, photo-check thresholds (the 1.71 GB encoder is not in git)
│   ├── tests/           pytest suite (227 tests pass in v1.2)
│   ├── scripts/         smoke test, model check, timing
│   └── deploy/          Cloud Run guide and the secret helper
├── ml/                  26 notebooks, numbered in the order they were run
│   └── colab_runs/      the same notebooks as run in Colab, with their text output
├── docs/
│   ├── design/          system design poster, icon, app screenshots
│   ├── report/          CP2 final report and its figures
│   ├── release/         v1.2 release notes
│   └── readme/          the charts and images on this page, and the scripts that make them
└── codemagic.yaml       iOS build
```

<details>
<summary><b>The notebooks, in run order</b></summary>
<br>

| Notebook | What it does |
|---|---|
| `01_data_setup` | Download DermNet into Drive |
| `02_clean_split` | Map classes, remove duplicates, freeze the split |
| `03_train` | Train MobileNetV2, EfficientNet-B0 and ResNet50 |
| `04_calibrate` | Temperature scaling, bands, Monte Carlo dropout check |
| `04b_prior_adjustment` | Prior-adjustment strengths; Malaysian case mix |
| `05_gradcam` | Heatmaps of confident mistakes |
| `06_remove_nonskin` | Find and remove non-skin images (split v2) |
| `07_skin_tone_labels` | Label the test set by skin type; round-2 relabel |
| `07b_scin_tone_check` | Manual labels against SCIN dermatologists |
| `08_final_test` | One-time DermNet test of model v1 |
| `09_export` | ONNX export and preprocessing parity |
| `10_photo_check` | Skin-share and energy thresholds |
| `10a_scin_download` | SCIN cases; model v1 on phone photos |
| `11_scin_split` | Freeze the SCIN case-level split |
| `12` to `14` | Model v2: train, calibrate, test (14 never run, v2 was rejected) |
| `15_claude_check` | Skin gate and full check |
| `16_foundation_models` | MedSigLIP and Claude comparison |
| `17_intake_questions` | Answers-only model |
| `18_addons` | Add-on round |
| `19_final_v3` | Final fit, one-time test, export |
| `20_speed_int8` | 8-bit encoder test (both variants failed their rule) |
| `21_claude_explain_check` | Skin gate and descriptions with the final prompt |
| `22_claude_change_gate` | Healthy-skin gate (not adopted) |
| `23_claude_change_note` | Note for no visible change (not adopted) |

</details>

<details>
<summary><b>API endpoints</b></summary>
<br>

| Method and path | Purpose |
|---|---|
| `POST /auth/register` · `POST /auth/login` | Create an account with consent to the current notice; sign in (token valid 7 days) |
| `POST /auth/verify` · `POST /auth/verify/resend` · `GET /auth/options` | Email code and robot-check settings (v1.2) |
| `GET /me` · `DELETE /me` | Account details; delete the account with all screenings and photos |
| `PATCH /me/consent` · `POST /me/consent/accept` · `GET /consent` | Optional consents; agree to a new notice; the notice in EN, MS or ZH |
| `POST /screenings` | Photo and optional answers in; condition, band and explanation out |
| `GET /screenings` · `GET /screenings/{id}` · `GET /screenings/{id}/image` | History and one screening; the photo if the user kept it |
| `DELETE /screenings/{id}` | Delete a screening and its photo |
| `GET /clinics` · `POST /clinics/nearby` | Directory A to Z, or nearest first from a location sent in the body |
| `GET /conditions` · `GET /model` · `GET /health` | Condition texts, model version and test results, health check |

A user can never see another user's screening: such a request returns not found. Answers come in the language the
app asks for.

</details>

<br>

## ✦ Run it yourself

**Backend** (Python 3.10+):

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload      # then open http://127.0.0.1:8000/docs
python -m pytest -q                # the test suite
```

The 1.71 GB encoder `lumis_medsiglip_v3.onnx` is too big for git; see [`backend/models/README.md`](backend/models/README.md).
The server checks the file's SHA-256 against its config at startup, so a model can never run with another model's
calibration. Cloud deployment is step by step in [`backend/deploy/README.md`](backend/deploy/README.md).

**App** (Flutter 3):

```bash
cd app
flutter pub get
flutter run                                              # uses the live server
flutter run --dart-define=API_URL=http://10.0.2.2:8000   # or a local backend from the Android emulator
flutter test
```

iPhone builds run on Codemagic and are installed with Sideloadly; details in [`app/README.md`](app/README.md).

<br>

## ✦ Privacy and safety

- **Consent first.** A versioned consent notice (EN, MS, ZH) under Malaysia's PDPA. When its wording changes, the
  server refuses screenings until the person agrees again; a test fails if the text changes without a new version.
- **Your photo.** Sent over HTTPS to the server in Singapore and to Anthropic's Claude API in the United States (the
  notice says so). It is kept only if you turn on “Keep my photos”, in a private bucket.
- **Your location** is used only to sort clinics, travels in the request body rather than the address, and is never
  stored, logged or echoed. A test checks this.
- **Delete anything.** One screening, or the whole account with every screening and photo.
- **Secrets** live in Secret Manager, never in code or in this repository. Passwords are Argon2id hashes; email codes
  are stored only as keyed hashes.
- **Wording.** All result text lives in one server module, is tested for diagnostic words, and is written at a
  reading grade of 8 or below.

## ✦ Limitations

- Trained and tested on DermNet and on phone photos from adults in the United States. **Performance on Malaysian
  users' photos is unmeasured.**
- Small groups: scabies has 8 SCIN cases in total and skin types V to VI have 16 test cases, so those results are
  observations, not measurements.
- No “normal skin” class. Two Claude-based ways to catch healthy skin failed their pre-declared rules, so the app asks
  what you are checking first and says on every result that it always picks one of five.
- The clinic directory covers the Klang Valley only, distances are straight-line, and listing reflects PDM
  membership, not a quality rating. General practitioners are not listed, but every result's advice to see a doctor
  includes them.
- The first request after about 15 idle minutes can take up to a minute while the server loads the model.
- Tested on a low-spec Android phone and a current iPhone, two of the four planned device classes.

## ✦ Credits

- **DermNet** images, used for training and evaluation only and never redistributed.
- **SCIN**, Ward et al. (2024), used under the SCIN Data Use License, with no attempt to identify contributors.
- **MedSigLIP**, Sellergren et al. (2025), Google Health AI Developer Foundations.
- **Malaysian case mix**, Heah et al. (2017), Hospital Kuala Lumpur.
- **Clinic directory** built from the Persatuan Dermatologi Malaysia Directory of Dermatologists; map data
  © OpenStreetMap contributors.
- **Claude Haiku 5.5** by Anthropic, for the skin gate and photo descriptions.
- Fonts: **Jost** and **Inter** (SIL Open Font License).

The full method, every result and its discussion are in the
[Capstone 2 final report](docs/report/Lumis_CP2_Final_Report.docx).

<br>

<p align="center">
  <img src="docs/design/icon/icon_full.png" width="56" alt="Lumis icon"><br>
  <sub><b>Lumis</b> · Capstone project, Sunway University, 2026<br>
  Questions about the project: <a href="mailto:lumisapp@proton.me">lumisapp@proton.me</a></sub>
</p>
