import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../api.dart';
import '../auth_state.dart';
import '../l10n.dart';
import '../robot_check.dart';
import '../widgets.dart';

String? validateEmail(String? v, [S s = const S('en')]) {
  final email = (v ?? '').trim();
  if (email.isEmpty) return s.enterEmail;
  if (!RegExp(r'^[^@\s]+@[^@\s]+\.[^@\s]+$').hasMatch(email)) return s.notAnEmail;
  return null;
}

/// Creating the account, after the consent boxes were ticked on the previous screen. v1.2: if the server asks for
/// it, the robot check (Cloudflare) sits under the password field; if the server emails a code, the "check your
/// email" screen follows (AuthGate shows it).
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
  final _check = GlobalKey<RobotCheckState>();
  bool _busy = false;
  bool _hide = true;
  bool _captcha = false; // the server wants the robot check
  String? _token; // from the robot check; works once

  @override
  void initState() {
    super.initState();
    // If this fails, the server's answer to the sign-up (captcha_failed) still brings the check up.
    context.read<Api>().authOptions().then((o) {
      if (mounted && o.captcha) setState(() => _captcha = true);
    }, onError: (_) {});
  }

  @override
  void dispose() {
    _email.dispose();
    _password.dispose();
    super.dispose();
  }

  Future<void> _submit() async {
    if (!_form.currentState!.validate()) return;
    if (_captcha && _token == null) {
      showMessage(context, context.s.robotCheckNeeded);
      return;
    }
    setState(() => _busy = true);
    final auth = context.read<AuthState>();
    try {
      await auth.register(
        email: _email.text.trim(),
        password: _password.text,
        consentVersion: widget.consentVersion,
        consentStorage: widget.consentStorage,
        consentLocation: widget.consentLocation,
        captchaToken: _token,
      );
      // Home, or "check your email" when the server sent a code
      if (mounted) Navigator.of(context).popUntil((r) => r.isFirst);
    } on ApiException catch (e) {
      if (!mounted) return;
      _check.currentState?.reset(); // the server may have used the token up
      if (e.code == 'consent_outdated') {
        showMessage(context, context.s.consentJustUpdated);
        Navigator.pop(context);
      } else if (e.code == 'captcha_failed') {
        setState(() => _captcha = true);
        showMessage(context, context.s.robotCheckNeeded);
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
            if (_captcha) ...[
              const SizedBox(height: 16),
              RobotCheck(key: _check, onToken: (t) => setState(() => _token = t)),
            ],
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
