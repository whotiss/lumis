// Renders every screen the website's 3D phone shows, straight from the app's own code, in one language and theme.
// Step 2 of 3 (see site/tools/app_screens/README.md). Not part of `flutter test`; run with
// site/tools/app_screens/render.sh, which starts one worker per language, theme and part.
// SHOTS holds fixtures.json and the photos from step 1. Output: SHOTS/<lang>_<theme>/*.png and screens.json, which
// records where every button is, so the phone's tap areas always match the picture.
// ignore_for_file: depend_on_referenced_packages, invalid_use_of_visible_for_testing_member
import 'dart:async';
import 'dart:convert';
import 'dart:io';
import 'dart:typed_data';
import 'dart:ui' as ui;

import 'package:camera_platform_interface/camera_platform_interface.dart';
import 'package:flutter/material.dart';
import 'package:flutter/rendering.dart';
import 'package:flutter/services.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_map/flutter_map.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:geolocator_platform_interface/geolocator_platform_interface.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:image_picker_platform_interface/image_picker_platform_interface.dart';
import 'package:lumis/api.dart';
import 'package:lumis/app_settings.dart';
import 'package:lumis/auth_state.dart';
import 'package:lumis/l10n.dart';
import 'package:lumis/models.dart';
import 'package:lumis/report_pdf.dart';
import 'package:lumis/robot_check.dart';
import 'package:lumis/screens/capture_screen.dart';
import 'package:lumis/screens/clinics_screen.dart';
import 'package:lumis/screens/conditions_screen.dart';
import 'package:lumis/screens/consent_screen.dart';
import 'package:lumis/screens/history_screen.dart';
import 'package:lumis/screens/home_screen.dart';
import 'package:lumis/screens/login_screen.dart';
import 'package:lumis/screens/processing_screen.dart';
import 'package:lumis/screens/questions_screen.dart';
import 'package:lumis/screens/register_screen.dart';
import 'package:lumis/screens/result_screen.dart';
import 'package:lumis/screens/settings_screen.dart';
import 'package:lumis/screens/start_screen.dart';
import 'package:lumis/screens/verify_email_screen.dart';
import 'package:lumis/screens/welcome_screen.dart';
import 'package:lumis/sparkle.dart';
import 'package:lumis/theme.dart';
import 'package:lumis/widgets.dart';
import 'package:provider/provider.dart';

const dpr = 3.0, width = 1186.0, height = 2559.0, statusBar = 118.0, homeBar = 60.0;
final shots = Platform.environment['SHOTS']!;
String lang = 'en', part = '1';
bool dark = true;
final s = S(lang);
final out = Directory('$shots/${lang}_${dark ? 'dark' : 'light'}');
final data = jsonDecode(File('$shots/fixtures.json').readAsStringSync()) as Map<String, dynamic>;
final fx = data[lang] as Map<String, dynamic>;
final photos = {for (final k in ['A', 'B', 'none']) k: File('$shots/photo_$k.jpg').readAsBytesSync()};

final manifest = <String, dynamic>{'screens': <String, dynamic>{}, 'patches': <String, dynamic>{}};
final _shot = GlobalKey();

// ------------------------------------------------------------------ the app's surroundings, replaced for the pictures
List<String> history = []; // newest first, from A and B
late Map<String, dynamic> me;
Completer<void>? upload; // holds the photo back while "Analyzing" is on screen

http.Response json(Object? body, [int status = 200]) =>
    http.Response.bytes(utf8.encode(jsonEncode(body)), status, headers: {'content-type': 'application/json'});

Map<String, dynamic> screening(String key, [Map<String, dynamic>? answers]) =>
    {...fx['screening_$key'] as Map<String, dynamic>, 'symptom_details': answers};

