import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../api.dart';
import '../app_settings.dart';
import '../l10n.dart';
import '../models.dart';
import '../sparkle.dart';
import '../theme.dart';
import '../widgets.dart';
import 'clinics_screen.dart';
import 'conditions_screen.dart';
import 'history_screen.dart';
import 'result_screen.dart';
import 'settings_screen.dart';
import 'start_screen.dart';

/// One prominent action (start a screening) and quiet access to everything else (CP1 section 3.4.2).
class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  Screening? _last;

  @override
  void initState() {
    super.initState();
    _loadLast();
  }

  Future<void> _loadLast() async {
    try {
      final items = await context.read<Api>().history();
      if (mounted) setState(() => _last = items.isEmpty ? null : items.first);
    } on ApiException {
      // the card is optional: leave it out if history can't load
    }
  }

  Future<void> _open(Widget screen) async {
    await Navigator.push(context, MaterialPageRoute(builder: (_) => screen));
    _loadLast(); // a new screening, or a deleted one, changes the "last screening" card
  }

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final t = Theme.of(context).textTheme;
    final brightness = Theme.of(context).brightness;
    final s = context.s;
    final last = _last;
    return Scaffold(
      body: SafeArea(
        child: ListView(
          padding: const EdgeInsets.fromLTRB(20, 18, 20, 24),
          children: [
            Row(children: [
              const LumisWordmark(),
              const Spacer(),
              SquareIconButton(
                icon: brightness == Brightness.dark ? Icons.light_mode_outlined : Icons.dark_mode_outlined,
                tooltip: brightness == Brightness.dark ? s.switchToLight : s.switchToDark,
                onPressed: () => context.read<AppSettings>().toggle(brightness),
              ),
              const SizedBox(width: 8),
              SquareIconButton(
                icon: Icons.tune_rounded,
                tooltip: s.settings,
                onPressed: () => _open(const SettingsScreen()),
              ),
            ]),
            const SizedBox(height: 22),
            // The logo sits centered above the text (2026-11-30: it was tucked into the top-right corner and
            // clipped, which looked off balance and hid most of its glow).
            Panel(
              raised: true,
              radius: 12,
              padding: const EdgeInsets.fromLTRB(22, 22, 22, 22),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                // The glow reaches about 0.9 × the star's size from its center, so the box leaves room for it.
                const SizedBox(height: 168, child: Center(child: Sparkle(size: 100, animate: true))),
                const SizedBox(height: 10),
                Center(child: SectionLabel(s.skinCheck)),
                const SizedBox(height: 10),
                Text(s.checkConcern, style: t.headlineLarge, textAlign: TextAlign.center),
                const SizedBox(height: 10),
                Text(s.homeIntro, style: t.bodyMedium?.copyWith(color: p.body), textAlign: TextAlign.center),
                const SizedBox(height: 22),
                LumisButton(
                  label: s.startScreening,
                  icon: Icons.photo_camera_outlined,
                  onPressed: () => _open(const StartScreen()), // "what are you checking?" first
                ),
              ]),
            ),
            if (last != null) ...[
              const SizedBox(height: 22),
              SectionLabel(s.lastScreening),
              const SizedBox(height: 10),
              Panel(
                padding: const EdgeInsets.all(16),
                onTap: () => _open(ResultScreen(screening: last, fromHistory: true)),
                child: Row(children: [
                  Sparkle(size: 30, style: sparkleFor(last.band)),
                  const SizedBox(width: 14),
                  Expanded(
                    child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                      Text(last.nameParts.$1, style: t.titleMedium),
                      // An inconclusive result already shows "Inconclusive" as its name, so just the date.
                      Text(last.conditionName == null ? s.shortDate(last.createdAt) : '${s.shortDate(last.createdAt)} · ${last.bandLabel}',
                          style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, color: p.muted)),
                    ]),
                  ),
                  Icon(Icons.chevron_right_rounded, color: p.starOutline),
                ]),
              ),
            ],
            const SizedBox(height: 14),
            Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
              Expanded(
                child: _Tile(
                  icon: Icons.place_outlined,
                  title: s.dermatologists,
                  subtitle: s.nearYou,
                  tone: PanelTone.nebula,
                  onTap: () => _open(const ClinicsScreen()),
                ),
              ),
              const SizedBox(width: 10),
              Expanded(
                child: _Tile(
                  icon: Icons.history_rounded,
                  title: s.history,
                  subtitle: s.pastResults,
                  onTap: () => _open(const HistoryScreen()),
                ),
              ),
            ]),
            const SizedBox(height: 10),
            Panel(
              padding: const EdgeInsets.all(16),
              onTap: () => _open(const ConditionsScreen()),
              child: Row(children: [
                Icon(Icons.menu_book_outlined, size: 20, color: p.accent),
                const SizedBox(width: 14),
                Expanded(
                  child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                    Text(s.aboutConditions, style: t.titleMedium),
                    Text(s.conditionList,
                        style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, color: p.muted)),
                  ]),
                ),
              ]),
            ),
            const SizedBox(height: 26),
            Text(
              s.homeFooter,
              textAlign: TextAlign.center,
              style: t.bodySmall,
            ),
          ],
        ),
      ),
    );
  }
}

class _Tile extends StatelessWidget {
  const _Tile({required this.icon, required this.title, required this.subtitle, required this.onTap, this.tone});
  final IconData icon;
  final String title;
  final String subtitle;
  final VoidCallback onTap;
  final PanelTone? tone;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    return Panel(
      tone: tone ?? PanelTone.paper,
      padding: const EdgeInsets.all(16),
      onTap: onTap,
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Icon(icon, size: 20, color: p.accent),
        const SizedBox(height: 26),
        Text(title, style: Theme.of(context).textTheme.titleMedium),
        Text(subtitle, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, color: p.muted)),
      ]),
    );
  }
}
