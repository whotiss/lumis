import 'package:flutter/widgets.dart';
import 'package:intl/intl.dart';

/// The app's own text in English, Bahasa Melayu and Simplified Chinese (2026-11-30).
///
/// Each line holds the three versions side by side, so a reviewer can check them together. Text about a result
/// (wording, condition information, photo-check messages, consent) comes from the server in the same language
/// (backend app/i18n.py). Claude's "In your photo" description is checked in English only, so it stays English.
/// The Malay and Chinese were drafted by Claude for the project and must be checked by fluent speakers before real
/// users see them. The doctor's PDF stays in English on purpose: it is written for a clinician.
class S {
  const S(this.lang);
  final String lang; // en | ms | zh

  static const languages = ['en', 'ms', 'zh'];
  static const names = {'en': 'English', 'ms': 'Bahasa Melayu', 'zh': '中文（简体）'};

  static S of(BuildContext context) {
    final code = Localizations.maybeLocaleOf(context)?.languageCode;
    return S(languages.contains(code) ? code! : 'en');
  }

  String _t(String en, String ms, String zh) => switch (lang) { 'ms' => ms, 'zh' => zh, _ => en };

  bool get isEnglish => lang == 'en';

  // Dates: English keeps the app's "30 Nov 2026" style; Malay and Chinese use their own order ("2026年11月30日").
  // The date data is loaded by flutter_localizations; without it (some tests) English is used.
  String _date(DateTime d, String english, DateFormat Function(String) local) {
    if (isEnglish) return DateFormat(english).format(d);
    try {
      return local(lang).format(d);
    } catch (_) {
      return DateFormat(english).format(d);
    }
  }

  String shortDate(DateTime d) => _date(d, 'd MMM', DateFormat.MMMd);
  String date(DateTime d) => _date(d, 'd MMM yyyy', DateFormat.yMMMd);
  String dateTime(DateTime d) => _date(d, 'd MMM yyyy, h:mm a', (l) => DateFormat.yMMMd(l).add_jm());

  // ---------------------------------------------------------------- general
  String get back => _t('Back', 'Kembali', '返回');
  String get close => _t('Close', 'Tutup', '关闭');
  String get cancel => _t('Cancel', 'Batal', '取消');
  String get delete => _t('Delete', 'Padam', '删除');
  String get tryAgain => _t('Try again', 'Cuba lagi', '重试');
  String get done => _t('Done', 'Selesai', '完成');
  String get settings => _t('Settings', 'Tetapan', '设置');
  String get somethingWrong => _t('Something went wrong.', 'Sesuatu tidak kena.', '出了点问题。');
  String get language => _t('Language', 'Bahasa', '语言');
  String get matchPhone => _t('Match phone', 'Ikut telefon', '跟随手机');
  String get offline => _t("Lumis can't reach its server. Check your internet connection and try again.",
      'Lumis tidak dapat menghubungi pelayannya. Semak sambungan internet anda dan cuba lagi.',
      'Lumis 无法连接服务器。请检查网络连接后重试。');
  String get checkDetails =>
      _t('Please check the details you entered.', 'Sila semak butiran yang anda masukkan.', '请检查你输入的资料。');
  String get serverProblem => _t('The Lumis server had a problem. Please try again in a moment.',
      'Pelayan Lumis menghadapi masalah. Sila cuba lagi sebentar lagi.', 'Lumis 服务器出了问题，请稍后再试。');
  String errorCode(int code) => _t('Something went wrong ($code).', 'Sesuatu tidak kena ($code).', '出了点问题（$code）。');

  // ---------------------------------------------------------------- welcome
  String get welcomeIntro => _t(
      'A skin screening aid for Malaysia. Take a photo, see which of five common conditions it looks most like, '
          'and find a dermatologist near you.',
      'Alat saringan kulit untuk Malaysia. Ambil foto, lihat yang mana satu daripada lima keadaan biasa yang '
          'paling menyerupainya, dan cari pakar dermatologi berdekatan.',
      '为马来西亚而设的皮肤筛查辅助工具。拍一张照片，看看它最像五种常见皮肤病中的哪一种，并找到附近的皮肤科医生。');
  String get welcomeDisclaimer => _t(
      'Lumis is a screening aid, not a diagnosis. It can be wrong. Only a doctor can diagnose a skin condition.',
      'Lumis ialah alat saringan, bukan diagnosis. Ia boleh tersilap. Hanya doktor boleh mendiagnosis keadaan kulit.',
      'Lumis 是筛查辅助工具，不是诊断。它可能会出错。只有医生才能诊断皮肤病。');
  String get getStarted => _t('Get started', 'Mula', '开始使用');
  String get haveAccount => _t('I already have an account', 'Saya sudah ada akaun', '我已有账户');
  String languageButton(String name) => _t('Language: $name. Change language', 'Bahasa: $name. Tukar bahasa',
      '语言：$name。更改语言');

