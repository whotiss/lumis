"""What users agree to before using Lumis, in English, Malay and Simplified Chinese. The app shows this text; it
holds no copy.

Why it is written this way (Malaysia's Personal Data Protection Act 2010, as amended in 2024):
  - Health information is "sensitive personal data", which needs the person's EXPLICIT consent: a required
    tick box, never a pre-ticked one or "by using this app you agree".
  - The notice must be given in Bahasa Malaysia and English.
  - Photos leave Malaysia (server in Singapore; Anthropic in the United States for the skin check). Explicit
    consent after a written notice of who receives them and why is one of the lawful bases for that transfer.
  - People must be told how to access and correct their data and how to withdraw consent.
Anthropic facts checked on 2026-11-17: API inputs are not used for training (Commercial Terms, section B) and are
deleted within 30 days, or kept up to 2 years if flagged by its safety systems (Anthropic privacy center).
v1.2: the robot check is Cloudflare Turnstile (United States). Sign-up codes were first emailed by Brevo (France,
version 2026-12-19); from 2026-12-20 they are sent through Gmail (Google, United States), because email sent by
Brevo from a proton.me address failed proton.me's DMARC policy and did not arrive. If the email service changes,
change its name and country here in all three languages and give the text a new version.

CHANGING THE TEXT: any change to what a person agrees to needs a new CONSENT_VERSION. Every user is then asked
to agree again before their next screening. tests/test_consent.py fails if the text changes without a new version.
"""
from __future__ import annotations

CONSENT_VERSION = "2026-12-20"       # v1.2: code emails sent through Gmail (was Brevo in 2026-12-19)
LANGUAGES = ("en", "ms", "zh")

