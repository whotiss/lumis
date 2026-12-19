import 'dart:ui' as ui;

import 'package:flutter/material.dart';

import 'theme.dart';

/// Version 1.2: a light take on Apple's "liquid glass" for buttons (after liquidglass.onemorethink.dev).
/// Flutter can't bend the page behind a button the way the web shaders do, so the glass is drawn with what
/// Flutter has: a blur of what is behind it (clear glass only), a sheen on the top half, a rim that is bright
/// at the top and fades towards the bottom, and a soft shadow. Shapes, sizes and colors stay as in v1.1.
class GlassSurface extends StatelessWidget {
  const GlassSurface({super.key, required this.child, required this.radius, this.tinted = false, this.gradient});

  final Widget child;
  final double radius;

  /// Tinted glass keeps the button's own gradient (the primary button); clear glass lets the page show through.
  final bool tinted;
  final Gradient? gradient;

  @override
  Widget build(BuildContext context) {
    final p = context.palette;
    final r = BorderRadius.circular(radius);
    final fill = tinted
        ? null
        : (p.isDark ? Colors.white.withValues(alpha: 0.07) : Colors.white.withValues(alpha: 0.55));
    Widget body = DecoratedBox(
      decoration: BoxDecoration(color: fill, gradient: tinted ? gradient : null, borderRadius: r),
      child: CustomPaint(
        foregroundPainter: _GlassPainter(radius: radius, dark: p.isDark, tinted: tinted),
        child: child,
      ),
    );
    if (!tinted) {
      body = BackdropFilter(filter: ui.ImageFilter.blur(sigmaX: 14, sigmaY: 14), child: body);
    }
    return DecoratedBox(
      decoration: BoxDecoration(
        borderRadius: r,
        boxShadow: [
          BoxShadow(
            color: tinted
                ? (p.isDark ? p.buttonBottom : p.accent).withValues(alpha: 0.20)
                : Colors.black.withValues(alpha: p.isDark ? 0.25 : 0.07),
            blurRadius: 14,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: ClipRRect(borderRadius: r, child: body),
    );
  }
}

/// The sheen and the rim, painted over the button so they catch the light like the edge of a lens.
class _GlassPainter extends CustomPainter {
  _GlassPainter({required this.radius, required this.dark, required this.tinted});
  final double radius;
  final bool dark;
  final bool tinted;

  @override
  void paint(Canvas canvas, Size size) {
    final rect = Offset.zero & size;
    final rr = RRect.fromRectAndRadius(rect.deflate(0.5), Radius.circular(radius));
    final sheenTop = tinted ? 0.35 : (dark ? 0.14 : 0.65);
    final sheen = Paint()
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.center,
        colors: [Colors.white.withValues(alpha: sheenTop), Colors.white.withValues(alpha: 0)],
      ).createShader(rect);
    canvas.drawRRect(rr, sheen);
    if (tinted) {
      // Tinted glass is a little deeper at the bottom, like a drop of colored liquid.
      final depth = Paint()
        ..shader = LinearGradient(
          begin: Alignment.center,
          end: Alignment.bottomCenter,
          colors: [Colors.black.withValues(alpha: 0), Colors.black.withValues(alpha: 0.14)],
        ).createShader(rect);
      canvas.drawRRect(rr, depth);
    }
    final rimTop = tinted ? 0.90 : (dark ? 0.35 : 0.95);
    final rimBottom = tinted ? 0.08 : (dark ? 0.06 : 0.25);
    final rim = Paint()
      ..style = PaintingStyle.stroke
      ..strokeWidth = 1
      ..shader = LinearGradient(
        begin: Alignment.topCenter,
        end: Alignment.bottomCenter,
        colors: [Colors.white.withValues(alpha: rimTop), Colors.white.withValues(alpha: rimBottom)],
      ).createShader(rect);
    canvas.drawRRect(rr, rim);
    if (!tinted) {
      // A faint dark line under the rim so clear glass still has an edge on a pale page.
      final edge = Paint()
        ..style = PaintingStyle.stroke
        ..strokeWidth = 1
        ..color = (dark ? Colors.white : Colors.black).withValues(alpha: dark ? 0.10 : 0.08);
      canvas.drawRRect(RRect.fromRectAndRadius(rect.deflate(1.5), Radius.circular(radius - 1)), edge);
    }
  }

  @override
  bool shouldRepaint(_GlassPainter old) => old.dark != dark || old.tinted != tinted || old.radius != radius;
}