  // ---------------------------------------------------------------- consent, register, log in
  String get yourConsent => _t('Your consent', 'Persetujuan anda', '你的同意');
  String get updatedTerms => _t('Updated terms', 'Terma dikemas kini', '条款已更新');
  String get logOut => _t('Log out', 'Log keluar', '退出登录');
  String get consentChanged => _t(
      'The consent text has changed since you last agreed. Please read it and agree again before your next '
          'screening. Your history stays available either way.',
      'Teks persetujuan telah berubah sejak kali terakhir anda bersetuju. Sila bacanya dan bersetuju semula '
          'sebelum saringan seterusnya. Sejarah anda tetap tersedia.',
      '自你上次同意后，同意书内容已更新。请在下次筛查前重新阅读并同意。你的历史记录仍然可以查看。');
  String version(String v) => _t('Version $v', 'Versi $v', '版本 $v');
  String get requiredLabel => _t('Required', 'Wajib', '必选');
  String get optional => _t('Optional, you can change this later', 'Pilihan, anda boleh mengubahnya kemudian',
      '可选，之后可以更改');
  String get continueLabel => _t('Continue', 'Teruskan', '继续');
  String get iAgree => _t('I agree', 'Saya bersetuju', '我同意');
  String get logIn => _t('Log in', 'Log masuk', '登录');
  String get createYourAccount => _t('Create your account', 'Cipta akaun anda', '创建你的账户');
  String get createAccount => _t('Create account', 'Cipta akaun', '创建账户');
  String get email => _t('Email', 'E-mel', '电子邮件');
  String get password => _t('Password', 'Kata laluan', '密码');
  String get passwordHelp => _t('At least 8 characters', 'Sekurang-kurangnya 8 aksara', '至少 8 个字符');
  String get passwordTooShort => _t('Use at least 8 characters', 'Gunakan sekurang-kurangnya 8 aksara', '请至少使用 8 个字符');
  String get enterPassword => _t('Enter your password', 'Masukkan kata laluan anda', '请输入密码');
  String get enterEmail => _t('Enter your email', 'Masukkan e-mel anda', '请输入电子邮件');
  String get notAnEmail =>
      _t('This does not look like an email address', 'Ini tidak kelihatan seperti alamat e-mel', '这看起来不像电子邮件地址');
  String get consentJustUpdated => _t('The consent text was just updated. Please read it again.',
      'Teks persetujuan baru sahaja dikemas kini. Sila bacanya semula.', '同意书刚刚更新，请重新阅读。');

  // ---------------------------------------------------------------- v1.2: robot check and email code
  String get robotCheck => _t('Quick check', 'Semakan pantas', '快速验证');
  String get robotCheckIntro => _t('Lumis checks that a person, not a program, is creating this account.',
      'Lumis memeriksa bahawa seorang manusia, bukan program, sedang mencipta akaun ini.', 'Lumis 需要确认创建账户的是真人，而不是程序。');
  String get robotCheckFailed => _t("The check didn't work. Please try again.", 'Semakan tidak berjaya. Sila cuba lagi.',
      '验证没有成功，请重试。');
  String get checkYourEmail => _t('Check your email', 'Semak e-mel anda', '查看你的电子邮件');
  String codeSentTo(String email) => _t('We sent a 6-digit code to $email. Enter it below to finish creating your '
          'account.', 'Kami telah menghantar kod 6 digit ke $email. Masukkan kod itu di bawah untuk melengkapkan akaun anda.',
      '我们已向 $email 发送了 6 位数验证码。请在下面输入以完成注册。');
  String get code => _t('Code', 'Kod', '验证码');
  String get enterCode => _t('Enter the 6 digits from the email', 'Masukkan 6 digit daripada e-mel', '请输入邮件中的 6 位数字');
  String get confirmEmail => _t('Confirm', 'Sahkan', '确认');
  String get sendNewCode => _t('Send a new code', 'Hantar kod baharu', '重新发送验证码');
  String sendNewCodeIn(int seconds) =>
      _t('Send a new code in $seconds s', 'Hantar kod baharu dalam $seconds s', '$seconds 秒后可重新发送');
  String get newCodeSent => _t('A new code is on its way. The old one no longer works.',
      'Kod baharu sedang dihantar. Kod lama tidak lagi berfungsi.', '新的验证码已发送，旧的验证码已失效。');
  String attemptsLeft(int n) => _t(n == 1 ? '1 try left.' : '$n tries left.',
      '$n percubaan lagi.', '还可以尝试 $n 次。');
  String get noEmailHelp => _t("No email? Check your spam folder, or wait a minute and send a new code.",
      'Tiada e-mel? Semak folder spam anda, atau tunggu seminit dan hantar kod baharu.', '没有收到邮件？请检查垃圾邮件文件夹，或等一分钟后重新发送。');
  String get wrongEmailLogOut => _t('Wrong email? Log out and sign up again',
      'Salah e-mel? Log keluar dan daftar semula', '邮箱填错了？退出后重新注册');