Api api() => Api(client: MockClient((r) async {
      final p = r.url.path;
      if (p == '/me/consent') {
        me = {...me, ...jsonDecode(r.body) as Map<String, dynamic>};
        return json(me);
      }
      if (p == '/me') return json(me);
      if (p == '/auth/options') return json({'captcha': true, 'email_verification': true});
      if (p == '/consent') return json(fx['consent']);
      if (p == '/conditions') return json(fx['conditions']);
      if (p == '/clinics') return json(fx['clinics']);
      if (p == '/clinics/nearby') return json(fx['nearby']);
      if (p == '/model') return json(fx['model']);
      if (p == '/screenings' && r.method == 'GET') return json([for (final k in history) screening(k)]);
      if (p == '/screenings') await upload!.future;
      if (p.endsWith('/image')) {
        return http.Response.bytes(photos[p.contains('/1/') ? 'A' : 'B']!, 200);
      }
      return json({'detail': 'Not Found'}, 404);
    }))
  ..language = lang
  ..token = 'tok';

class FakeCameras extends CameraPlatform {
  var _next = 0;
  final front = <int, bool>{};
  @override
  Future<List<CameraDescription>> availableCameras() async => const [
        CameraDescription(name: 'back', lensDirection: CameraLensDirection.back, sensorOrientation: 90),
        CameraDescription(name: 'front', lensDirection: CameraLensDirection.front, sensorOrientation: 270),
      ];
  int _make(CameraDescription d) {
    front[++_next] = d.name == 'front';
    return _next;
  }

  @override
  Future<int> createCameraWithSettings(CameraDescription d, MediaSettings? s) async => _make(d);
  @override
  Future<int> createCamera(CameraDescription d, ResolutionPreset? r, {bool enableAudio = false}) async => _make(d);
  @override
  Stream<CameraInitializedEvent> onCameraInitialized(int id) =>
      Stream.value(CameraInitializedEvent(id, 1920, 1080, ExposureMode.auto, true, FocusMode.auto, true));
  @override
  Stream<CameraErrorEvent> onCameraError(int id) => StreamController<CameraErrorEvent>().stream;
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
  Stream<CameraImageData> onStreamedFrameAvailable(int id, {CameraImageStreamOptions? options}) => const Stream.empty();
  @override
  Future<void> dispose(int id) async {}
  @override
  Future<void> stopVideoCapturing(int id) async {}
  @override
  Future<XFile> takePicture(int id) async => XFile('$shots/photo_${front[id]! ? 'none' : 'A'}.jpg');

  /// The back camera is pointed at sample photo A; the front camera sees no skin.
  @override
  Widget buildPreview(int id) => Image.memory(photos[front[id]! ? 'none' : 'A']!, fit: BoxFit.cover, gaplessPlayback: true);
}

class FakeGallery extends ImagePickerPlatform {
  String next = 'A';
  @override
  Future<XFile?> getImageFromSource({required ImageSource source, ImagePickerOptions options = const ImagePickerOptions()}) async =>
      XFile.fromData(photos[next]!, name: 'p.jpg');
}

class FakePlace extends GeolocatorPlatform {
  @override
  Future<bool> isLocationServiceEnabled() async => true;
  @override
  Future<LocationPermission> checkPermission() async => LocationPermission.whileInUse;
  @override
  Future<Position?> getLastKnownPosition({bool forceLocationManager = false}) async => Position(
      longitude: 101.6035, latitude: 3.0672, timestamp: DateTime.now(), accuracy: 20, altitude: 0, altitudeAccuracy: 0,
      heading: 0, headingAccuracy: 0, speed: 0, speedAccuracy: 0); // Sunway University
}

Future<void> loadFonts() async {
  Future<void> family(String name, List<String> files) async {
    final loader = FontLoader(name);
    for (final f in files) {
      loader.addFont(Future.value(ByteData.sublistView(File(f).readAsBytesSync())));
    }
    await loader.load();
  }

  await family('Jost', [for (final w in [300, 400, 500]) 'assets/fonts/Jost-$w.ttf']);
  await family('Inter', [for (final w in [300, 400, 500, 600]) 'assets/fonts/Inter-$w.ttf']);
  await family('MaterialIcons', ['${Platform.environment['FLUTTER_ROOT']}/bin/cache/artifacts/material_fonts/materialicons-regular.otf']);
  await family('CJK', ['C:/Windows/Fonts/msyhl.ttc', 'C:/Windows/Fonts/msyh.ttc']);
}

