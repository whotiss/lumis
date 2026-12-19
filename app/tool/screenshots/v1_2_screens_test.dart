// Renders the v1.2 screens to PNG for the report and design files, in the same size and dark theme as
// docs/design/shots/report (1186 x 2390, 3x). Not part of `flutter test`; run from app/ with:
//   flutter test tool/screenshots/v1_2_screens_test.dart
// Output: docs/design/shots/v1.2/. The camera preview is a stand-in (no camera in a test), and the robot-check
// widget is a capture of Cloudflare's real widget (test key) in place of the app's web view.
// ignore_for_file: depend_on_referenced_packages, invalid_use_of_visible_for_testing_member
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:ui' as ui;

import 'package:camera_platform_interface/camera_platform_interface.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:lumis/api.dart';
import 'package:lumis/auth_state.dart';
import 'package:lumis/l10n.dart';
import 'package:lumis/robot_check.dart';
import 'package:lumis/screens/capture_screen.dart';
import 'package:lumis/screens/register_screen.dart';
import 'package:lumis/screens/verify_email_screen.dart';
import 'package:lumis/theme.dart';
import 'package:provider/provider.dart';

const outDir = '../docs/design/shots/v1.2';
final _shot = GlobalKey();

Future<void> loadFonts() async {
  Future<void> family(String name, List<String> files) async {
    final loader = FontLoader(name);
    for (final f in files) {
      loader.addFont(Future.value(ByteData.sublistView(File(f).readAsBytesSync())));
    }
    await loader.load();
  }

  await family('Jost', ['assets/fonts/Jost-300.ttf', 'assets/fonts/Jost-400.ttf', 'assets/fonts/Jost-500.ttf']);
  await family('Inter', [
    'assets/fonts/Inter-300.ttf', 'assets/fonts/Inter-400.ttf', 'assets/fonts/Inter-500.ttf', 'assets/fonts/Inter-600.ttf'
  ]);
  final sdk = Platform.environment['FLUTTER_ROOT']!; // set by `flutter test`
  await family('MaterialIcons', ['$sdk/bin/cache/artifacts/material_fonts/materialicons-regular.otf']);
}

http.Response json(Object body, [int status = 200]) =>
    http.Response.bytes(utf8.encode(jsonEncode(body)), status, headers: {'content-type': 'application/json'});

Api fakeApi({required bool verified}) => Api(client: MockClient((r) async {
      switch (r.url.path) {
        case '/auth/options':
          return json({'captcha': true, 'email_verification': true});
        case '/me':
          return json({
            'id': 1, 'email': 'aisyah.tan@example.com', 'consent_storage': true, 'consent_location': false,
            'consent_version': '2026-12-19', 'consent_current': true, 'email_verified': verified,
            'created_at': '2026-12-19T10:00:00Z',
          });
        case '/auth/verify':
          return json({
            'detail': {'code': 'wrong_code', 'message': 'That code is not right. Check the email and try again.',
              'attempts_left': 4}
          }, 400);
      }
      return json({'detail': 'Not Found'}, 404);
    }));

Widget app(Widget home, Api api, {AuthState? auth}) => RepaintBoundary(
      key: _shot,
      child: MultiProvider(
        providers: [
          Provider<Api>.value(value: api),
          if (auth != null) ChangeNotifierProvider.value(value: auth),
        ],
        child: MaterialApp(
          debugShowCheckedModeBanner: false,
          theme: lumisTheme(Brightness.dark),
          supportedLocales: [for (final l in S.languages) Locale(l)],
          localizationsDelegates: GlobalMaterialLocalizations.delegates,
          home: home,
        ),
      ),
    );

Future<void> save(WidgetTester tester, String name) async {
  await tester.pump(const Duration(milliseconds: 50));
  await tester.runAsync(() async {
    final boundary = _shot.currentContext!.findRenderObject()! as RenderRepaintBoundary;
    final image = await boundary.toImage(pixelRatio: 3);
    final png = await image.toByteData(format: ui.ImageByteFormat.png);
    File('$outDir/$name.png').writeAsBytesSync(png!.buffer.asUint8List());
  });
}

/// Two cameras whose "preview" is a soft gradient, as in the report's camera screenshot.
class FakeCameras extends CameraPlatform {
  final _back = const CameraDescription(name: 'back', lensDirection: CameraLensDirection.back, sensorOrientation: 90);
  final _front =
      const CameraDescription(name: 'front', lensDirection: CameraLensDirection.front, sensorOrientation: 270);
  var _next = 0;