  // ---------------------------------------------------------------- home
  String get switchToLight => _t('Switch to light mode', 'Tukar ke mod cerah', '切换到浅色模式');
  String get switchToDark => _t('Switch to dark mode', 'Tukar ke mod gelap', '切换到深色模式');
  String get skinCheck => _t('Skin check', 'Pemeriksaan kulit', '皮肤检查');
  String get checkConcern => _t('Check a skin concern', 'Periksa masalah kulit', '检查皮肤问题');
  String get homeIntro => _t(
      'Take a close-up photo. Lumis tells you which of five conditions it looks most like, and how sure it is.',
      'Ambil foto dekat. Lumis memberitahu anda keadaan mana daripada lima yang paling menyerupainya, dan '
          'sejauh mana ia pasti.',
      '拍一张近距离照片。Lumis 会告诉你它最像五种皮肤病中的哪一种，以及有多确定。');
  String get startScreening => _t('Start a screening', 'Mula saringan', '开始检查');
  String get lastScreening => _t('Last screening', 'Saringan terakhir', '最近一次检查');
  String get dermatologists => _t('Dermatologists', 'Pakar dermatologi', '皮肤科医生');
  String get nearYou => _t('Near you, Klang Valley', 'Berdekatan, Lembah Klang', '巴生谷，你附近');
  String get history => _t('History', 'Sejarah', '历史记录');
  String get pastResults => _t('Your past results', 'Keputusan lepas anda', '以往的结果');
  String get aboutConditions => _t('About the conditions', 'Tentang keadaan kulit', '了解这些皮肤病');
  String get conditionList => _t('Acne, eczema, psoriasis, scabies, fungal', 'Jerawat, ekzema, psoriasis, kudis buta, '
      'kulat', '痤疮、湿疹、银屑病、疥疮、真菌感染');
  String get homeFooter => _t(
      'Lumis is a screening aid, not a medical diagnosis. If you are worried, or it is painful, spreading fast or you '
          'feel unwell, see a doctor.',
      'Lumis ialah alat saringan, bukan diagnosis perubatan. Jika anda risau, atau ia sakit, cepat merebak atau anda '
          'berasa tidak sihat, berjumpa doktor.',
      'Lumis 是筛查辅助工具，不是医学诊断。如果你担心，或者它很痛、扩散得很快，或你感到不适，请去看医生。');