// ------------------------------------------------------------------ taking the pictures
late WidgetTester t;
late AppSettings settings;
late AuthState auth;
late Api theApi;

ThemeData theme() {
  final base = lumisTheme(dark ? Brightness.dark : Brightness.light);
  // A phone finds Chinese letters in its own fonts; a test has to be told where they are.
  const cjk = ['CJK'];
  TextStyle? f(TextStyle? s) => s?.copyWith(fontFamilyFallback: cjk);
  ButtonStyle? button(ButtonStyle? s) => s?.copyWith(textStyle: WidgetStatePropertyAll(f(s.textStyle?.resolve({}))));
  return base.copyWith(
    textTheme: base.textTheme.apply(fontFamilyFallback: cjk),
    appBarTheme: base.appBarTheme.copyWith(titleTextStyle: f(base.appBarTheme.titleTextStyle ?? base.textTheme.titleLarge)),
    filledButtonTheme: FilledButtonThemeData(style: button(base.filledButtonTheme.style)),
    outlinedButtonTheme: OutlinedButtonThemeData(style: button(base.outlinedButtonTheme.style)),
    textButtonTheme: TextButtonThemeData(style: button(base.textButtonTheme.style)),
    segmentedButtonTheme: base.segmentedButtonTheme.copyWith(style: button(base.segmentedButtonTheme.style)),
    chipTheme: base.chipTheme.copyWith(labelStyle: f(base.chipTheme.labelStyle)),
    dialogTheme: base.dialogTheme.copyWith(
        titleTextStyle: f(base.dialogTheme.titleTextStyle), contentTextStyle: f(base.dialogTheme.contentTextStyle)),
    inputDecorationTheme: base.inputDecorationTheme.copyWith(
        labelStyle: f(base.inputDecorationTheme.labelStyle), helperStyle: f(base.inputDecorationTheme.helperStyle ?? base.textTheme.bodySmall)),
  );
}

/// [under] is a page below this one, so the screen has its back button.
Future<void> open(Widget screen, {bool back = true}) async {
  t.view.physicalSize = const Size(width, height);
  await t.pumpWidget(const SizedBox());
  final nav = GlobalKey<NavigatorState>();
  await t.pumpWidget(RepaintBoundary(
    key: _shot,
    child: MultiProvider(
      providers: [
        Provider<Api>.value(value: theApi),
        ChangeNotifierProvider.value(value: settings),
        ChangeNotifierProvider.value(value: auth),
      ],
      child: MaterialApp(
        navigatorKey: nav,
        debugShowCheckedModeBanner: false,
        theme: theme(),
        locale: Locale(lang),
        supportedLocales: [for (final l in S.languages) Locale(l)],
        localizationsDelegates: GlobalMaterialLocalizations.delegates,
        home: back ? const Scaffold() : screen,
      ),
    ),
  ));
  if (back) unawaited(nav.currentState!.push(PageRouteBuilder(pageBuilder: (_, _, _) => screen, transitionDuration: Duration.zero)));
  await settle();
}

Future<void> settle([int rounds = 6, int ms = 90]) async {
  for (var i = 0; i < rounds; i++) {
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 12)));
    await t.pump(Duration(milliseconds: ms));
  }
}

List<int> px(Rect r) => [r.left, r.top, r.width, r.height].map((v) => (v * dpr).round()).toList();
Rect rectOf(Finder f) => t.getRect(f.first);

Future<void> write(String name, Rect r) async {
  await t.runAsync(() async {
    final layer = (_shot.currentContext!.findRenderObject()! as RenderRepaintBoundary).debugLayer! as OffsetLayer;
    final image = await layer.toImage(r, pixelRatio: dpr);
    final png = await image.toByteData(format: ui.ImageByteFormat.png);
    File('${out.path}/$name.png').writeAsBytesSync(png!.buffer.asUint8List());
    image.dispose();
  });
}

