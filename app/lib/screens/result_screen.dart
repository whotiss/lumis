import 'dart:typed_data';

import 'package:flutter/material.dart';
import 'package:printing/printing.dart';
import 'package:provider/provider.dart';

import '../api.dart';
import '../l10n.dart';
import '../models.dart';
import '../report_pdf.dart';
import '../sparkle.dart';
import '../theme.dart';
import '../widgets.dart';
import 'clinics_screen.dart';

/// The result: condition, confidence as a three-step star scale with the server's sentence, the explanation, and
/// the screening-aid statement shown alongside rather than buried (FR3, FR4, FR5, FR9). Every sentence about the
/// result comes from the server (NFR8).
class ResultScreen extends StatefulWidget {
  const ResultScreen({super.key, required this.screening, this.photo, this.fromHistory = false, this.onDelete});
  final Screening screening;

  /// The photo just taken. From history, the stored photo is loaded instead (if the person kept photos).
  final Uint8List? photo;
  final bool fromHistory;
  final Future<void> Function()? onDelete;

  @override
  State<ResultScreen> createState() => _ResultScreenState();
}

class _ResultScreenState extends State<ResultScreen> {
  late final Future<Uint8List?> _photo;
  bool _sharing = false;

  @override
  void initState() {
    super.initState();
    _photo = widget.photo != null
        ? Future.value(widget.photo)
        : widget.screening.imageAvailable
            ? _loadStored()
            : Future.value(null);
  }

  Future<Uint8List?> _loadStored() async {
    try {
      return await context.read<Api>().screeningImage(widget.screening.id);
    } on ApiException {
      return null; // the result still shows, just without the photo
    }
  }

  Future<void> _share() async {
    setState(() => _sharing = true);
    final api = context.read<Api>();
    try {
      ModelInfo? model;
      try {
        model = await api.modelInfo();
      } on ApiException {
        model = null; // the PDF says the test results were not available
      }
      // The doctor's PDF is always in English (it is written for a clinician, and its wording was checked in
      // English), so in Malay or Chinese the same screening is fetched again in English for it.
      final english =
          api.language == 'en' ? widget.screening : await api.screening(widget.screening.id, lang: 'en');
      final bytes = await buildDoctorReport(s: english, photo: await _photo, model: model);
      await Printing.sharePdf(bytes: bytes, filename: 'lumis-screening-${widget.screening.id}.pdf');
    } catch (_) {
      if (mounted) showMessage(context, context.s.pdfFailed);
    } finally {
      if (mounted) setState(() => _sharing = false);
    }
  }

  Future<void> _delete() async {
    final tr = context.s;
    final ok = await confirm(context, title: tr.deleteScreeningQ, body: tr.deleteScreeningBody, action: tr.delete);
    if (!ok) return;
    try {
      await widget.onDelete!();
      if (mounted) Navigator.pop(context);
    } on ApiException catch (e) {
      if (mounted) showMessage(context, e.message);
    }
  }

  void _clinics() => Navigator.push(context, MaterialPageRoute(builder: (_) => const ClinicsScreen()));

  @override
  Widget build(BuildContext context) {
    final s = widget.screening;
    final tr = context.s;
    final p = context.palette;
    final t = Theme.of(context).textTheme;
    final e = s.explanation;
    final (name, otherNames) = s.nameParts;
    const gap = SizedBox(height: 14);
    final when = tr.dateTime(s.createdAt);
    return Scaffold(
      appBar: lumisAppBar(context, label: widget.fromHistory ? when : tr.yourResult, actions: [
        if (widget.onDelete != null)
          SquareIconButton(icon: Icons.delete_outline_rounded, tooltip: tr.deleteScreening, onPressed: _delete),
      ]),
      body: ListView(
        padding: const EdgeInsets.fromLTRB(20, 6, 20, 28),
        children: [
          if (s.photoNote != null) ...[
            _PhotoNoteBanner(s.photoNote!),
            gap,
          ],
          Row(children: [
            FutureBuilder<Uint8List?>(
              future: _photo,
              builder: (context, snap) => snap.data == null
                  ? const SizedBox.shrink()
                  : Padding(
                      padding: const EdgeInsets.only(right: 14),
                      child: Semantics(
                        image: true,
                        label: tr.yourPhoto,
                        child: Container(
                          width: 76,
                          height: 76,
                          decoration: BoxDecoration(
                            borderRadius: BorderRadius.circular(8),
                            border: Border.all(color: p.border),
                            image: DecorationImage(image: MemoryImage(snap.data!), fit: BoxFit.cover),
                          ),
                        ),
                      ),
                    ),
            ),
            Expanded(
              child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
                SectionLabel(s.conditionName == null ? tr.result : tr.possibleMatch),
                const SizedBox(height: 4),
                Text(name, style: t.headlineSmall),
                if (otherNames != null)
                  Text(otherNames, style: TextStyle(fontSize: 13, fontWeight: FontWeight.w300, color: p.faint)),
              ]),
            ),
          ]),
          gap,
          Panel(
            padding: const EdgeInsets.all(16),
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              SectionLabel(tr.howSure),
              const SizedBox(height: 12),
              ConfidenceScale(band: s.band, label: s.bandLabel),
              const SizedBox(height: 12),
              Text(s.headline, style: t.bodyMedium?.copyWith(color: p.nebulaText)),
            ]),
          ),
          gap,
          DisclaimerBanner(s.disclaimer),
          gap,
          Panel(
            raised: true,
            child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
              SectionLabel(tr.whatSuggests),
              const SizedBox(height: 10),
              Text(s.advice, style: t.bodyLarge),
              const SizedBox(height: 14),
              if (s.showClinics) ...[
                LumisButton(
                    label: tr.findDermatologistNear, icon: Icons.place_outlined, onPressed: _clinics, height: 50),
                const SizedBox(height: 10),
              ],
              LumisButton.secondary(
                label: tr.sharePdf,
                icon: Icons.ios_share_rounded,
                busy: _sharing,
                onPressed: _share,
              ),
              if (!tr.isEnglish) ...[
                const SizedBox(height: 6),
                Text(tr.pdfEnglish, textAlign: TextAlign.center, style: t.bodySmall),
              ],
            ]),
          ),
          if (e?.inYourPhoto != null) ...[
            gap,
            _InYourPhoto(e!.inYourPhoto!),
          ],
          if (e != null) ...[
            gap,
            Panel(
              padding: EdgeInsets.zero,
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                if (e.whatItIs.isNotEmpty) _Part(tr.about, e.whatItIs),
                _Part(tr.commonSigns, e.commonSigns),
                _Part(tr.whatYouCanDo, e.whatToDo, last: true),
              ]),
            ),
          ],
          if (s.symptomDetails != null && !s.symptomDetails!.isEmpty) ...[
            gap,
            _Answers(s.symptomDetails!),
          ],
          if (!s.showClinics) ...[
            gap,
            LumisButton.secondary(label: tr.findDermatologist, icon: Icons.place_outlined, onPressed: _clinics),
          ],
          const SizedBox(height: 18),
          Text(
            '${tr.screenedWith(when, s.modelVersion)}'
            '${e?.inYourPhoto != null ? ' ${tr.writtenByClaude}' : ''}',
            style: t.bodySmall,
            textAlign: TextAlign.center,
          ),
          if (!widget.fromHistory) ...[
            const SizedBox(height: 16),
            LumisButton.secondary(label: tr.done, onPressed: () => Navigator.pop(context)),
          ],
        ],
      ),
    );
  }
}

