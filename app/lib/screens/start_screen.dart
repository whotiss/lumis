import 'package:flutter/material.dart';

import '../l10n.dart';
import '../sparkle.dart';
import '../theme.dart';
import '../widgets.dart';
import 'capture_screen.dart';
import 'clinics_screen.dart';

/// "What are you checking?", asked before the camera opens (2026-11-30).
///
/// The model has no "normal skin" class, so a photo of normal skin still gets one of the five conditions.
/// Notebooks 22 and 23 found no check of the photo safe enough to stop or flag normal skin (it also caught some real
/// conditions, mostly mild eczema). So the person says what they are checking: with nothing visible, Lumis does not
/// screen and says why. This is the person's own answer, not a prediction, so it needs no accuracy test.
class StartScreen extends StatefulWidget {
  const StartScreen({super.key});

  @override
  State<StartScreen> createState() => _StartScreenState();
}

class _StartScreenState extends State<StartScreen> {
  bool _nothingVisible = false;

  void _camera() =>
      Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const CaptureScreen()));

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: lumisAppBar(context, title: _nothingVisible ? context.s.nothingVisible : context.s.whatChecking),
      body: AnimatedSwitcher(
        duration: const Duration(milliseconds: 220),
        child: _nothingVisible ? _cannotCheck(context) : _choose(context),
      ),
    );
  }

  Widget _choose(BuildContext context) {
    final p = context.palette;
    final s = context.s;
    return ListView(
      key: const ValueKey('choose'),
      padding: const EdgeInsets.fromLTRB(20, 4, 20, 28),
      children: [
        Text(
          s.startIntro,
          style: TextStyle(fontSize: 14, fontWeight: FontWeight.w300, height: 1.5, color: p.muted),
        ),
        const SizedBox(height: 18),
        _Choice(
          icon: Icons.center_focus_strong_outlined,
          title: s.somethingVisible,
          subtitle: s.somethingVisibleSub,
          highlighted: true,
          onTap: _camera,
        ),
        const SizedBox(height: 10),
        _Choice(
          icon: Icons.visibility_off_outlined,
          title: s.nothingVisible,
          subtitle: s.nothingVisibleSub,
          onTap: () => setState(() => _nothingVisible = true),
        ),
      ],
    );
  }

  Widget _cannotCheck(BuildContext context) {
    final p = context.palette;
    final s = context.s;
    final t = Theme.of(context).textTheme;
    // Centered, like the home screen (2026-11-30).
    return ListView(
      key: const ValueKey('cannot'),
      padding: const EdgeInsets.fromLTRB(24, 12, 24, 28),
      children: [
        const Center(child: Sparkle(size: 52, style: SparkleStyle.outline)),
        const SizedBox(height: 18),
        Text(s.onlyVisible, style: t.headlineSmall, textAlign: TextAlign.center),
        const SizedBox(height: 10),
        Text(
          s.onlyVisibleBody,
          textAlign: TextAlign.center,
          style: t.bodyLarge?.copyWith(color: p.body),
        ),
        const SizedBox(height: 14),
        Panel(
          tone: PanelTone.nebula,
          padding: const EdgeInsets.all(16),
          child: Text(
            s.onlyVisibleDoctor,
            textAlign: TextAlign.center,
            style: TextStyle(fontSize: 15, height: 1.5, color: p.nebulaText),
          ),
        ),
        const SizedBox(height: 10),
        Text(s.comeBackLater, style: t.bodyMedium, textAlign: TextAlign.center),
        const SizedBox(height: 24),
        LumisButton(
          label: s.findDermatologist,
          icon: Icons.place_outlined,
          onPressed: () =>
              Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const ClinicsScreen())),
        ),
        const SizedBox(height: 10),
        LumisButton.secondary(label: s.seeSomethingAfterAll, onPressed: _camera),
        const SizedBox(height: 6),
        TextButton(onPressed: () => Navigator.pop(context), child: Text(s.backToHome)),
      ],
    );
  }
}

class _Choice extends StatelessWidget {
  const _Choice({
    required this.icon,
    required this.title,
    required this.subtitle,
    required this.onTap,
    this.highlighted = false,
  });
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  final bool highlighted;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    return Semantics(
      button: true,
      child: Panel(
        tone: highlighted ? PanelTone.nebula : PanelTone.paper,
        padding: const EdgeInsets.all(18),
        onTap: onTap,
        child: Row(children: [
          Icon(icon, size: 24, color: p.accent),
          const SizedBox(width: 14),
          Expanded(
            child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Text(title, style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 2),
              Text(subtitle, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, color: p.muted)),
            ]),
          ),
          Icon(Icons.chevron_right_rounded, color: p.starOutline),
        ]),
      ),
    );
  }
}