/// The whole page, however long: the view is made as tall as the page needs, so the phone can scroll the picture.
Future<Map<String, dynamic>> shoot(String name, Map<String, Finder> taps, {double max = 9000, Map<String, dynamic> more = const {}}) async {
  var tall = height;
  for (var i = 0; i < 5; i++) {
    var extra = 0.0;
    for (final e in find.byType(Scrollable).evaluate()) {
      final pos = ((e as StatefulElement).state as ScrollableState).position;
      if (pos.axis == Axis.vertical && pos.hasContentDimensions && pos.maxScrollExtent > extra) extra = pos.maxScrollExtent;
    }
    if (extra <= 0.5 || tall >= max) break;
    tall = (tall + extra * dpr).ceilToDouble().clamp(height, max);
    t.view.physicalSize = Size(width, tall);
    await settle(3);
  }
  final bar = find.byType(AppBar);
  final screen = <String, dynamic>{
    'h': tall.round(),
    'bar': bar.evaluate().isEmpty ? 0 : (rectOf(bar).bottom * dpr).round(),
    'taps': [
      for (final e in taps.entries)
        for (final r in [for (var i = 0; i < e.value.evaluate().length; i++) t.getRect(e.value.at(i))])
          if (r.top * dpr < tall) [...px(r), e.key],
      if (find.byTooltip(s.back).evaluate().isNotEmpty) [...px(rectOf(find.byTooltip(s.back)).inflate(6)), 'back'],
    ],
    ...more,
  };
  final stars = find.byWidgetPredicate((w) => w is Sparkle && w.animate);
  if (stars.evaluate().isNotEmpty) screen['star'] = px(rectOf(stars));
  await write(name, Rect.fromLTWH(0, 0, width / dpr, tall / dpr));
  return manifest['screens'][name] = screen;
}

/// One piece of a screen in another state (a switch turned off, a chosen answer).
Future<Rect> patch(String name, Finder f, {Map<String, Finder> taps = const {}}) async {
  final r = rectOf(f);
  await write(name, r);
  manifest['patches'][name] = {
    'at': px(r),
    if (taps.isNotEmpty) 'taps': [for (final e in taps.entries) [...px(rectOf(e.value).shift(-r.topLeft)), e.key]],
  };
  return r;
}

Future<void> tap(Finder f) async {
  await t.tap(f.first, warnIfMissed: false);
  await settle(5, 160);
}

Finder button(String label) => find.widgetWithText(LumisButton, label);
Finder panel(String text) => find.ancestor(of: find.text(text), matching: find.byType(Panel)).first;
Finder link(String text) => find.ancestor(of: find.text(text), matching: find.byType(InkWell)).first;