  @override
  Future<List<CameraDescription>> availableCameras() async => [_back, _front];
  @override
  Future<int> createCameraWithSettings(CameraDescription d, MediaSettings? s) async => ++_next;
  @override
  Future<int> createCamera(CameraDescription d, ResolutionPreset? r, {bool enableAudio = false}) async => ++_next;
  @override
  Stream<CameraInitializedEvent> onCameraInitialized(int id) =>
      Stream.value(CameraInitializedEvent(id, 1920, 1080, ExposureMode.auto, true, FocusMode.auto, true));
  @override
  Stream<CameraErrorEvent> onCameraError(int id) => StreamController<CameraErrorEvent>().stream; // stays open, never errors
  @override
  Stream<CameraClosingEvent> onCameraClosing(int id) => const Stream.empty();
  @override
  Stream<DeviceOrientationChangedEvent> onDeviceOrientationChanged() => const Stream.empty();
  @override
  Future<void> initializeCamera(int id, {ImageFormatGroup imageFormatGroup = ImageFormatGroup.unknown}) async {}
  @override
  Future<void> setFlashMode(int id, FlashMode mode) async {}
  @override
  bool supportsImageStreaming() => true;
  @override
  Stream<CameraImageData> onStreamedFrameAvailable(int id, {CameraImageStreamOptions? options}) =>
      const Stream.empty();
  @override
  Future<void> dispose(int id) async {}
  @override
  Widget buildPreview(int id) => const DecoratedBox(
        decoration: BoxDecoration(
          gradient: RadialGradient(colors: [Color(0xFF8A7F74), Color(0xFF5E5852), Color(0xFF3A3633)]),
        ),
      );
}

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() async {
    Directory(outDir).createSync(recursive: true);
    await loadFonts();
    CameraPlatform.instance = FakeCameras();
  });

  void phone(WidgetTester tester) {
    tester.view.physicalSize = const Size(1186, 2390);
    tester.view.devicePixelRatio = 3;
    addTearDown(tester.view.reset);
  }

  testWidgets('17 create account with the robot check (v1.2)', (tester) async {
    phone(tester);
    final widget = MemoryImage(File('tool/screenshots/turnstile_widget.png').readAsBytesSync());
    RobotCheck.debugView = (_) => Align(alignment: Alignment.centerLeft, child: Image(image: widget, height: 51));
    addTearDown(() => RobotCheck.debugView = null);
    await tester.pumpWidget(app(
        const RegisterScreen(consentVersion: '2026-12-19', consentStorage: true, consentLocation: false),
        fakeApi(verified: false)));
    await tester.runAsync(() async {
      await precacheImage(widget, tester.element(find.byType(RegisterScreen)));
      await Future<void>.delayed(const Duration(milliseconds: 100)); // the options answer arrives
    });
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextFormField).at(0), 'aisyah.tan@example.com');
    await tester.enterText(find.byType(TextFormField).at(1), 'correct horse');
    FocusManager.instance.primaryFocus?.unfocus();
    await tester.pumpAndSettle();
    await save(tester, '17_create_account');
  });

  Future<AuthState> unverified(Api api) async {
    FlutterSecureStorage.setMockInitialValues({'lumis_token': 'tok'});
    final auth = AuthState(api);
    await auth.start();
    return auth;
  }

  testWidgets('19 check your email', (tester) async {
    phone(tester);
    final api = fakeApi(verified: false);
    final auth = await tester.runAsync(() => unverified(api));
    await tester.pumpWidget(app(const VerifyEmailScreen(), api, auth: auth));
    await tester.pump();
    await save(tester, '19_check_your_email');

    await tester.enterText(find.byType(TextField), '482913');
    FocusManager.instance.primaryFocus?.unfocus();
    await tester.tap(find.text('Confirm'));
    await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 50)));
    await tester.pump();
    await tester.pump(const Duration(milliseconds: 600)); // the error text fades in, the button ripple fades out
    await tester.pump(const Duration(milliseconds: 600));
    await save(tester, '20_check_your_email_wrong_code');
    await tester.pumpWidget(const SizedBox()); // stops the resend countdown timer
  });

  testWidgets('21 camera, front camera on', (tester) async {
    phone(tester);
    await tester.pumpWidget(app(const CaptureScreen(), fakeApi(verified: true)));
    for (var i = 0; i < 5; i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 20)));
      await tester.pump();
    }
    await save(tester, '21_camera_back_with_switch');
    await tester.tap(find.byTooltip('Switch to front camera'));
    for (var i = 0; i < 8; i++) {
      await tester.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 20)));
      await tester.pump();
    }
    await save(tester, '22_camera_front');
  });
}