  // ---------------------------------------------------------------- what are you checking?
  String get whatChecking => _t('What are you checking?', 'Apa yang anda periksa?', '你要检查什么？');
  String get startIntro => _t(
      'Lumis checks a photo of a rash, spot, patch or bump you can see. It answers one question: which of five '
          'conditions does it look most like?',
      'Lumis memeriksa foto ruam, bintik, tompok atau benjolan yang anda nampak. Ia menjawab satu soalan: keadaan '
          'mana daripada lima yang paling menyerupainya?',
      'Lumis 检查你看得到的皮疹、斑点、斑块或肿块的照片。它只回答一个问题：它最像五种皮肤病中的哪一种？');
  String get somethingVisible =>
      _t('A rash, spot, patch or bump I can see', 'Ruam, bintik, tompok atau benjolan yang saya nampak', '我看得到的皮疹、斑点、斑块或肿块');
  String get somethingVisibleSub => _t('Take a close-up photo of it next.', 'Seterusnya, ambil foto dekat bahagian itu.',
      '接下来近距离拍摄它。');
  String get nothingVisible => _t('Nothing visible', 'Tiada apa-apa yang kelihatan', '看不到任何东西');
  String get nothingVisibleSub => _t('For example itching, pain, or I just want to check.',
      'Contohnya gatal, sakit, atau saya hanya mahu memeriksa.', '例如瘙痒、疼痛，或者我只是想检查一下。');
  String get onlyVisible => _t('Lumis can only check skin changes you can see',
      'Lumis hanya boleh memeriksa perubahan kulit yang anda nampak', 'Lumis 只能检查你看得到的皮肤变化');
  String get onlyVisibleBody => _t(
      'Lumis always picks the closest of five conditions, even for normal skin. So it cannot tell you that your skin '
          'is healthy. It also cannot check itching or pain.',
      'Lumis sentiasa memilih yang paling hampir daripada lima keadaan, walaupun untuk kulit normal. Jadi ia tidak '
          'dapat memberitahu anda bahawa kulit anda sihat. Ia juga tidak dapat memeriksa gatal atau sakit.',
      '即使是正常皮肤，Lumis 也总会从五种皮肤病中选出最接近的一种。所以它不能告诉你皮肤是健康的，也不能检查瘙痒或疼痛。');
  String get onlyVisibleDoctor => _t(
      'If something bothers you, like itching that will not go away, pain, or a lump you can feel, see a doctor.',
      'Jika ada sesuatu yang mengganggu anda, seperti gatal yang tidak hilang, sakit, atau ketulan yang anda dapat '
          'rasa, berjumpa doktor.',
      '如果有让你不舒服的地方，例如一直不消的瘙痒、疼痛，或摸得到的肿块，请去看医生。');
  String get comeBackLater => _t('If a spot or rash appears later, come back and check it with Lumis.',
      'Jika bintik atau ruam muncul kemudian, kembali dan periksa dengan Lumis.', '如果之后出现斑点或皮疹，再回来用 Lumis 检查。');
  String get findDermatologist => _t('Find a dermatologist', 'Cari pakar dermatologi', '寻找皮肤科医生');
  String get seeSomethingAfterAll => _t('I can see something after all', 'Sebenarnya saya nampak sesuatu', '其实我看得到');
  String get backToHome => _t('Back to home', 'Kembali ke laman utama', '返回首页');

  // ---------------------------------------------------------------- camera
  String get takePhoto => _t('Take a photo', 'Ambil foto', '拍照');
  String get checkYourPhoto => _t('Check your photo', 'Semak foto anda', '检查你的照片');
  String get takePhotoButton => _t('Take photo', 'Ambil foto', '拍照');
  String get fromGallery => _t('Choose from gallery', 'Pilih dari galeri', '从相册选择');
  // v1.2: front camera, for skin you can't point the back camera at while seeing the screen (face, neck)
  String get useFrontCamera => _t('Switch to front camera', 'Tukar ke kamera hadapan', '切换到前置摄像头');
  String get useBackCamera => _t('Switch to back camera', 'Tukar ke kamera belakang', '切换到后置摄像头');
  // Front cameras focus less close than back ones, so this replaces the 10 to 15 cm tip while the front camera is on.
  String get selfieTip => _t('Front camera: about 20 to 30 cm away, hold steady',
      'Kamera hadapan: kira-kira 20 hingga 30 cm, pegang dengan stabil', '前置摄像头：距离约 20 至 30 厘米，保持稳定');
  String get cameraPermission => _t(
      'Lumis needs permission to use the camera. You can allow it in your phone settings, or choose a photo from '
          'your gallery.',
      'Lumis memerlukan kebenaran untuk menggunakan kamera. Anda boleh membenarkannya dalam tetapan telefon, atau '
          'pilih foto dari galeri anda.',
      'Lumis 需要相机权限。你可以在手机设置中允许，或从相册选择照片。');
  String get cameraFailed => _t('The camera could not start. You can choose a photo from your gallery instead.',
      'Kamera tidak dapat dimulakan. Anda boleh memilih foto dari galeri sebagai ganti.', '相机无法启动。你可以改为从相册选择照片。');
  String get photoFailed => _t('Could not take the photo. Try again.', 'Tidak dapat mengambil foto. Cuba lagi.',
      '无法拍照，请重试。');
  String get tipFill => _t('Fill the square with the skin you are worried about',
      'Penuhkan petak dengan kulit yang anda risaukan', '让方框里填满你担心的皮肤部位');
  String get tipLight => _t('Daylight or a bright room, no flash', 'Cahaya siang atau bilik yang terang, tanpa denyar',
      '在日光下或明亮的房间里，不要用闪光灯');
  String get tipDistance => _t('About 10 to 15 cm away, hold steady', 'Kira-kira 10 hingga 15 cm, pegang dengan stabil',
      '距离约 10 至 15 厘米，保持稳定');
  String get reviewGallery => _t('Lumis checks the whole photo. Is the skin in focus and does it fill most of the photo?',
      'Lumis memeriksa seluruh foto. Adakah kulit itu jelas dan memenuhi sebahagian besar foto?', 'Lumis 会检查整张照片。皮肤是否清楚，并占据照片的大部分？');
  String get reviewCamera => _t('Is the skin in focus and well lit?', 'Adakah kulit itu jelas dan cukup cahaya?',
      '皮肤是否清楚、光线充足？');
  String get retake => _t('Retake', 'Ambil semula', '重拍');
  String get usePhoto => _t('Use this photo', 'Guna foto ini', '使用这张照片');
  String get hintDark => _t('A bit dark. Move to brighter light.', 'Agak gelap. Pindah ke tempat yang lebih terang.',
      '有点暗，请移到更亮的地方。');
  String get hintBright => _t('Too bright. Avoid direct sun or flash glare.',
      'Terlalu terang. Elakkan cahaya matahari terus atau silau denyar.', '太亮了，请避开阳光直射或闪光灯反光。');
  String get hintMoving => _t('Hold the phone still.', 'Pegang telefon dengan stabil.', '请拿稳手机。');
  String get goodLight => _t('Good light', 'Cahaya baik', '光线良好');
  String get tooDark => _t('Too dark', 'Terlalu gelap', '太暗');
  String get tooBright => _t('Too bright', 'Terlalu terang', '太亮');
  String get steady => _t('Steady', 'Stabil', '稳定');
  String get moving => _t('Moving', 'Bergerak', '晃动');

