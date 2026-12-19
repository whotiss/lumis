import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:webview_flutter/webview_flutter.dart';

import 'api.dart';
import 'l10n.dart';
import 'theme.dart';

/// v1.2: the robot check (Cloudflare Turnstile), shown under the password field on the sign-up screen. The
/// widget page comes from the Lumis server (GET /auth/captcha), so it runs on the address the Turnstile key
/// allows. It hands a token to [onToken], which goes with the sign-up and is checked by the server with
/// Cloudflare; [onToken] gets null when the token expires or the check is reset. A token works once, so the
/// sign-up screen calls [RobotCheckState.reset] after a failed attempt.
class RobotCheck extends StatefulWidget {
  const RobotCheck({super.key, required this.onToken});
  final ValueChanged<String?> onToken;

  /// Replaces the web view in tests and screenshots, where no web view can run.
  @visibleForTesting
  static Widget Function(BuildContext context)? debugView;

  @override
  State<RobotCheck> createState() => RobotCheckState();
}

class RobotCheckState extends State<RobotCheck> {
  static const height = 70.0; // Turnstile's widget is 65 pixels tall
  WebViewController? _web;
  bool _loading = true;
  String? _error;

  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    if (_web != null || RobotCheck.debugView != null) return;
    final api = context.read<Api>();
    final page = api.captchaPage(theme: context.palette.isDark ? 'dark' : 'light');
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
        // Only the Lumis page and Cloudflare's widget may load as the page; any other link stays out of the
        // app. Frames inside the page are left alone: Turnstile's own frames load about:blank and similar,
        // and blocking them leaves the check stuck on "Verifying" (seen on iPhone, 19 Dec 2026).
        onNavigationRequest: (r) {
          if (!r.isMainFrame) return NavigationDecision.navigate;
          final host = Uri.tryParse(r.url)?.host ?? '';
          final allowed = host == page.host || host == 'challenges.cloudflare.com';
          return allowed ? NavigationDecision.navigate : NavigationDecision.prevent;
        },
      ))
      ..loadRequest(page);
  }

  void _onMessage(String message) {
    if (!mounted) return;
    if (message.startsWith('token:')) {
      widget.onToken(message.substring('token:'.length));
    } else if (message == 'expired') {
      widget.onToken(null); // the widget renews itself and sends a new token
    } else if (message.startsWith('error')) {
      widget.onToken(null);
      setState(() => _error = context.s.robotCheckFailed);
    }
  }

  /// Starts the check again, for example after a sign-up attempt used up the token.
  void reset() {
    widget.onToken(null);
    if (_web == null) return;
    setState(() {
      _error = null;
      _loading = true;
    });
    _web!.reload();
  }

  @override
  Widget build(BuildContext context) {
    final debug = RobotCheck.debugView;
    if (debug != null) return SizedBox(height: height, child: debug(context));
    if (_error != null) {
      return SizedBox(
        height: height,
        child: Row(children: [
          Expanded(child: Text(_error!, style: TextStyle(fontSize: 13, color: context.palette.danger))),
          TextButton(onPressed: reset, child: Text(context.s.tryAgain)),
        ]),
      );
    }
    return SizedBox(
      height: height,
      child: Stack(children: [
        WebViewWidget(controller: _web!),
        if (_loading) const Center(child: SizedBox(width: 22, height: 22, child: CircularProgressIndicator(strokeWidth: 2))),
      ]),
    );
  }
}
