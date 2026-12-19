"""Languages (2026-11-30): English, Bahasa Malaysia and Simplified Chinese.

The app sends its language in the Accept-Language header (or ?lang=), and every sentence the server writes for
a person comes back in that language: result wording, condition information, photo-check messages, the change
note, error messages and the clinic access notes. English stays the reference text: readability is measured on
it (Flesch-Kincaid applies to English only), and the other two follow it sentence by sentence.

Not translated, on purpose:
  - Claude's description of the photo ("In your photo"). It is checked in English only (blocked words, length,
    reading grade; notebooks 21 and 22), so it is shown in English and the app labels it as English.
  - Clinic names, addresses and notes, which are proper names or come from the directory as written.

The Malay and Chinese text was drafted by Claude for the project and must be checked by fluent speakers before
real users see it (CP2 report: limitation until checked)."""
from __future__ import annotations

import json
from pathlib import Path

LANGS = ("en", "ms", "zh")
DEFAULT = "en"


def lang_from(override: str | None, accept_language: str | None) -> str:
    """"ms", "zh" or "en". An explicit ?lang= wins; otherwise the first supported language in Accept-Language
    (zh-CN, zh-Hans, zh-SG and zh-MY all count as Simplified Chinese)."""
    if override and override.lower() in LANGS:
        return override.lower()
    for part in (accept_language or "").split(","):
        tag = part.split(";")[0].strip().lower()
        for lang in LANGS:
            if tag == lang or tag.startswith(lang + "-"):
                return lang
    return DEFAULT


# ---------------------------------------------------------------- result wording (English is in wording.py)