_TEXT = {
    "en": {
        "title": "Before you use Lumis",
        "sections": [
            {"heading": "What Lumis is",
             "body": "Lumis is a screening aid built as a final-year student project at Sunway University. It uses "
                     "AI to suggest which of five skin conditions (acne, eczema, psoriasis, scabies and fungal "
                     "infection) a photo looks most like. It is not a medical diagnosis and does not replace a "
                     "doctor. It can be wrong, especially with photos unlike the ones it learned from. Lumis is for "
                     "people aged 18 and over."},
            {"heading": "What happens to your photo",
             "body": "When you do a screening, your photo is sent over an encrypted connection to Lumis's server in "
                     "Singapore (Google Cloud), where the Lumis model analyzes it. The photo is also sent to "
                     "Anthropic, an AI company in the United States, whose Claude model checks that the photo shows "
                     "skin and describes what it can see, to help explain your result. Anthropic does not use it "
                     "to train its models and deletes it within 30 days, unless its "
                     "safety systems flag it, in which case it may be kept for up to 2 years. Lumis keeps your "
                     "photo only if you turn on \"Keep my photos\" below."},
            {"heading": "What Lumis keeps",
             "body": "Your email address, and your password in a securely scrambled form (a hash). For each "
                     "screening: the result (the condition, the confidence and the advice), your answers about "
                     "your symptoms, the date and the model version. This is health information. It is kept in a "
                     "database in Singapore (Neon) until you delete it. If you turn on \"Keep my photos\", your "
                     "photos are kept in private storage in Singapore (Google Cloud) until you delete them. If you "
                     "turn on location, it is used only to sort clinics by distance, and it is not stored."},
            {"heading": "Your email address and the robot check",
             "body": "When you create an account, Lumis emails you a code to confirm your address. The email is "
                     "sent through Gmail, the email service of Google, a company in the United States, which receives "
                     "only your email address and the code. The sign-up screen also asks Cloudflare, a company in the United States, to "
                     "check that you are not a robot; Cloudflare receives your phone's internet address and basic "
                     "device information for this check. Neither of these two services receives your photos or results."},
            {"heading": "What Lumis does not do",
             "body": "No ads. Your data is not sold or shared with anyone other than the services named above. "
                     "Your photos and results are not used to train the Lumis model. Results may be counted in "
                     "anonymous totals for the project report (for example, how many screenings were "
                     "inconclusive)."},
            {"heading": "Your choices and rights",
             "body": "You can see and delete any screening in History. You can delete your account and everything "
                     "with it in Settings, which also withdraws your consent. You can turn photo storage and "
                     "location on or off at any time. Under Malaysia's Personal Data Protection Act 2010 you have "
                     "the right to access and correct your personal data. To ask for a copy of your data or ask a "
                     "question, contact {contact}."},
        ],
        "items": {
            "processing": "I agree that Lumis may process my photos and health information as described above, "
                          "including sending my photos to Lumis's server in Singapore and to Anthropic in the "
                          "United States.",
            "adult": "I am 18 or older.",
            "storage": "Keep my photos so I can see them in my history.",
            "location": "Use my location to find nearby clinics.",
        },
    },
    # Drafted by Claude for the project; to be checked by a fluent Malay speaker before real users see it.
    "ms": {
        "title": "Sebelum anda menggunakan Lumis",
        "sections": [
            {"heading": "Apakah Lumis",
             "body": "Lumis ialah alat saringan yang dibina sebagai projek tahun akhir pelajar di Sunway University. "
                     "Ia menggunakan AI untuk mencadangkan keadaan kulit yang paling hampir dengan foto anda, "
                     "daripada lima keadaan (jerawat, ekzema, psoriasis, kudis buta dan jangkitan kulat). Ia bukan "
                     "diagnosis perubatan dan tidak menggantikan doktor. Ia boleh tersilap, terutamanya dengan foto "
                     "yang berbeza daripada foto yang digunakan untuk melatihnya. Lumis adalah untuk mereka yang "
                     "berumur 18 tahun ke atas."},
            {"heading": "Apa yang berlaku kepada foto anda",
             "body": "Apabila anda membuat saringan, foto anda dihantar melalui sambungan yang disulitkan ke pelayan "
                     "Lumis di Singapura (Google Cloud), di mana model Lumis menganalisisnya. Foto itu juga "
                     "dihantar kepada Anthropic, sebuah syarikat AI di Amerika Syarikat, yang model Claudenya "
                     "memeriksa bahawa foto itu menunjukkan kulit dan menerangkan apa yang dapat dilihat, untuk "
                     "membantu menjelaskan keputusan anda. Anthropic tidak menggunakannya untuk melatih "
                     "modelnya dan memadamkannya dalam tempoh 30 hari, kecuali jika sistem keselamatannya "
                     "menandakannya, dan dalam keadaan itu ia boleh disimpan sehingga 2 tahun. Lumis menyimpan "
                     "foto anda hanya jika anda menghidupkan \"Simpan foto saya\" di bawah."},
            {"heading": "Apa yang disimpan oleh Lumis",
             "body": "Alamat e-mel anda, dan kata laluan anda dalam bentuk yang dikodkan secara selamat (hash). Bagi "
                     "setiap saringan: keputusannya (keadaan, tahap keyakinan dan nasihat), jawapan anda tentang "
                     "simptom, tarikh dan versi model. Ini ialah maklumat kesihatan. Ia disimpan dalam pangkalan "
                     "data di Singapura (Neon) sehingga anda memadamkannya. Jika anda menghidupkan \"Simpan foto "
                     "saya\", foto anda disimpan dalam storan peribadi di Singapura (Google Cloud) sehingga anda "
                     "memadamkannya. Jika anda menghidupkan lokasi, lokasi anda digunakan hanya untuk menyusun "
                     "klinik mengikut jarak, dan ia tidak disimpan."},
            {"heading": "Alamat e-mel anda dan semakan robot",
             "body": "Apabila anda mencipta akaun, Lumis menghantar kod melalui e-mel untuk mengesahkan alamat anda. "
                     "E-mel itu dihantar melalui Gmail, perkhidmatan e-mel Google, sebuah syarikat di Amerika "
                     "Syarikat, yang hanya menerima alamat e-mel anda dan kod tersebut. Skrin pendaftaran juga meminta Cloudflare, sebuah "
                     "syarikat di Amerika Syarikat, memeriksa bahawa anda bukan robot; Cloudflare menerima alamat "
                     "internet telefon anda dan maklumat asas peranti untuk semakan ini. Kedua-dua perkhidmatan ini tidak "
                     "menerima foto atau keputusan anda."},
            {"heading": "Apa yang tidak dilakukan oleh Lumis",
             "body": "Tiada iklan. Data anda tidak dijual atau dikongsi dengan sesiapa selain perkhidmatan yang "
                     "dinamakan di atas. Foto dan keputusan anda tidak digunakan untuk melatih model Lumis. "
                     "Keputusan boleh dikira dalam jumlah tanpa nama untuk laporan projek (contohnya, berapa banyak "
                     "saringan yang tidak muktamad)."},
            {"heading": "Pilihan dan hak anda",
             "body": "Anda boleh melihat dan memadamkan mana-mana saringan dalam Sejarah. Anda boleh memadamkan "
                     "akaun anda dan semua data bersamanya dalam Tetapan; ini juga menarik balik persetujuan anda. "
                     "Anda boleh menghidupkan atau mematikan penyimpanan foto dan lokasi pada bila-bila masa. Di "
                     "bawah Akta Perlindungan Data Peribadi 2010, anda berhak untuk mengakses dan membetulkan data "
                     "peribadi anda. Untuk meminta salinan data anda atau bertanya soalan, hubungi {contact}."},
        ],
        "items": {
            "processing": "Saya bersetuju bahawa Lumis boleh memproses foto dan maklumat kesihatan saya seperti yang "
                          "diterangkan di atas, termasuk menghantar foto saya ke pelayan Lumis di Singapura dan "
                          "kepada Anthropic di Amerika Syarikat.",
            "adult": "Saya berumur 18 tahun atau lebih.",
            "storage": "Simpan foto saya supaya saya boleh melihatnya dalam sejarah saya.",
            "location": "Gunakan lokasi saya untuk mencari klinik berdekatan.",
        },
    },
    # Drafted by Claude for the project (2026-11-30); to be checked by a fluent Chinese speaker before real users see it.
    "zh": {
        "title": "使用 Lumis 之前",
        "sections": [
            {"heading": "Lumis 是什么",
             "body": "Lumis 是一个筛查辅助工具，是双威大学（Sunway University）的毕业班学生项目。它使用人工智能，建议一张"
                     "照片最像五种皮肤病中的哪一种（痤疮、湿疹、银屑病、疥疮和真菌感染）。它不是医学诊断，也不能代替医生。"
                     "它可能会出错，尤其是当照片和它学习过的照片不同时。Lumis 仅供 18 岁及以上人士使用。"},
            {"heading": "你的照片会怎样处理",
             "body": "当你进行筛查时，你的照片会通过加密连接发送到 Lumis 在新加坡的服务器（Google Cloud），由 Lumis "
                     "模型进行分析。照片也会发送给美国的人工智能公司 Anthropic，由它的 Claude 模型检查照片是否显示皮肤，"
                     "并描述它看到的内容，以帮助解释你的结果。Anthropic 不会用它来训练模型，并会在 30 天内删除，除非它的"
                     "安全系统标记了这张照片，在这种情况下可能会保留最多 2 年。只有当你在下面开启“保存我的照片”时，Lumis "
                     "才会保存你的照片。"},
            {"heading": "Lumis 会保存什么",
             "body": "你的电子邮件地址，以及经过安全加密处理的密码（哈希值）。每次筛查的结果（皮肤病、可信度和建议）、你对"
                     "症状的回答、日期和模型版本。这些属于健康信息，保存在新加坡的数据库（Neon）中，直到你删除为止。如果你"
                     "开启“保存我的照片”，你的照片会保存在新加坡的私人存储空间（Google Cloud）中，直到你删除为止。如果你"
                     "开启位置，它只用于按距离排列诊所，不会被保存。"},
            {"heading": "你的电子邮件地址和人机验证",
             "body": "当你创建账户时，Lumis 会通过电子邮件发送验证码，以确认你的地址。邮件通过美国公司 Google 的电子邮件服务 Gmail "
                     "发送，它只会收到你的电子邮件地址和验证码。注册页面也会请美国公司 Cloudflare 检查你不是机器人；为此，"
                     "Cloudflare 会收到你手机的网络地址和基本设备信息。这两项服务都不会收到你的照片或结果。"},
            {"heading": "Lumis 不会做什么",
             "body": "没有广告。你的数据不会出售，也不会分享给上面提到的服务以外的任何人。你的照片和结果不会用于训练 Lumis "
                     "模型。结果可能会以匿名统计的形式用于项目报告（例如，有多少次筛查无法判断）。"},
            {"heading": "你的选择和权利",
             "body": "你可以在“历史记录”中查看和删除任何一次筛查。你可以在“设置”中删除你的账户及所有相关数据，这也会撤回"
                     "你的同意。你可以随时开启或关闭照片保存和位置。根据马来西亚《2010年个人资料保护法令》，你有权查阅和"
                     "更正你的个人资料。如需索取你的资料副本或提出问题，请联系 {contact}。"},
        ],
        "items": {
            "processing": "我同意 Lumis 按照上述说明处理我的照片和健康信息，包括把我的照片发送到 Lumis 在新加坡的服务器和"
                          "美国的 Anthropic。",
            "adult": "我已年满 18 岁。",
            "storage": "保存我的照片，以便我在历史记录中查看。",
            "location": "使用我的位置来查找附近的诊所。",
        },
    },
}

# Which boxes must be ticked to use Lumis. The optional ones start unticked.
ITEMS = [("processing", True), ("adult", True), ("storage", False), ("location", False)]


def consent_document(lang: str, contact: str) -> dict:
    """The full consent screen for one language, with the contact filled in."""
    t = _TEXT[lang if lang in _TEXT else "en"]
    return {
        "version": CONSENT_VERSION,
        "language": lang if lang in _TEXT else "en",
        "title": t["title"],
        "sections": [{"heading": s["heading"], "body": s["body"].format(contact=contact)} for s in t["sections"]],
        "items": [{"id": i, "required": req, "label": t["items"][i]} for i, req in ITEMS],
    }


def text_fingerprint() -> str:
    """Changes whenever any consent wording changes (used by the test that enforces version bumps)."""
    import hashlib
    import json
    return hashlib.sha256(json.dumps(_TEXT, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