/// "No clear skin change detected": the photo check saw skin but no clear change, so the result may not apply.
/// Shown first, in the same quiet style as the disclaimer; the result below it is unchanged.
class _PhotoNoteBanner extends StatelessWidget {
  const _PhotoNoteBanner(this.note);
  final PhotoNote note;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    return Panel(
      tone: PanelTone.nebula,
      padding: const EdgeInsets.all(16),
      child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
        const Padding(padding: EdgeInsets.only(top: 1), child: Sparkle(size: 22, style: SparkleStyle.outline)),
        const SizedBox(width: 12),
        Expanded(
          child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(note.headline,
                style: TextStyle(fontSize: 15, fontWeight: FontWeight.w500, height: 1.35, color: p.nebulaText)),
            const SizedBox(height: 4),
            Text(note.text, style: TextStyle(fontSize: 14, fontWeight: FontWeight.w300, height: 1.5, color: p.nebulaText)),
          ]),
        ),
      ]),
    );
  }
}

/// Claude's description. The last sentence (how well the photo fits the condition) is fixed text from the server,
/// shown in the accent color.
class _InYourPhoto extends StatelessWidget {
  const _InYourPhoto(this.text);
  final String text;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final t = Theme.of(context).textTheme;
    final cut = text.trimRight().lastIndexOf(RegExp(r'[.!?]\s+(?=\S)'));
    final (seen, fit) = cut > 0 ? (text.substring(0, cut + 1), text.substring(cut + 1).trim()) : (text, null);
    return InfoCard(
      title: context.s.inYourPhoto,
      trailing: Text(context.s.describedByClaude, style: TextStyle(fontSize: 11, color: p.faint)),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        Text(seen, style: t.bodyMedium),
        if (fit != null) ...[
          const SizedBox(height: 8),
          Text(fit, style: t.bodyMedium?.copyWith(fontWeight: FontWeight.w400, color: p.accent)),
        ],
      ]),
    );
  }
}

class _Part extends StatelessWidget {
  const _Part(this.title, this.text, {this.last = false});
  final String title;
  final String text;
  final bool last;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    return Container(
      padding: const EdgeInsets.all(18),
      decoration: BoxDecoration(border: last ? null : Border(bottom: BorderSide(color: p.divider))),
      child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
        SectionLabel(title),
        const SizedBox(height: 8),
        Text(text, style: Theme.of(context).textTheme.bodyMedium),
      ]),
    );
  }
}

class _Answers extends StatelessWidget {
  const _Answers(this.d);
  final SymptomDetails d;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final s = context.s;
    String yn(bool? v) => v == null ? s.notAnswered : (v ? s.yes : s.no);
    // Three equal columns, each centered, with a gap so a long answer ("Less than a week") wraps instead of
    // running into the next one (2026-12-03, iPhone).
    Widget item(String q, String a) => Expanded(
          child: Padding(
            padding: const EdgeInsets.symmetric(horizontal: 4),
            child: Column(children: [
              Text(q, style: TextStyle(fontSize: 12, color: p.faint), textAlign: TextAlign.center),
              const SizedBox(height: 4),
              Text(a,
                  style: TextStyle(fontSize: 14, fontWeight: FontWeight.w500, height: 1.3, color: p.ink),
                  textAlign: TextAlign.center),
            ]),
          ),
        );
    return Panel(
      child: Column(children: [
        SectionLabel(s.yourAnswers),
        const SizedBox(height: 12),
        Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          item(s.answerHowLong, s.duration(d.duration)),
          item(s.answerItchy, yn(d.itchy)),
          item(s.answerChanging, yn(d.changing)),
        ]),
      ]),
    );
  }
}
