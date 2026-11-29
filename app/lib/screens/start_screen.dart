import 'package:flutter/material.dart';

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
      appBar: lumisAppBar(context, title: _nothingVisible ? 'Nothing visible' : 'What are you checking?'),
      body: AnimatedSwitcher(
        duration: const Duration(milliseconds: 220),
        child: _nothingVisible ? _cannotCheck(context) : _choose(context),
      ),
    );
  }

  Widget _choose(BuildContext context) {
    final p = context.palette;
    return ListView(
      key: const ValueKey('choose'),
      padding: const EdgeInsets.fromLTRB(20, 4, 20, 28),
      children: [
        Text(
          'Lumis checks a photo of a rash, spot, patch or bump you can see. It answers one question: which of five '
          'conditions does it look most like?',
          style: TextStyle(fontSize: 14, fontWeight: FontWeight.w300, height: 1.5, color: p.muted),
        ),
        const SizedBox(height: 18),
        _Choice(
          icon: Icons.center_focus_strong_outlined,
          title: 'A rash, spot, patch or bump I can see',
          subtitle: 'Take a close-up photo of it next.',
          highlighted: true,
          onTap: _camera,
        ),
        const SizedBox(height: 10),
        _Choice(
          icon: Icons.visibility_off_outlined,
          title: 'Nothing visible',
          subtitle: 'For example itching, pain, or I just want to check.',
          onTap: () => setState(() => _nothingVisible = true),
        ),
      ],
    );
  }

  Widget _cannotCheck(BuildContext context) {
    final p = context.palette;
    final t = Theme.of(context).textTheme;
    return ListView(
      key: const ValueKey('cannot'),
      padding: const EdgeInsets.fromLTRB(20, 4, 20, 28),
      children: [
        const Align(alignment: Alignment.centerLeft, child: Sparkle(size: 48, style: SparkleStyle.outline)),
        const SizedBox(height: 16),
        Text('Lumis can only check skin changes you can see', style: t.headlineSmall),
        const SizedBox(height: 10),
        Text(
          'Lumis always picks the closest of five conditions, even for normal skin. So it cannot tell you that your '
          'skin is healthy. It also cannot check itching or pain.',
          style: t.bodyLarge?.copyWith(color: p.body),
        ),
        const SizedBox(height: 14),
        Panel(
          tone: PanelTone.nebula,
          padding: const EdgeInsets.all(16),
          child: Text(
            'If something bothers you, like itching that will not go away, pain, or a lump you can feel, see a doctor.',
            style: TextStyle(fontSize: 15, height: 1.5, color: p.nebulaText),
          ),
        ),
        const SizedBox(height: 10),
        Text('If a spot or rash appears later, come back and check it with Lumis.', style: t.bodyMedium),
        const SizedBox(height: 24),
        LumisButton(
          label: 'Find a dermatologist',
          icon: Icons.place_outlined,
          onPressed: () =>
              Navigator.pushReplacement(context, MaterialPageRoute(builder: (_) => const ClinicsScreen())),
        ),
        const SizedBox(height: 10),
        LumisButton.secondary(label: 'I can see something after all', onPressed: _camera),
        const SizedBox(height: 6),
        TextButton(onPressed: () => Navigator.pop(context), child: const Text('Back to home')),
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