  // ---------------------------------------------------------------- questions
  String get aFewQuestions => _t('A few questions', 'Beberapa soalan', '几个问题');
  String get skip => _t('Skip', 'Langkau', '跳过');
  String get questionsIntro => _t(
      'Optional. Your answers are saved with the result, so you or a doctor can see them later. They do not change '
          'what Lumis says about the photo.',
      'Pilihan. Jawapan anda disimpan bersama keputusan, supaya anda atau doktor boleh melihatnya kemudian. Ia tidak '
          'mengubah apa yang Lumis katakan tentang foto itu.',
      '可选。你的回答会和结果一起保存，方便你或医生之后查看。它们不会改变 Lumis 对照片的判断。');
  String get howLong => _t('How long have you had it?', 'Berapa lama anda mengalaminya?', '这个情况有多久了？');
  String get isItchy => _t('Is it itchy?', 'Adakah ia gatal?', '会痒吗？');
  String get isChanging => _t('Has it changed or spread recently?', 'Adakah ia berubah atau merebak baru-baru ini?',
      '最近有变化或扩散吗？');
  String get yes => _t('Yes', 'Ya', '是');
  String get no => _t('No', 'Tidak', '否');
  String get notAnswered => _t('Not answered', 'Tidak dijawab', '未回答');
  String get checkMyPhoto => _t('Check my photo', 'Periksa foto saya', '检查我的照片');
  String duration(String? key) => switch (key) {
        'under_1_week' => _t('Less than a week', 'Kurang daripada seminggu', '不到一周'),
        '1_to_4_weeks' => _t('1 to 4 weeks', '1 hingga 4 minggu', '1 至 4 周'),
        'over_1_month' => _t('More than a month', 'Lebih daripada sebulan', '超过一个月'),
        _ => notAnswered,
      };

  // ---------------------------------------------------------------- analyzing
  String get analyzing => _t('Analyzing', 'Menganalisis', '分析中');
  String get analyzingPhoto => _t('Analyzing your photo', 'Menganalisis foto anda', '正在分析你的照片');
  String get usuallyFive => _t('Usually takes about 5 seconds', 'Biasanya mengambil masa kira-kira 5 saat', '通常需要约 5 秒');
  String get slow => _t(
      'Taking longer than usual. The server may be starting up; the first check after a quiet period can take up to '
          'a minute.',
      'Mengambil masa lebih lama daripada biasa. Pelayan mungkin sedang bermula; pemeriksaan pertama selepas tempoh '
          'senyap boleh mengambil masa sehingga seminit.',
      '比平时久一些。服务器可能正在启动；闲置一段时间后的第一次检查可能需要长达一分钟。');
  String get sending => _t('Sending your photo', 'Menghantar foto anda', '正在发送照片');
  String get received => _t('Photo received', 'Foto diterima', '已收到照片');
  String get comparing => _t('Comparing with 5 conditions', 'Membandingkan dengan 5 keadaan', '正在与 5 种皮肤病比较');
  String get writing => _t('Writing your result', 'Menulis keputusan anda', '正在生成结果');
  String get keepOpen => _t(
      'Keep the app open. Your photo is sent securely and is not kept unless you chose that in Settings.',
      'Biarkan aplikasi terbuka. Foto anda dihantar dengan selamat dan tidak disimpan kecuali anda memilihnya dalam '
          'Tetapan.',
      '请保持应用打开。你的照片会安全发送，除非你在设置中选择保存，否则不会被保存。');
  String percent(int p) => _t('$p percent', '$p peratus', '百分之$p');
  String get photoCheck => _t('Photo check', 'Semakan foto', '照片检查');
  String get takeAnother => _t('Take another photo', 'Ambil foto lain', '再拍一张');