WORDING = {
    "ms": {
        "band_high": "Keyakinan tinggi",
        "band_moderate": "Keyakinan rendah",
        "band_refer": "Tidak muktamad",
        "refer_headline": "Lumis tidak dapat mengenal pasti keadaan ini daripada foto ini.",
        "refer_advice": "Sila dapatkan pemeriksaan doktor. Anda juga boleh cuba foto lain: dari dekat, jelas dan "
                        "dalam cahaya yang baik.",
        "see_doctor_advice": "{name} perlu disahkan dan dirawat oleh doktor, dan ia boleh berjangkit kepada orang "
                             "lain, jadi sila berjumpa doktor segera.",
        "moderate_advice": "Lumis tidak pasti tentang keputusan ini, jadi jangan bergantung padanya. Dapatkan "
                           "pemeriksaan doktor, sebaik-baiknya pakar dermatologi.",
        "high_advice": "Jika ia tidak bertambah baik, merebak atau membimbangkan anda, sila berjumpa doktor.",
        "moderate_headline": "Mungkin {name}, tetapi Lumis tidak pasti.",
        "high_headline": "Ini paling menyerupai {name}.",
        "not_typical_advice": "Foto ini tidak kelihatan tipikal bagi keadaan ini. Sila dapatkan pemeriksaan doktor, "
                              "sebaik-baiknya pakar dermatologi.",
        "disclaimer": "Lumis ialah alat saringan, bukan diagnosis perubatan. Hanya doktor boleh mendiagnosis keadaan "
                      "kulit.",
        "result_disclaimer": "Lumis ialah alat saringan, bukan diagnosis perubatan. Ia sentiasa memilih yang paling "
                             "hampir daripada lima keadaan, walaupun untuk kulit normal. Hanya doktor boleh "
                             "mendiagnosis keadaan kulit.",
        "change_note_headline": "Tiada perubahan kulit yang jelas dikesan.",
        "change_note_text": "Jika kulit anda kelihatan normal kepada anda, keputusan ini mungkin tidak berkaitan. "
                            "Jika anda risau, berjumpa doktor.",
        "no_skin_headline": "Tiada kulit dikesan.",
        "no_skin_advice": "Lumis tidak menemui kulit dalam foto ini. Ambil foto dekat kulit yang anda risaukan, "
                          "dalam cahaya yang baik, memenuhi sebahagian besar bingkai.",
        "poor_photo_headline": "Foto kurang jelas.",
        "poor_photo_advice": "Lumis tidak dapat melihat kulit dengan cukup jelas untuk memeriksanya. Ambil semula "
                             "foto dari dekat, jelas dan dalam cahaya yang baik, dengan kawasan itu memenuhi "
                             "sebahagian besar bingkai.",
        "no_visible_change_headline": "Lumis tidak nampak masalah kulit dalam foto ini.",
        "no_visible_change_advice": "Lumis tidak menemui ruam, bintik atau tompok di sini. Ini tidak bermakna kulit "
                                    "anda sihat. Jika ada sesuatu yang mengganggu anda, seperti gatal, sakit atau "
                                    "perubahan, ambil foto dekat tempat itu dalam cahaya yang baik, atau berjumpa "
                                    "doktor.",
        "nothing_detected_headline": "Tiada apa-apa dikesan.",
        "nothing_detected_advice": "Lumis tidak menemui mana-mana keadaan kulit yang disaringnya dalam foto ini. Ini "
                                   "tidak bermakna kulit anda sihat: Lumis hanya memeriksa lima keadaan. Jika anda "
                                   "risau, ambil semula foto dari dekat dalam cahaya yang baik, atau berjumpa doktor.",
    },
    "zh": {
        "band_high": "可信度高",
        "band_moderate": "可信度低",
        "band_refer": "无法判断",
        "refer_headline": "Lumis 无法从这张照片判断是什么情况。",
        "refer_advice": "请让医生检查。你也可以再拍一张照片：近距离、对焦清楚、光线充足。",
        "see_doctor_advice": "{name}需要由医生确认和治疗，而且可能传染给他人，请尽快看医生。",
        "moderate_advice": "Lumis 对这个结果不确定，请不要依赖它。请让医生检查，最好是皮肤科医生。",
        "high_advice": "如果情况没有好转、范围扩大或让你担心，请去看医生。",
        "moderate_headline": "可能是{name}，但 Lumis 不确定。",
        "high_headline": "这看起来最像{name}。",
        "not_typical_advice": "这张照片看起来不太典型。请让医生检查，最好是皮肤科医生。",
        "disclaimer": "Lumis 是筛查辅助工具，不是医学诊断。只有医生才能诊断皮肤病。",
        "result_disclaimer": "Lumis 是筛查辅助工具，不是医学诊断。即使是正常皮肤，它也总会从五种皮肤病中选出最接近的"
                             "一种。只有医生才能诊断皮肤病。",
        "change_note_headline": "未检测到明显的皮肤变化。",
        "change_note_text": "如果你觉得自己的皮肤看起来正常，这个结果可能不适用。如果你担心，请去看医生。",
        "no_skin_headline": "未检测到皮肤。",
        "no_skin_advice": "Lumis 在这张照片中找不到皮肤。请在光线充足的地方，近距离拍摄你担心的皮肤部位，让它占满大部分"
                          "画面。",
        "poor_photo_headline": "照片不够清楚。",
        "poor_photo_advice": "Lumis 看不清皮肤，无法检查。请重新拍摄：近距离、对焦清楚、光线充足，并让该部位占满大部分"
                             "画面。",
        "no_visible_change_headline": "Lumis 在这张照片中没有看到皮肤问题。",
        "no_visible_change_advice": "Lumis 在这里没有发现皮疹、斑点或斑块。这并不代表你的皮肤是健康的。如果有让你不舒服的"
                                    "地方，例如瘙痒、疼痛或变化，请在光线充足的地方近距离拍摄那个部位，或去看医生。",
        "nothing_detected_headline": "未检测到任何情况。",
        "nothing_detected_advice": "Lumis 在这张照片中没有发现它筛查的任何皮肤病。这并不代表你的皮肤是健康的：Lumis 只检查"
                                   "五种皮肤病。如果你担心，请在光线充足的地方近距离重新拍摄，或去看医生。",
    },
}


# ---------------------------------------------------------------- server messages (errors the app may show)

