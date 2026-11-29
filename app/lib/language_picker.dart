import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import 'app_settings.dart';
import 'l10n.dart';
import 'theme.dart';

/// The language choices: follow the phone, or English, Bahasa Melayu or Chinese. Used in Settings and in the
/// sheet behind the language button on the welcome screen.
class LanguageOptions extends StatelessWidget {
  const LanguageOptions({super.key, this.onChosen});
  final VoidCallback? onChosen;

  @override
  Widget build(BuildContext context) {
    final settings = context.watch<AppSettings>();
    final p = context.palette;
    Widget option(String? lang, String label) {
      final selected = settings.language == lang;
      return Semantics(
        selected: selected,
        button: true,
        child: InkWell(
          borderRadius: BorderRadius.circular(8),
          onTap: () {
            settings.setLanguage(lang);
            onChosen?.call();
          },
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4, vertical: 13),
            child: Row(children: [
              Expanded(
                child: Text(label,
                    style: TextStyle(
                        fontSize: 16, fontWeight: selected ? FontWeight.w500 : FontWeight.w400, color: p.ink)),
              ),
              if (selected) Icon(Icons.check_rounded, size: 20, color: p.accent),
            ]),
          ),
        ),
      );
    }

    return Material(
      type: MaterialType.transparency, // so the tap ripple shows on top of a Panel
      child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
        option(null, context.s.matchPhone),
        // Each language is written in itself, so someone who cannot read the current one can still find theirs.
        for (final l in S.languages) option(l, S.names[l]!),
      ]),
    );
  }
}

Future<void> showLanguagePicker(BuildContext context) => showModalBottomSheet<void>(
      context: context,
      showDragHandle: true,
      builder: (sheet) => SafeArea(
        child: Padding(
          padding: const EdgeInsets.fromLTRB(20, 0, 20, 16),
          child: Column(mainAxisSize: MainAxisSize.min, crossAxisAlignment: CrossAxisAlignment.stretch, children: [
            Text(sheet.s.language, style: Theme.of(sheet).textTheme.titleLarge),
            const SizedBox(height: 6),
            LanguageOptions(onChosen: () => Navigator.pop(sheet)),
          ]),
        ),
      ),
    );

/// A small outlined pill with the current language ("EN", "BM", "中文") that opens the language sheet.
class LanguageButton extends StatelessWidget {
  const LanguageButton({super.key});

  static const _short = {'en': 'EN', 'ms': 'BM', 'zh': '中文'};

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final s = context.s;
    final r = BorderRadius.circular(20);
    return Semantics(
      button: true,
      label: s.languageButton(S.names[s.lang]!),
      excludeSemantics: true,
      child: Material(
        type: MaterialType.transparency,
        child: Ink(
          height: 40,
          decoration: BoxDecoration(borderRadius: r, border: Border.all(color: p.border), gradient: p.cardGradient),
          child: InkWell(
            borderRadius: r,
            onTap: () => showLanguagePicker(context),
            child: Padding(
              padding: const EdgeInsets.symmetric(horizontal: 14),
              child: Row(mainAxisSize: MainAxisSize.min, children: [
                Icon(Icons.translate_rounded, size: 17, color: p.ink),
                const SizedBox(width: 8),
                Text(_short[s.lang]!, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w500, color: p.ink)),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}
