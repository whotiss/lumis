import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../api.dart';
import '../auth_state.dart';
import '../l10n.dart';
import '../models.dart';
import '../widgets.dart';
import 'captcha_screen.dart';

String? validateEmail(String? v, [S s = const S('en')]) {
  final email = (v ?? '').trim();
  if (email.isEmpty) return s.enterEmail;
  if (!RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(email)) return s.notAnEmail;
  return null;
}

/// Creating the account, after the consent boxes were ticked on the previous screen. v1.2: if the server asks for
/// it, a robot check comes first (CaptchaScreen); if it emails a code, the "check your email" screen follows
/// (AuthGate shows it).
class RegisterScreen extends StatefulWidget {
  const RegisterScreen({
    super.key,
    required this.consentVersion,
    required this.consentStorage,
    required this.consentLocation,
  });
  final String consentVersion;
  final bool consentStorage;
  final bool consentLocation;

  @override
  State<RegisterScreen> createState() => _RegisterScreenState();
}

class _RegisterScreenState extends State<RegisterScreen> {
  final _form = GlobalKey<FormState>();
  final _email = TextEditingController();
  final _password = TextEditingController();
  bool _busy = false;
  bool _hide = true;
  late final Future<AuthOptions> _options;

  @override
  void initState() {
    super.initState();
    // Asked early, so the robot check opens without a wait. If this fails, the server's answer to the sign-up
    // (captcha_failed) still opens it.
    _options = context.read<Api>().authOptions().catchError((_) => const AuthOptions());
  }

  /// Opens the robot check; null if the person went back.
  Future<String?> _robotCheck() =>
      Navigator.push<String>(context, MaterialPageRoute(builder: (_) => const CaptchaScreen()));

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_form.currentState!.validate()) return;
    setState(() => _busy = true);
    final auth = context.read<AuthState>();
    Future<void> create(String? token) => auth.register(
          email: _email.text.trim(),
          password: _password.text,
          consentVersion: widget.consentVersion,
          consentStorage: widget.consentStorage,
          consentLocation: widget.consentLocation,
          captchaToken: token,
        );
    try {
      String? token;
      if ((await _options).captcha) {
        token = await _robotCheck();
        if (token == null) return; // went back from the check
      }
      try {
        await create(token);
      } on ApiException catch (e) {
        if (e.code != 'captcha_failed' || !mounted) rethrow;
        token = await _robotCheck(); // the server wants the check (or the token was too old): once more
        if (token == null) return;
        await create(token);
      }
      // Home, or "check your email" when the server sent a code
      if (mounted) Navigator.of(context).popUntil((r) => r.isFirst);
    } on ApiException catch (e) {
      if (!mounted) return;
      if (e.code == 'consent_outdated') {
        showMessage(context, context.s.consentJustUpdated);
        Navigator.pop(context);
      } else {
        showMessage(context, e.message);
      }
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = context.s;
    return Scaffold(
      appBar: lumisAppBar(context, title: s.createYourAccount),
      body: Form(
        key: _form,
        child: ListView(
          padding: const EdgeInsets.all(20),
          children: [
            TextFormField(
              controller: _email,
              keyboardType: TextInputType.emailAddress,
              autofillHints: const [AutofillHints.email],
              decoration: InputDecoration(labelText: s.email),
              validator: (v) => validateEmail(v, s),
            ),
            const SizedBox(height: 16),
            TextFormField(
              controller: _password,
              obscureText: _hide,
              autofillHints: const [AutofillHints.newPassword],
              decoration: InputDecoration(
                labelText: s.password,
                helperText: s.passwordHelp,
                suffixIcon: IconButton(
                  icon: Icon(_hide ? Icons.visibility_outlined : Icons.visibility_off_outlined),
                  onPressed: () => setState(() => _hide = !_hide),
                ),
              ),
              validator: (v) => (v ?? '').length < 8 ? s.passwordTooShort : null,
            ),
            const SizedBox(height: 24),
            FilledButton(
              onPressed: _busy ? null : _submit,
              child: _busy
                  ? const SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2))
                  : Text(s.createAccount),
            ),
          ],
        ),
      ),
    );
  }
}
