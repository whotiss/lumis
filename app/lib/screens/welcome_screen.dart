import 'package:flutter/material.dart';

import '../l10n.dart';
import '../language_picker.dart';
import '../sparkle.dart';
import '../theme.dart';
import '../widgets.dart';
import 'consent_screen.dart';
import 'login_screen.dart';

/// Onboarding: what Lumis is and is not, before anything else (CP1 section 3.4.2).
class WelcomeScreen extends StatelessWidget {
  const WelcomeScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final t = Theme.of(context).textTheme;
    final s = context.s;
    return Scaffold(
      body: SafeArea(
        child: LayoutBuilder(
          builder: (context, box) => SingleChildScrollView(
            padding: const EdgeInsets.fromLTRB(24, 24, 24, 28),
            child: ConstrainedBox(
              constraints: BoxConstraints(minHeight: box.maxHeight - 52),
              child: IntrinsicHeight(
                child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                  // Language first, so someone who does not read English can switch before anything else.
                  const Align(alignment: Alignment.centerRight, child: LanguageButton()),
                  const SizedBox(height: 24),
                  Expanded(
                    child: Column(mainAxisAlignment: MainAxisAlignment.center, children: [
                      const Sparkle(size: 150, animate: true),
                      const SizedBox(height: 34),
                      Semantics(
                        header: true,
                        label: 'Lumis',
                        child: ExcludeSemantics(
                          child: Padding(
                            padding: const EdgeInsets.only(left: 12), // balances the letter spacing after the S
                            child: Text('LUMIS',
                                style: TextStyle(
                                    fontFamily: headingFont,
                                    fontWeight: FontWeight.w300,
                                    fontSize: 40,
                                    letterSpacing: 12,
                                    color: p.ink)),
                          ),
                        ),
                      ),
                      const SizedBox(height: 22),
                      ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 310),
                        child: Text(
                          s.welcomeIntro,
                          textAlign: TextAlign.center,
                          style: t.bodyLarge?.copyWith(color: p.body),
                        ),
                      ),
                      const SizedBox(height: 14),
                      ConstrainedBox(
                        constraints: const BoxConstraints(maxWidth: 300),
                        child: Text(
                          s.welcomeDisclaimer,
                          textAlign: TextAlign.center,
                          style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, height: 1.5, color: p.faint),
                        ),
                      ),
                    ]),
                  ),
                  const SizedBox(height: 28),
                  LumisButton(
                    label: s.getStarted,
                    onPressed: () => Navigator.push(
                        context, MaterialPageRoute(builder: (_) => const ConsentScreen(mode: ConsentMode.register))),
                  ),
                  const SizedBox(height: 10),
                  LumisButton.secondary(
                    label: s.haveAccount,
                    onPressed: () => Navigator.push(context, MaterialPageRoute(builder: (_) => const LoginScreen())),
                  ),
                ]),
              ),
            ),
          ),
        ),
      ),
    );
  }
}