  // ---------------------------------------------------------------- result
  String get yourResult => _t('Your result', 'Keputusan anda', '你的结果');
  String get result => _t('Result', 'Keputusan', '结果');
  String get possibleMatch => _t('Possible match', 'Kemungkinan padanan', '可能是');
  String get inconclusive => _t('Inconclusive', 'Tidak muktamad', '无法判断');
  String get low => _t('Low', 'Rendah', '低');
  String get high => _t('High', 'Tinggi', '高');
  String confidence(String label) => _t('Confidence: $label', 'Keyakinan: $label', '可信度：$label');
  String get howSure => _t('How sure Lumis is', 'Sejauh mana Lumis pasti', 'Lumis 有多确定');
  String get whatSuggests => _t('What Lumis suggests', 'Cadangan Lumis', 'Lumis 的建议');
  String get findDermatologistNear => _t('Find a dermatologist near you', 'Cari pakar dermatologi berdekatan', '寻找附近的皮肤科医生');
  String get sharePdf => _t('Share with a doctor (PDF)', 'Kongsi dengan doktor (PDF)', '分享给医生（PDF）');
  String get pdfFailed => _t('The PDF could not be made. Please try again.', 'PDF tidak dapat dibuat. Sila cuba lagi.',
      '无法生成 PDF，请重试。');
  String get pdfEnglish => _t('', 'PDF untuk doktor ditulis dalam bahasa Inggeris.', '给医生的 PDF 使用英文。');
  String get yourPhoto => _t('Your photo', 'Foto anda', '你的照片');
  String get inYourPhoto => _t('In your photo', 'Dalam foto anda', '照片中');
  String get describedByClaude => _t('Described by Claude', 'Oleh Claude · B. Inggeris', 'Claude 描述 · 英文');
  String get about => _t('About', 'Tentang', '简介');
  String get commonSigns => _t('Common signs', 'Tanda biasa', '常见症状');
  String get whatYouCanDo => _t('What you can do', 'Apa yang anda boleh lakukan', '你可以怎么做');
  String get yourAnswers => _t('Your answers', 'Jawapan anda', '你的回答');
  String get answerHowLong => _t('How long', 'Berapa lama', '多久');
  String get answerItchy => _t('Itchy', 'Gatal', '痒');
  String get answerChanging => _t('Changing', 'Berubah', '有变化');
  String screenedWith(String when, String model) => _t('Screened $when with model $model.',
      'Disaring pada $when dengan model $model.', '于 $when 使用模型 $model 筛查。');
  String get writtenByClaude => _t('"In your photo" was written by Claude (Anthropic) from your photo.',
      '"Dalam foto anda" ditulis oleh Claude (Anthropic) berdasarkan foto anda, dalam bahasa Inggeris.',
      '“照片中”一节由 Claude（Anthropic）根据你的照片撰写，使用英文。');
  String get deleteScreening => _t('Delete this screening', 'Padam saringan ini', '删除这次检查');
  String get deleteScreeningQ => _t('Delete this screening?', 'Padam saringan ini?', '删除这次检查？');
  String get deleteScreeningBody => _t('The result and its photo are deleted for good.',
      'Keputusan dan fotonya dipadam secara kekal.', '结果和照片将被永久删除。');

  // ---------------------------------------------------------------- history and conditions
  String get noScreenings => _t('No screenings yet. Your results will appear here.',
      'Belum ada saringan. Keputusan anda akan dipaparkan di sini.', '还没有检查记录。你的结果会显示在这里。');
  String get whatItIs => _t('What it is', 'Apakah ia', '这是什么');
  String get needsDoctor => _t('This condition needs a doctor to confirm and treat it.',
      'Keadaan ini perlu disahkan dan dirawat oleh doktor.', '这种情况需要由医生确认和治疗。');
  String get generalInfo => _t('General information, not medical advice for you.',
      'Maklumat umum, bukan nasihat perubatan untuk anda.', '一般资讯，不是针对你的医疗建议。');
  String get onlyFive => _t(
      'Lumis only screens for these five conditions. Many other skin conditions look similar, so see a doctor if '
          'you are unsure.',
      'Lumis hanya menyaring lima keadaan ini. Banyak keadaan kulit lain kelihatan serupa, jadi berjumpa doktor jika '
          'anda tidak pasti.',
      'Lumis 只筛查这五种皮肤病。很多其他皮肤病看起来很相似，如果不确定，请去看医生。');

