import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:provider/provider.dart';

import 'api.dart';
import 'app_settings.dart';
import 'auth_state.dart';
import 'l10n.dart';
import 'screens/consent_screen.dart';
import 'screens/home_screen.dart';
import 'screens/verify_email_screen.dart';
import 'screens/welcome_screen.dart';
import 'sparkle.dart';
import 'theme.dart';
import 'widgets.dart';

void main() {
  WidgetsFlutterBinding.ensureInitialized();
  final api = Api();
  runApp(MultiProvider(
    providers: [
      Provider<Api>.value(value: api),
      ChangeNotifierProvider(create: (_) => AppSettings()..load()),
      ChangeNotifierProvider(create: (_) => AuthState(api)..start()),
    ],
    child: const LumisApp(),
  ));
}

class LumisApp extends StatelessWidget {
  const LumisApp({super.key});

  @override
  Widget build(BuildContext context) {
    final settings = context.watch<AppSettings>();
    return MaterialApp(
      title: 'Lumis',
      debugShowCheckedModeBanner: false,
      theme: lumisTheme(Brightness.light),
      darkTheme: lumisTheme(Brightness.dark),
      themeMode: settings.themeMode,
      // English, Bahasa Melayu and Simplified Chinese. With no choice made, Flutter picks the phone's language if
      // it is one of these (any Malay or Chinese variant), otherwise English.
      locale: settings.language == null ? null : Locale(settings.language!),
      supportedLocales: [for (final l in S.languages) Locale(l)],
      localizationsDelegates: GlobalMaterialLocalizations.delegates,
      builder: (context, child) {
        // Keep the server's answers in the same language as the screens.
        context.read<Api>().language = S.of(context).lang;
        return child!;
      },
      home: const AuthGate(),
    );
  }
}

/// Chooses the first screen: welcome (logged out), consent (text changed since the person agreed), "check your
/// email" (v1.2: sign-up code not entered yet), or home.
class AuthGate extends StatelessWidget {
  const AuthGate({super.key});

  @override
  Widget build(BuildContext context) {
    final auth = context.watch<AuthState>();
    return switch (auth.status) {
      AuthStatus.starting => const Scaffold(body: Center(child: Sparkle(size: 72, animate: true))),
      AuthStatus.loggedOut => const WelcomeScreen(),
      AuthStatus.needsConsent => const ConsentScreen(mode: ConsentMode.update),
      AuthStatus.needsVerification => const VerifyEmailScreen(),
      AuthStatus.ready => const HomeScreen(),
      AuthStatus.error => Scaffold(
          body: ErrorView(message: auth.errorMessage ?? context.s.somethingWrong, onRetry: auth.start),
        ),
    };
  }
}
