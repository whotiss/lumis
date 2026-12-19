// v1.2: email verification and the robot check at sign-up, and the app version. Run with: flutter test
import 'dart:convert';
import 'dart:io';

import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:lumis/api.dart';
import 'package:lumis/auth_state.dart';
import 'package:lumis/config.dart';
import 'package:lumis/l10n.dart';
import 'package:lumis/models.dart';
import 'package:lumis/screens/verify_email_screen.dart';
import 'package:lumis/theme.dart';
import 'package:provider/provider.dart';

Map<String, dynamic> userJson({bool? verified}) => {
      'id': 1, 'email': 'new@example.com', 'consent_storage': false, 'consent_location': false,
      'consent_version': '2026-12-19', 'consent_current': true, 'created_at': '2026-12-19T10:00:00Z',
      'email_verified': ?verified,
    };

http.Response json(Object body, [int status = 200]) =>
    http.Response.bytes(utf8.encode(jsonEncode(body)), status, headers: {'content-type': 'application/json'});

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  group('reading the API', () {
    test('email_verified, and servers from before v1.2 that do not send it', () {
      expect(AppUser.fromJson(userJson(verified: false)).emailVerified, isFalse);
      expect(AppUser.fromJson(userJson(verified: true)).emailVerified, isTrue);
      expect(AppUser.fromJson(userJson()).emailVerified, isTrue);
    });

    test('auth options; a server without the endpoint asks for nothing extra', () async {
      final on = Api(client: MockClient((_) async => json({'captcha': true, 'email_verification': true})));
      final opts = await on.authOptions();
      expect(opts.captcha && opts.emailVerification, isTrue);
      final old = Api(client: MockClient((_) async => json({'detail': 'Not Found'}, 404)));
      final none = await old.authOptions();
      expect(none.captcha || none.emailVerification, isFalse);
    });

    test('the captcha token is sent only when there is one', () async {
      final bodies = <Map<String, dynamic>>[];
      final api = Api(client: MockClient((r) async {
        bodies.add(jsonDecode(r.body) as Map<String, dynamic>);
        return json({'access_token': 't', 'token_type': 'bearer'}, 201);
      }));
      Future<void> reg(String? token) => api.register(email: 'a@example.com', password: 'correct horse',
          consentVersion: 'v', confirmAdult: true, consentStorage: false, consentLocation: false, captchaToken: token);
      await reg(null);
      await reg('tok');
      expect(bodies[0].containsKey('captcha_token'), isFalse);
      expect(bodies[1]['captcha_token'], 'tok');
    });

    test('the captcha page is on the Lumis server, in the app language', () {
      final api = Api(baseUrl: 'https://lumis.example')..language = 'ms';
      expect(api.captchaPage().toString(), 'https://lumis.example/auth/captcha?lang=ms&theme=auto');
    });
  });

  group('signing up with a code', () {
    late List<http.Request> calls;
    late AuthState auth;

    Future<void> pumpVerify(WidgetTester tester, {required http.Response Function(http.Request) verify}) async {
      FlutterSecureStorage.setMockInitialValues({'lumis_token': 'tok'});
      calls = [];
      final api = Api(client: MockClient((r) async {
        calls.add(r);
        if (r.url.path == '/me') return json(userJson(verified: false));
        if (r.url.path == '/auth/verify') return verify(r);
        return json({'detail': 'Not Found'}, 404);
      }));
      auth = AuthState(api);
      await auth.start();
      await tester.pumpWidget(MultiProvider(
        providers: [Provider<Api>.value(value: api), ChangeNotifierProvider.value(value: auth)],
        child: MaterialApp(
          theme: lumisTheme(Brightness.light),
          supportedLocales: [for (final l in S.languages) Locale(l)],
          localizationsDelegates: GlobalMaterialLocalizations.delegates,
          home: const VerifyEmailScreen(),
        ),
      ));
    }

    testWidgets('an unverified account waits on "check your email"', (tester) async {
      await pumpVerify(tester, verify: (_) => json(userJson(verified: true)));
      expect(auth.status, AuthStatus.needsVerification);
      expect(find.textContaining('new@example.com'), findsOneWidget);
      expect(find.textContaining('Send a new code in'), findsOneWidget); // a code was just sent

      await tester.enterText(find.byType(TextField), '123456');
      await tester.tap(find.text('Confirm'));
      await tester.pumpAndSettle();
      expect(jsonDecode(calls.last.body), {'code': '123456'});
      expect(auth.status, AuthStatus.ready);
    });

    testWidgets('a wrong code says how many tries are left', (tester) async {
      await pumpVerify(tester,
          verify: (_) => json({
                'detail': {'code': 'wrong_code', 'message': 'That code is not right.', 'attempts_left': 3}
              }, 400));
      await tester.enterText(find.byType(TextField), '000000');
      await tester.tap(find.text('Confirm'));
      await tester.pumpAndSettle();
      expect(find.text('That code is not right. 3 tries left.'), findsOneWidget);
      expect(auth.status, AuthStatus.needsVerification);
    });

    testWidgets('fewer than 6 digits is caught before sending', (tester) async {
      await pumpVerify(tester, verify: (_) => json(userJson(verified: true)));
      await tester.enterText(find.byType(TextField), '12a4');
      await tester.tap(find.text('Confirm'));
      await tester.pump();
      expect(find.text('Enter the 6 digits from the email'), findsOneWidget);
      expect(calls.where((c) => c.url.path == '/auth/verify'), isEmpty);
    });
  });

  test('every v1.2 sentence exists in all three languages', () {
    for (final lang in S.languages) {
      final s = S(lang);
      for (final text in [s.robotCheckNeeded, s.robotCheckFailed, s.checkYourEmail, s.codeSentTo('a@b.c'), s.enterCode,
          s.sendNewCode, s.sendNewCodeIn(30), s.newCodeSent, s.noEmailHelp, s.wrongEmailLogOut, s.useFrontCamera,
          s.useBackCamera, s.selfieTip]) {
        expect(text, isNotEmpty);
      }
      if (lang != 'en') expect(s.checkYourEmail, isNot(const S('en').checkYourEmail));
    }
  });

  test('appVersion matches pubspec.yaml', () {
    final pubspec = File('pubspec.yaml').readAsStringSync();
    final version = RegExp(r'^version:\s*([\d.]+)\+', multiLine: true).firstMatch(pubspec)!.group(1);
    expect(appVersion, version);
  });
}