  // ---------------------------------------------------------------- clinics
  String get dermatologistsNearYou => _t('Dermatologists near you', 'Pakar dermatologi berdekatan', '附近的皮肤科医生');
  String placesCount(int n, bool byDistance) => byDistance
      ? _t('$n places in the Klang Valley, nearest first', '$n tempat di Lembah Klang, terdekat dahulu',
          '巴生谷 $n 个地点，由近到远')
      : _t('$n places in the Klang Valley, A to Z', '$n tempat di Lembah Klang, A hingga Z', '巴生谷 $n 个地点，按字母排序');
  String get outsideCoverage => _t(
      'You seem to be outside the Klang Valley, which is all this list covers. For other states, see the Persatuan '
          'Dermatologi Malaysia directory at dermatology.org.my.',
      'Anda nampaknya berada di luar Lembah Klang, iaitu kawasan yang diliputi senarai ini. Untuk negeri lain, lihat '
          'direktori Persatuan Dermatologi Malaysia di dermatology.org.my.',
      '你似乎不在巴生谷，而这份名单只涵盖巴生谷。其他州属请查看马来西亚皮肤科协会（Persatuan Dermatologi Malaysia）的名录：dermatology.org.my。');
  String get locationOff => _t('Location is turned off on your phone, so the list is A to Z.',
      'Lokasi dimatikan pada telefon anda, jadi senarai disusun A hingga Z.', '你的手机关闭了位置，所以名单按字母排序。');
  String get locationDenied => _t('Lumis was not allowed to use your location, so the list is A to Z.',
      'Lumis tidak dibenarkan menggunakan lokasi anda, jadi senarai disusun A hingga Z.', 'Lumis 没有获准使用你的位置，所以名单按字母排序。');
  String get locationFailed => _t('Your location could not be found, so the list is A to Z.',
      'Lokasi anda tidak dapat ditemui, jadi senarai disusun A hingga Z.', '找不到你的位置，所以名单按字母排序。');
  String get useLocationQ => _t('Use your location?', 'Gunakan lokasi anda?', '使用你的位置？');
  String get useLocationBody => _t(
      'Lumis uses your location only to sort clinics by distance. It is not stored. You can turn this off in Settings.',
      'Lumis menggunakan lokasi anda hanya untuk menyusun klinik mengikut jarak. Ia tidak disimpan. Anda boleh '
          'mematikannya dalam Tetapan.',
      'Lumis 只用你的位置按距离排列诊所，不会保存。你可以在设置中关闭。');
  String get useMyLocation => _t('Use my location', 'Guna lokasi saya', '使用我的位置');
  String get sortByDistance => _t('Sort by distance from me', 'Susun mengikut jarak dari saya', '按与我的距离排序');
  String get all => _t('All', 'Semua', '全部');
  String get government => _t('Government', 'Kerajaan', '政府');
  String get privateHospitals => _t('Private hospitals', 'Hospital swasta', '私人医院');
  String get skinClinics => _t('Skin clinics', 'Klinik kulit', '皮肤诊所');
  String get university => _t('University', 'Universiti', '大学');
  String get lowerCost => _t('Lower-cost option', 'Pilihan kos lebih rendah', '费用较低的选择');
  String get morePlaces => _t('More places', 'Tempat lain', '更多地点');
  String get noPlaces => _t('No places of this kind.', 'Tiada tempat jenis ini.', '没有这类地点。');
  String clinicsFooter(String checked, bool byDistance, String attribution) => _t(
      'Places where a dermatologist practises, from the Persatuan Dermatologi Malaysia directory (checked $checked). '
          'Lumis does not rank or recommend any of them. '
          '${byDistance ? 'Distances are in a straight line, not by road. Your location is only used to sort this list and is never stored. ' : ''}'
          'Call before you go, as hours and doctors change. $attribution.',
      'Tempat pakar dermatologi berpraktis, daripada direktori Persatuan Dermatologi Malaysia (disemak $checked). '
          'Lumis tidak menyusun kedudukan atau mengesyorkan mana-mana tempat. '
          '${byDistance ? 'Jarak ialah garis lurus, bukan ikut jalan raya. Lokasi anda hanya digunakan untuk menyusun senarai ini dan tidak pernah disimpan. ' : ''}'
          'Hubungi dahulu sebelum pergi, kerana waktu dan doktor boleh berubah. $attribution.',
      '有皮肤科医生执业的地点，来自马来西亚皮肤科协会名录（核对于 $checked）。Lumis 不对任何地点排名或推荐。'
          '${byDistance ? '距离为直线距离，不是道路距离。你的位置只用于排列这份名单，从不保存。' : ''}'
          '出发前请先打电话确认，因为营业时间和医生可能会变动。$attribution。');
  String get mapLabel => _t('Map of the places in the list', 'Peta tempat dalam senarai', '名单中各地点的地图');
  String get youAreHere => _t('You are here', 'Anda di sini', '你在这里');
  String get fullMap => _t('Full map', 'Peta penuh', '完整地图');
  String get map => _t('Map', 'Peta', '地图');
  String get childrenOnly => _t('Children only', 'Kanak-kanak sahaja', '仅限儿童');
  String get callLabel => _t('Call', 'Hubungi', '致电');
  String get directions => _t('Directions', 'Arah', '路线');
  String get website => _t('Website', 'Laman web', '网站');
  String couldNotOpen(String what) => _t('Could not open $what', 'Tidak dapat membuka $what', '无法打开 $what');
  String clinicType(String type) => switch (type) {
        'government_hospital' => _t('Government hospital', 'Hospital kerajaan', '政府医院'),
        'university_hospital' => _t('University hospital', 'Hospital universiti', '大学医院'),
        'private_hospital' => _t('Private hospital', 'Hospital swasta', '私人医院'),
        'specialist_clinic' => _t('Skin specialist clinic', 'Klinik pakar kulit', '皮肤专科诊所'),
        _ => type,
      };