MESSAGES = {
    "An account with this email already exists.": {
        "ms": "Akaun dengan e-mel ini sudah wujud.", "zh": "这个电子邮件已经注册了账户。"},
    "Wrong email or password.": {
        "ms": "E-mel atau kata laluan salah.", "zh": "电子邮件或密码错误。"},
    "Please log in again.": {
        "ms": "Sila log masuk semula.", "zh": "请重新登录。"},
    "Screening not found.": {
        "ms": "Saringan tidak dijumpai.", "zh": "找不到这次筛查。"},
    "The photo is empty.": {
        "ms": "Foto itu kosong.", "zh": "照片是空的。"},
    "No photo was stored for this screening.": {
        "ms": "Tiada foto disimpan untuk saringan ini.", "zh": "这次筛查没有保存照片。"},
    "The stored photo could not be found.": {
        "ms": "Foto yang disimpan tidak dapat dijumpai.", "zh": "找不到保存的照片。"},
    "The consent text has changed. Please read it again.": {
        "ms": "Teks persetujuan telah berubah. Sila bacanya semula.", "zh": "同意书内容已更新，请重新阅读。"},
    "Please read and agree to the consent text first.": {
        "ms": "Sila baca dan setuju dengan teks persetujuan dahulu.", "zh": "请先阅读并同意同意书。"},
    "Lumis is for people aged 18 and over.": {
        "ms": "Lumis adalah untuk mereka yang berumur 18 tahun ke atas.", "zh": "Lumis 仅供 18 岁及以上人士使用。"},
    # v1.2: email verification, CAPTCHA and rate limits (app/verification.py)
    "Please confirm your email address first. Enter the code we sent you.": {
        "ms": "Sila sahkan alamat e-mel anda dahulu. Masukkan kod yang kami hantar kepada anda.",
        "zh": "请先确认你的电子邮件地址。输入我们发给你的验证码。"},
    "That code is not right. Check the email and try again.": {
        "ms": "Kod itu tidak betul. Semak e-mel dan cuba lagi.", "zh": "验证码不正确。请检查邮件后重试。"},
    "That code has expired. Ask for a new one.": {
        "ms": "Kod itu telah tamat tempoh. Minta kod baharu.", "zh": "验证码已过期，请重新获取。"},
    "Too many wrong codes. Ask for a new one.": {
        "ms": "Terlalu banyak kod yang salah. Minta kod baharu.", "zh": "错误次数太多，请重新获取验证码。"},
    "Please wait a moment before asking for another code.": {
        "ms": "Sila tunggu sebentar sebelum meminta kod lain.", "zh": "请稍等片刻再重新获取验证码。"},
    "Too many attempts. Please wait a few minutes and try again.": {
        "ms": "Terlalu banyak percubaan. Sila tunggu beberapa minit dan cuba lagi.", "zh": "尝试次数太多，请等几分钟再试。"},
    "Please complete the check that you are not a robot.": {
        "ms": "Sila lengkapkan semakan bahawa anda bukan robot.", "zh": "请完成人机验证。"},
    "The robot check could not be reached. Please try again in a moment.": {
        "ms": "Semakan robot tidak dapat dihubungi. Sila cuba lagi sebentar lagi.", "zh": "无法连接人机验证，请稍后再试。"},
    "The verification email could not be sent. Please try again in a moment.": {
        "ms": "E-mel pengesahan tidak dapat dihantar. Sila cuba lagi sebentar lagi.", "zh": "验证邮件无法发送，请稍后再试。"},
}


def message(text: str, lang: str) -> str:
    """A server message in the person's language; unknown messages stay in English."""
    return MESSAGES.get(text, {}).get(lang, text)


# ---------------------------------------------------------------- clinic directory

# The directory uses four access notes; each is translated whole.
CLINIC_ACCESS = {
    "Call to book an appointment with a dermatologist.": {
        "ms": "Hubungi untuk membuat temu janji dengan pakar dermatologi.",
        "zh": "请致电预约皮肤科医生。"},
    "A dermatologist's own clinic: call to book an appointment.": {
        "ms": "Klinik milik pakar dermatologi: hubungi untuk membuat temu janji.",
        "zh": "皮肤科医生的私人诊所：请致电预约。"},
    "Specialist clinics at government hospitals usually see patients referred by a doctor: ask a klinik kesihatan "
    "or a GP for a referral letter.": {
        "ms": "Klinik pakar di hospital kerajaan biasanya menerima pesakit yang dirujuk oleh doktor: minta surat "
              "rujukan daripada klinik kesihatan atau doktor am.",
        "zh": "政府医院的专科门诊通常只接收医生转介的病人：请向 klinik kesihatan（政府诊所）或家庭医生索取转介信。"},
    "Usually needs a referral letter from a doctor; the hospital's private specialist centre may take appointments "
    "directly.": {
        "ms": "Biasanya memerlukan surat rujukan daripada doktor; pusat pakar swasta hospital itu mungkin menerima "
              "temu janji secara terus.",
        "zh": "通常需要医生的转介信；该医院的私人专科中心可能可以直接预约。"},
}


def clinic_access(text: str, lang: str) -> str:
    return CLINIC_ACCESS.get(text, {}).get(lang, text)


# ---------------------------------------------------------------- condition information

CONDITIONS_I18N_FILE = Path(__file__).parent / "data" / "conditions_i18n.json"
CONDITION_FIELDS = ("name", "category", "about", "typical_presentation", "general_guidance")
_conditions = json.loads(CONDITIONS_I18N_FILE.read_text(encoding="utf-8"))


def condition_text(condition, lang: str) -> dict:
    """The person-facing fields of a condition (a Condition row) in the person's language, English as fallback."""
    english = {f: getattr(condition, f) for f in CONDITION_FIELDS}
    if lang == "en":
        return english
    tr = _conditions.get(condition.id, {}).get(lang, {})
    return {f: tr.get(f) or english[f] for f in CONDITION_FIELDS}
