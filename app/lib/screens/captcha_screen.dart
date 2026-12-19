import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:webview_flutter/webview_flutter.dart';

import '../api.dart';
import '../l10n.dart';
import '../theme.dart';
import '../widgets.dart';

/// v1.2: the robot check before an account is created (Cloudflare Turnstile). The page comes from the Lumis
/// server (GET /auth/captcha), so it runs on the address the Turnstile key allows; it hands back a token, which
/// the server checks with Cloudflare when the account is created. Pops with the token, or null if the person
/// goes back.
class CaptchaScreen extends StatefulWidget {
  const CaptchaScreen({super.key});

  @override
  State<CaptchaScreen> createState() => _CaptchaScreenState();
}

class _CaptchaScreenState extends State<CaptchaScreen> {
  late final WebViewController _web;
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    final api = context.read<Api>();
    _web = WebViewController()
      ..setJavaScriptMode(JavaScriptMode.unrestricted) // Turnstile is a script
      ..setBackgroundColor(Colors.transparent)
      ..addJavaScriptChannel('LumisCaptcha', onMessageReceived: (m) => _onMessage(m.message))
      ..setNavigationDelegate(NavigationDelegate(
        onPageFinished: (_) {
          if (mounted) setState(() => _loading = false);
        },
        onWebResourceError: (e) {
          if (mounted && (e.isForMainFrame ?? true)) setState(() => _error = context.s.offline);
        },
        // Only the Lumis page and Cloudflare's widget may load; any other link stays out of the app.
        onNavigationRequest: (r) {
          final host = Uri.tryParse(r.url)?.host ?? '';
          final allowed = host == api.captchaPage().host || host == 'challenges.cloudflare.com';
          return allowed ? NavigationDecision.navigate : NavigationDecision.prevent;
        },
      ))
      ..loadRequest(api.captchaPage());
  }

  void _onMessage(String message) {
    if (!mounted) return;
    if (message.startsWith('token:')) {
      Navigator.pop(context, message.substring('token:'.length));
    } else if (message.startsWith('error')) {
      setState(() => _error = context.s.robotCheckFailed);
    }
    // "expired": the widget renews itself, nothing to do
  }

  void _retry() {
    setState(() {
      _error = null;
      _loading = true;
    });
    _web.reload();
  }

  @override
  Widget build(BuildContext context) {
    final s = context.s;
    return Scaffold(
      appBar: lumisAppBar(context, title: s.robotCheck),
      body: _error != null
          ? ErrorView(message: _error!, onRetry: _retry)
          : Column(children: [
              Padding(
                padding: const EdgeInsets.fromLTRB(20, 4, 20, 8),
                child: Text(s.robotCheckIntro,
                    style: TextStyle(fontSize: 14, height: 1.45, color: context.palette.muted)),
              ),
              Expanded(
                child: Stack(children: [
                  WebViewWidget(controller: _web),
                  if (_loading) const Center(child: CircularProgressIndicator()),
                ]),
              ),
            ]),
    );
  }
}