void render(String language, String theme, String which) {
  lang = language;
  dark = theme == 'dark';
  part = which;
  TestWidgetsFlutterBinding.ensureInitialized();
  final cameras = FakeCameras(), gallery = FakeGallery();

  setUpAll(() async {
    HttpOverrides.global = null; // the clinic map loads its real OpenStreetMap tiles
    final cache = Directory('$shots/cache_${lang}_${dark}_$part')..createSync(recursive: true);
    TestDefaultBinaryMessengerBinding.instance.defaultBinaryMessenger.setMockMethodCallHandler(
        const MethodChannel('plugins.flutter.io/path_provider'), (_) async => cache.path);
    out.createSync(recursive: true);
    await loadFonts();
    CameraPlatform.instance = cameras;
    ImagePickerPlatform.instance = gallery;
    GeolocatorPlatform.instance = FakePlace();
  });

  Future<void> start(WidgetTester tester) async {
    t = tester;
    t.view.devicePixelRatio = dpr;
    t.view.physicalSize = const Size(width, height);
    t.view.padding = const FakeViewPadding(top: statusBar, bottom: homeBar);
    t.view.viewPadding = const FakeViewPadding(top: statusBar, bottom: homeBar);
    addTearDown(t.view.reset);
    me = {...fx['me'] as Map<String, dynamic>, 'email_verified': true};
    history = [];
    theApi = api();
    settings = AppSettings()
      ..themeMode = dark ? ThemeMode.dark : ThemeMode.light
      ..language = lang;
    FlutterSecureStorage.setMockInitialValues({'lumis_token': 'tok'});
    auth = AuthState(theApi);
    await t.runAsync(auth.start);
  }

  tearDownAll(() => File('${out.path}/screens_$part.json').writeAsStringSync(jsonEncode(manifest)));

  testWidgets('sign-up', (tester) async {
    await start(tester);
    await open(const WelcomeScreen(), back: false);
    await shoot('welcome', {'consent': button(s.getStarted), 'login': button(s.haveAccount), 'sheet:language': find.byType(InkWell).first});
    await tap(find.byIcon(Icons.translate_rounded));
    await patch('sheet_language', find.byType(BottomSheet), taps: {
      'lang:auto': find.text(s.matchPhone), for (final l in S.languages) 'lang:$l': find.text(S.names[l]!),
    });

    await open(const LoginScreen());
    await t.enterText(find.byType(TextFormField).at(0), me['email'] as String);
    await t.enterText(find.byType(TextFormField).at(1), 'correct horse');
    FocusManager.instance.primaryFocus?.unfocus();
    await settle();
    await shoot('login', {'home': button(s.logIn)});

    await open(const ConsentScreen(mode: ConsentMode.register));
    final items = (fx['consent']['items'] as List).cast<Map<String, dynamic>>();
    final go = button(s.continueLabel);
    await shoot('consent', {
      for (var i = 0; i < items.length; i++) 'tick:$i': find.byType(CheckboxListTile).at(i), 'agree': go,
    }, max: 16000, more: {'required': [for (var i = 0; i < items.length; i++) if (items[i]['required'] as bool) i]});
    for (var i = 0; i < items.length; i++) {
      await tap(find.byType(CheckboxListTile).at(i));
    }
    for (var i = 0; i < items.length; i++) {
      await patch('consent_tick$i', find.byType(CheckboxListTile).at(i));
    }
    await patch('consent_go', go);

    await open(const ConsentScreen(mode: ConsentMode.view));
    await shoot('consent_view', {}, max: 16000);

    final widget = MemoryImage(File('$shots/turnstile_${dark ? 'dark' : 'light'}.png').readAsBytesSync());
    RobotCheck.debugView = (_) => Align(alignment: Alignment.centerLeft, child: Image(image: widget, height: 51));
    await open(RegisterScreen(consentVersion: fx['consent']['version'] as String, consentStorage: true, consentLocation: true));
    await t.enterText(find.byType(TextFormField).at(0), me['email'] as String);
    await t.enterText(find.byType(TextFormField).at(1), 'correct horse');
    FocusManager.instance.primaryFocus?.unfocus();
    await settle();
    await shoot('create_account', {'check_email': button(s.createAccount)});
    RobotCheck.debugView = null;

    await open(const VerifyEmailScreen(), back: false);
    await t.enterText(find.byType(TextField), '482913');
    FocusManager.instance.primaryFocus?.unfocus();
    await settle();
    await shoot('check_email', {'home': button(s.confirmEmail)});
    await t.pumpWidget(const SizedBox());
  }, skip: !_part('1'));

  testWidgets('home, camera and questions', (tester) async {
    await start(tester);
    for (final (name, items) in [('home', <String>[]), ('home_A', ['A']), ('home_B', ['B'])]) {
      history = items;
      await open(const HomeScreen(), back: false);
      await shoot(name, {
        'start': button(s.startScreening), 'clinics': panel(s.dermatologists), 'history': panel(s.history),
        'conditions': panel(s.aboutConditions), 'settings': find.byTooltip(s.settings),
        'theme:toggle': find.byTooltip(dark ? s.switchToLight : s.switchToDark),
        if (items.isNotEmpty) 'last': find.ancestor(of: find.byIcon(Icons.chevron_right_rounded), matching: find.byType(Panel)).first,
      });
    }
    await open(const StartScreen());
    await shoot('start', {'camera': panel(s.somethingVisible), 'nothing_visible': panel(s.nothingVisible)});
    await tap(find.text(s.nothingVisible));
    await shoot('nothing_visible', {'clinics': button(s.findDermatologist), 'camera': button(s.seeSomethingAfterAll), 'home': find.text(s.backToHome)});

    final close = {'back': find.byTooltip(s.close)};
    await open(const CaptureScreen());
    await settle(10);
    await shoot('camera', {
      ...close, 'gallery': find.byTooltip(s.fromGallery), 'camera_front': find.byTooltip(s.useFrontCamera),
      'shoot:A': find.byWidgetPredicate((w) => w is Semantics && w.properties.label == s.takePhotoButton),
    });
    await tap(find.byTooltip(s.useFrontCamera));
    await settle(8);
    await shoot('camera_front', {
      ...close, 'gallery': find.byTooltip(s.fromGallery), 'camera': find.byTooltip(s.useBackCamera),
      'shoot:none': find.byWidgetPredicate((w) => w is Semantics && w.properties.label == s.takePhotoButton),
    });
    await tap(find.byTooltip(s.useBackCamera));
    for (final (k, camera) in [('A', false), ('B', false), ('none', false), ('A', true), ('none', true)]) {
      gallery.next = k;
      await open(const CaptureScreen());
      await settle(4);
      if (camera) {
        if (k == 'none') await tap(find.byTooltip(s.useFrontCamera));
        await tap(find.byWidgetPredicate((w) => w is Semantics && w.properties.label == s.takePhotoButton));
        await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 1500))); // the app's own crop
        await settle();
      } else {
        await tap(find.byTooltip(s.fromGallery));
        await settle(8);
      }
      expect(find.text(camera ? s.reviewCamera : s.reviewGallery), findsOneWidget);
      await shoot('review_$k${camera ? '_cam' : ''}', {...close, 'camera': button(s.retake), 'use': button(s.usePhoto)});
    }

    await open(QuestionsScreen(photo: photos['A']!));
    final chips = <String, List<Finder>>{
      'q0': [for (final k in SymptomDetails.durationLabels.keys) find.widgetWithText(ChoiceChip, s.duration(k))],
      'q1': [find.widgetWithText(ChoiceChip, s.yes).at(0), find.widgetWithText(ChoiceChip, s.no).at(0)],
      'q2': [find.widgetWithText(ChoiceChip, s.yes).at(1), find.widgetWithText(ChoiceChip, s.no).at(1)],
    };
    await shoot('questions', {
      for (final e in chips.entries) for (var i = 0; i < e.value.length; i++) '${e.key}:$i': e.value[i],
      'skip': find.text(s.skip), 'check': button(s.checkMyPhoto),
    });
    for (final e in chips.entries) {
      for (var i = 0; i < e.value.length; i++) {
        await tap(e.value[i]);
        await patch('${e.key}_$i', find.ancestor(of: e.value[i], matching: find.byType(Panel)).first);
      }
    }

    // Analyzing: one picture per step; the phone draws the moving ring and line itself, at the app's own pace.
    upload = Completer<void>();
    await open(ProcessingScreen(photo: photos['A']!, details: const SymptomDetails()), back: false);
    final ring = find.byWidgetPredicate((w) => w is CustomPaint && w.painter.runtimeType.toString() == '_RingPainter');
    Map<String, dynamic> lines() => {'ring': px(rectOf(ring)), 'line': px(rectOf(find.byType(LinearProgressIndicator)))};
    await shoot('analyzing_1', {}, more: lines());
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 3200)));
    await t.pump();
    await shoot('analyzing_2', {}, more: lines());
    upload!.complete();
    await settle();
    await t.pumpWidget(const SizedBox());

    await open(PhotoProblemScreen(problem: PhotoProblem.fromJson(fx['problem'] as Map<String, dynamic>)));
    await shoot('problem', {'camera': button(s.takeAnother), 'home': button(s.backToHome)});
  }, skip: !_part('2'));

  testWidgets('results and history', (tester) async {
    await start(tester);
    Screening of(String k, [Map<String, dynamic>? a]) => Screening.fromJson(screening(k, a));
    for (final k in ['A', 'B']) {
      final buttons = {
        'pdf_$k': button(s.sharePdf),
        'clinics': find.byWidgetPredicate((w) => w is LumisButton && (w.label == s.findDermatologist || w.label == s.findDermatologistNear)),
      };
      await open(ResultScreen(screening: of(k), photo: photos[k]));
      await shoot('result_$k', {...buttons, 'home': button(s.done)});
      await open(ResultScreen(screening: of(k), fromHistory: true, onDelete: () async {}));
      await shoot('result_${k}_h', {...buttons, 'dialog:delete_$k': find.byTooltip(s.deleteScreening)});
      if (k == 'A') {
        await tap(find.byTooltip(s.deleteScreening));
        await patch('dialog_delete', find.descendant(of: find.byType(AlertDialog), matching: find.byType(Material)).first,
            taps: {'close': find.text(s.cancel), 'yes': find.widgetWithText(FilledButton, s.delete)});
      }
      // The answers given before the check appear as one more card; the phone slots it in with the answers chosen.
      await open(ResultScreen(screening: of(k, {'itchy': true, 'duration': '1_to_4_weeks'}), photo: photos[k]));
      await shoot('tmp', {});
      manifest['screens'].remove('tmp');
      manifest['screens']['result_$k']['answersAt'] = px(rectOf(panel(s.yourAnswers.toUpperCase())))[1];
      manifest['screens']['result_${k}_h']['answersAt'] = px(rectOf(panel(s.yourAnswers.toUpperCase())))[1];
    }
    Finder card() => panel(s.yourAnswers.toUpperCase());
    Finder column(String q) => find.ancestor(of: find.text(q), matching: find.byType(Expanded)).first;
    final keys = [null, ...SymptomDetails.durationLabels.keys];
    for (var i = 0; i < keys.length; i++) {
      await open(ResultScreen(screening: of('A', {'duration': ?keys[i], if (i == 0) 'itchy': true}), photo: photos['A']));
      await shoot('tmp', {});
      manifest['screens'].remove('tmp');
      if (i > 0) {
        await patch('answers_$i', card());
        continue;
      }
      await patch('answers_0', card());
    }
    for (final (i, v) in [(0, true), (1, false)]) {
      await open(ResultScreen(screening: of('A', {'itchy': v, 'changing': v}), photo: photos['A']));
      await shoot('tmp', {});
      manifest['screens'].remove('tmp');
      final top = rectOf(card()).topLeft;
      for (final (n, q) in [(1, s.answerItchy), (2, s.answerChanging)]) {
        final r = await patch('answer_q${n}_$i', column(q));
        manifest['patches']['answer_q${n}_$i']['at'] = px(r.shift(-top));
      }
      if (i == 0) { // the same two columns with nothing chosen
        await open(ResultScreen(screening: of('A', {'duration': '1_to_4_weeks'}), photo: photos['A']));
        await shoot('tmp', {});
        manifest['screens'].remove('tmp');
        final base = rectOf(card()).topLeft;
        final r = await patch('answer_q1_none', column(s.answerItchy));
        manifest['patches']['answer_q1_none']['at'] = px(r.shift(-base));
      }
    }
    for (final (name, items) in [('', <String>[]), ('_A', ['A']), ('_B', ['B']), ('_AB', ['A', 'B']), ('_BA', ['B', 'A'])]) {
      history = items;
      await open(const HistoryScreen());
      final tiles = find.byType(Panel);
      await shoot('history$name', {for (var i = 0; i < items.length; i++) 'result_${items[i]}_h': tiles.at(i)});
    }
    if (lang == 'en') {
      for (final k in ['A', 'B']) {
        final model = ModelInfo.fromJson(fx['model'] as Map<String, dynamic>);
        final bytes = await t.runAsync(() => buildDoctorReport(s: of(k), photo: photos[k], model: model));
        File('$shots/report_$k.pdf').writeAsBytesSync(bytes!);
      }
    }
  }, skip: !_part('3'));

  testWidgets('clinics, conditions and settings', (tester) async {
    await start(tester);
    await open(const ConditionsScreen());
    final items = (fx['conditions'] as List).cast<Map<String, dynamic>>();
    await shoot('conditions', {for (final c in items) 'condition_${c['id']}': panel(c['name'] as String)});
    for (final c in items) {
      await open(ConditionDetailScreen(condition: Condition.fromJson(c)));
      await shoot('condition_${c['id']}', {});
    }

    await open(const SettingsScreen());
    final segments = find.byType(SegmentedButton<ThemeMode>), languages = panel(S.names['en']!);
    final switches = find.byType(Switch);
    await shoot('settings', {
      'theme:light': find.text(s.light), 'theme:dark': find.text(s.dark), 'theme:auto': find.text(s.matchPhone).first,
      'lang:auto': link(s.matchPhone), for (final l in S.languages) 'lang:$l': link(S.names[l]!),
      'switch:photos': switches.at(0), 'switch:location': switches.at(1), 'consent_view': link(s.readConsent),
      'logout': link(s.logOut), 'dialog:delete_account': link(s.deleteAccount),
    });
    final chosen = settings.themeMode;
    for (final m in ThemeMode.values) {
      settings.themeMode = m;
      settings.notifyListeners();
      await settle(4, 160);
      await patch('theme_${m == ThemeMode.system ? 'auto' : m.name}', segments);
    }
    settings.themeMode = chosen;
    settings.language = null;
    settings.notifyListeners();
    await settle(4, 160);
    await patch('lang_auto', languages);
    settings.language = lang;
    settings.notifyListeners();
    await tap(switches.at(0));
    await tap(switches.at(1));
    await patch('switch_photos', switches.at(0));
    await patch('switch_location', switches.at(1));
    await tap(link(s.deleteAccount));
    await patch('dialog_delete_account', find.descendant(of: find.byType(AlertDialog), matching: find.byType(Material)).first,
        taps: {'close': find.text(s.cancel), 'yes': find.byType(FilledButton)});

    // Location is off now: the A to Z list, and the question the app asks before it uses the location.
    await open(const ClinicsScreen());
    await settle(8, 400);
    Map<String, Finder> cards() => {
          'out:call': find.widgetWithText(InkWell, s.callLabel), 'out:maps': find.widgetWithText(InkWell, s.directions),
          'out:web': find.widgetWithText(InkWell, s.website), 'map': find.widgetWithText(InkWell, s.fullMap),
        };
    await waitForMap();
    await shoot('clinics_az', {...cards(), 'dialog:location': button(s.sortByDistance)}, max: 7000);
    t.view.physicalSize = const Size(width, height);
    await settle(3);
    await tap(button(s.sortByDistance));
    await patch('dialog_location', find.descendant(of: find.byType(AlertDialog), matching: find.byType(Material)).first,
        taps: {'close': find.text(s.cancel), 'yes': find.byType(FilledButton)});

    me = {...me, 'consent_location': true, 'consent_storage': true};
    await t.runAsync(auth.refresh);
    await open(const ClinicsScreen());
    await settle(8, 400);
    final kinds = [s.all, s.government, s.privateHospitals, s.skinClinics, s.university];
    for (var i = 0; i < kinds.length; i++) {
      t.view.physicalSize = const Size(width, height);
      await settle(3);
      if (i > 0) await tap(find.widgetWithText(ChoiceChip, kinds[i]));
      await waitForMap();
      await shoot(i == 0 ? 'clinics' : 'clinics_$i', {
        ...cards(), for (var j = 0; j < kinds.length; j++) 'clinics${j == 0 ? '' : '_$j'}': find.widgetWithText(ChoiceChip, kinds[j]),
      }, max: 8000);
      if (i == 0) {
        t.view.physicalSize = const Size(width, height);
        await settle(3);
        await tap(find.widgetWithText(InkWell, s.fullMap));
        await waitForMap();
        await shoot('map', {});
        await tap(find.byTooltip(s.back));
      }
    }
  }, skip: !_part('4'));
}

bool _part(String n) => part == n;

/// Until the map's pictures are in (they come from OpenStreetMap), at most 8 seconds.
Future<void> waitForMap() async {
  for (var i = 0; i < 40; i++) {
    await t.runAsync(() => Future<void>.delayed(const Duration(milliseconds: 200)));
    await t.pump(const Duration(milliseconds: 200));
    final tiles = find.descendant(of: find.byType(TileLayer), matching: find.byType(RawImage)).evaluate();
    if (i > 2 && tiles.isNotEmpty && tiles.every((e) => (e.widget as RawImage).image != null)) break;
  }
  await settle(4, 200);
}
