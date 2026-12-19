import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:provider/provider.dart';

import '../api.dart';
import '../auth_state.dart';
import '../l10n.dart';
import '../theme.dart';
import '../widgets.dart';

/// v1.2: "Check your email". Shown after sign-up (and at every start) until the 6-digit code from the email is
/// entered; screenings are refused until then. Accounts made before v1.2 never see it.
class VerifyEmailScreen extends StatefulWidget {
  const VerifyEmailScreen({super.key});

  @override
  State<VerifyEmailScreen> createState() => _VerifyEmailScreenState();
}

class _VerifyEmailScreenState extends State<VerifyEmailScreen> {
  static const _resendWait = 60; // the server allows one code a minute

  final _code = TextEditingController();
  bool _busy = false;
  String? _error;
  int _wait = _resendWait; // a code was just sent with the sign-up
  Timer? _timer;

  @override
  void initState() {
    super.initState();
    _countDown(_resendWait);
  }

  @override
  void dispose() {
    _timer?.cancel();
    _code.dispose();
    super.dispose();
  }

  void _countDown(int seconds) {
    _timer?.cancel();
    setState(() => _wait = seconds);
    _timer = Timer.periodic(const Duration(seconds: 1), (t) {
      if (!mounted) return t.cancel();
      setState(() => _wait = _wait > 0 ? _wait - 1 : 0);
      if (_wait == 0) t.cancel();
    });
  }

  Future<void> _confirm() async {
    final s = context.s;
    final code = _code.text.trim();
    if (!RegExp(r'^\d{6}$').hasMatch(code)) {
      setState(() => _error = s.enterCode);
      return;
    }
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      await context.read<AuthState>().verifyEmail(code); // the home screen takes over
    } on ApiException catch (e) {
      if (!mounted) return;
      final left = e.detail?['attempts_left'];
      setState(() => _error = e.code == 'wrong_code' && left is int ? '${e.message} ${s.attemptsLeft(left)}' : e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  Future<void> _resend() async {
    setState(() {
      _busy = true;
      _error = null;
    });
    try {
      final wait = await context.read<AuthState>().resendCode();
      if (!mounted) return;
      _code.clear();
      showMessage(context, context.s.newCodeSent);
      _countDown(wait);
    } on ApiException catch (e) {
      if (!mounted) return;
      final retry = e.detail?['retry_after'];
      if (retry is int) _countDown(retry);
      setState(() => _error = e.message);
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final s = context.s;
    final auth = context.watch<AuthState>();
    final muted = TextStyle(fontSize: 14, height: 1.45, color: context.palette.muted);
    return Scaffold(
      appBar: lumisAppBar(context, title: s.checkYourEmail),
      body: ListView(
        padding: const EdgeInsets.all(20),
        children: [
          Text(s.codeSentTo(auth.user?.email ?? ''), style: Theme.of(context).textTheme.bodyLarge),
          const SizedBox(height: 20),
          TextField(
            controller: _code,
            keyboardType: TextInputType.number,
            autofillHints: const [AutofillHints.oneTimeCode],
            inputFormatters: [FilteringTextInputFormatter.digitsOnly, LengthLimitingTextInputFormatter(6)],
            textAlign: TextAlign.center,
            style: const TextStyle(fontSize: 26, letterSpacing: 10, fontFeatures: [FontFeature.tabularFigures()]),
            decoration: InputDecoration(labelText: s.code, errorText: _error, errorMaxLines: 3),
            onSubmitted: (_) => _confirm(),
          ),
          const SizedBox(height: 20),
          FilledButton(
            onPressed: _busy ? null : _confirm,
            child: _busy
                ? const SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2))
                : Text(s.confirmEmail),
          ),
          const SizedBox(height: 12),
          OutlinedButton(
            onPressed: _busy || _wait > 0 ? null : _resend,
            child: Text(_wait > 0 ? s.sendNewCodeIn(_wait) : s.sendNewCode),
          ),
          const SizedBox(height: 20),
          Text(s.noEmailHelp, style: muted),
          const SizedBox(height: 8),
          Align(
            alignment: Alignment.centerLeft,
            child: TextButton(
              style: TextButton.styleFrom(padding: EdgeInsets.zero),
              onPressed: _busy ? null : auth.logout,
              child: Text(s.wrongEmailLogOut),
            ),
          ),
        ],
      ),
    );
  }
}