  // ---------------------------------------------------------------- settings
  String get appearance => _t('Appearance', 'Paparan', '外观');
  String get light => _t('Light', 'Cerah', '浅色');
  String get dark => _t('Dark', 'Gelap', '深色');
  String get languageNote => _t('Changes the app and your results. Descriptions written by Claude stay in English.',
      'Mengubah aplikasi dan keputusan anda. Penerangan yang ditulis oleh Claude kekal dalam bahasa Inggeris.',
      '更改应用和结果的语言。Claude 撰写的描述仍为英文。');
  String get privacy => _t('Privacy', 'Privasi', '隐私');
  String get keepPhotos => _t('Keep my photos', 'Simpan foto saya', '保存我的照片');
  String get keepPhotosSub => _t('See your photos in your history. Off: photos are analyzed and not kept.',
      'Lihat foto anda dalam sejarah. Dimatikan: foto dianalisis dan tidak disimpan.', '在历史记录中查看照片。关闭时：照片只用于分析，不会保存。');
  String get useLocationClinics => _t('Use my location for clinics', 'Guna lokasi saya untuk klinik', '用我的位置查找诊所');
  String get useLocationClinicsSub => _t('Only to sort clinics by distance. Never stored.',
      'Hanya untuk menyusun klinik mengikut jarak. Tidak pernah disimpan.', '只用于按距离排列诊所，从不保存。');
  String get readConsent => _t('Read the consent text', 'Baca teks persetujuan', '阅读同意书');
  String agreedVersion(String v) => _t('You agreed to version $v', 'Anda bersetuju dengan versi $v', '你同意的版本：$v');
  String get account => _t('Account', 'Akaun', '账户');
  String get signedInAs => _t('Signed in as', 'Log masuk sebagai', '登录账户');
  String get deleteAccount => _t('Delete my account', 'Padam akaun saya', '删除我的账户');
  String get deleteAccountQ => _t('Delete your account?', 'Padam akaun anda?', '删除你的账户？');
  String get deleteAccountBody => _t(
      'Your account, every screening and every stored photo are deleted for good. This also withdraws your consent. '
          'It cannot be undone.',
      'Akaun anda, setiap saringan dan setiap foto yang disimpan dipadam secara kekal. Ini juga menarik balik '
          'persetujuan anda. Ia tidak boleh dibatalkan.',
      '你的账户、每次检查和每张保存的照片都会被永久删除。这也会撤回你的同意，且无法恢复。');
  String get deleteEverything => _t('Delete everything', 'Padam semua', '全部删除');
  String get settingsFooter => _t(
      'Lumis is a final-year student project at Sunway University and a screening aid, not a medical device. To ask '
          'for a copy of your data, see the contact in the consent text.',
      'Lumis ialah projek tahun akhir pelajar di Sunway University dan alat saringan, bukan peranti perubatan. Untuk '
          'meminta salinan data anda, lihat maklumat hubungan dalam teks persetujuan.',
      'Lumis 是双威大学的毕业班学生项目，是筛查辅助工具，不是医疗器械。如需索取你的资料副本，请查看同意书中的联系方式。');
}

extension SContext on BuildContext {
  /// The app's text in the current language: `context.s.startScreening`.
  S get s => S.of(this);
}
