---
version: alpha
name: <Project name>
description: <One paragraph naming the visual identity in plain words: palette mood, type pairing, density, signature element. E.g. "Warm editorial: alabaster canvas, charcoal ink, deep forest accent; a high-contrast serif display over a clean geometric sans; hairline rules instead of boxes; generous whitespace.">
colors:
  bg: "#F7F5F0"
  surface: "#FFFFFF"
  ink: "#141413"
  muted: "#5E5D59"
  accent: "#1E3A2F"
  accent-hover: "#2B5242"
  on-accent: "#F7F5F0"
  border: "#DEDBD2"
  danger: "#B42318"
  success: "#067647"
colors-dark:
  bg: "#121211"
  surface: "#1C1C1A"
  ink: "#F2F0EA"
  muted: "#A8A69F"
  accent: "#8FBFA6"
  accent-hover: "#A9D3BC"
  on-accent: "#121211"
  border: "#34332F"
  danger: "#F97066"
  success: "#47CD89"
typography:
  display:
    fontFamily: "'Instrument Serif', 'Iowan Old Style', 'Palatino Linotype', Georgia, serif"
    fontSize: "clamp(3rem, 8vw, 7.5rem)"
    fontWeight: 400
    lineHeight: 0.98
    letterSpacing: -0.03em
  display-sm:
    fontFamily: "'Instrument Serif', 'Iowan Old Style', 'Palatino Linotype', Georgia, serif"
    fontSize: "clamp(2.5rem, 6vw, 5rem)"
    lineHeight: 1
  h2:
    fontFamily: "'Instrument Serif', 'Iowan Old Style', 'Palatino Linotype', Georgia, serif"
    fontSize: "clamp(1.75rem, 3vw, 2.5rem)"
    lineHeight: 1.1
  body:
    fontFamily: "'Plus Jakarta Sans', 'Segoe UI', system-ui, -apple-system, sans-serif"
    fontSize: 1.0625rem
    fontWeight: 400
    lineHeight: 1.6
  small:
    fontSize: 0.8125rem
  mono:
    fontFamily: "ui-monospace, 'SFMono-Regular', Consolas, monospace"
    letterSpacing: 0.08em
spacing:
  1: 0.25rem
  2: 0.5rem
  3: 0.75rem
  4: 1rem
  6: 1.5rem
  8: 2rem
  12: 3rem
  16: 4rem
  24: 6rem
rounded:
  sm: 4px
  md: 10px
  pill: 999px
layout:
  section-pad: "clamp(4rem, 10vw, 9rem)"
  content-max: 72rem
motion:
  ease-out: "cubic-bezier(0.16, 1, 0.3, 1)"
  fast: 150ms
  base: 300ms
  slow: 800ms
desktop:
  fontFamily: "'Segoe UI Variable', 'Segoe UI', 'SF Pro Text', 'Inter', sans-serif"
  fontSize: 14px
  radius: 8px
  space: 8px
components:
  button-primary:
    backgroundColor: "{colors.accent}"
    textColor: "{colors.on-accent}"
    rounded: "{rounded.pill}"
    padding: 12px 24px
    minHeight: 44px
  text-input:
    backgroundColor: "{colors.surface}"
    border: "1px solid {colors.border}"
    rounded: "{rounded.md}"
    focusRing: "2px solid {colors.accent}"
---

# DESIGN.md: <Project name>

> Visual source of truth for every agent. Tokens live in the frontmatter above. Code uses
> them only through generated files (`design_tokens.py` → `tokens.css` / `ui/tokens.py`).
> If a value is missing, add it here first, regenerate, then use it.

## Overview
<3-5 sentences: who it's for, the feeling, the one signature move that makes it recognisable.>

## Colors
- **Brand & accent:** `accent` for primary actions and key highlights only; `accent-hover` on hover/press.
- **Surface:** `bg` canvas, `surface` for cards/inputs/panels, `border` hairlines.
- **Text:** `ink` primary, `muted` secondary (still ≥ 4.5:1 on `bg`).
- **Semantic:** `danger`, `success` for states, never decoration.
- **Dark:** `colors-dark` mirrors every key; `design_tokens.py --lint` checks contrast in both.

## Typography
- **Families:** display <name> (character), body <name> (legibility), mono for metadata/labels.
- **Hierarchy:** display → display-sm → h2 → body → small. One `h1` per page.
- **Principles:** tight display leading, slight negative tracking, body 60-75 characters per line.
- **Font substitutes:** list the fallback each family degrades to, and how it changes the feel.

## Layout
- **Spacing system:** only the `spacing` scale; section rhythm from `layout.section-pad`.
- **Grid & container:** max `layout.content-max`; <columns, gutters, asymmetry rules>.
- **Whitespace philosophy:** <e.g. one idea per viewport>.

## Elevation & Depth
<Hairlines vs shadows; which surfaces lift; decorative depth (gradients, grain, parallax) if any.>

## Shapes
<Radius scale use: `rounded.sm` inputs/tags, `rounded.md` cards, `rounded.pill` buttons; image geometry.>

## Components
- **Buttons:** primary / secondary / ghost; states hover, active, focus-visible (2px ring, 3px offset), disabled.
- **Cards & containers · Inputs & forms · Navigation · Tags/chips · Signature component:** <one line each>.
- **States for every data view:** empty, loading (skeleton or spinner after 300 ms), error, success.

## Motion
Easing `motion.ease-out`; durations fast/base/slow; animate transform and opacity only;
everything inside `prefers-reduced-motion: no-preference`. <Signature motion, if any.>

## Desktop (Qt) mapping
Window `bg`, panels `surface`, `QPushButton[primary="true"]` = button-primary, inputs = text-input;
base style Fusion; `desktop.*` sets font, radius, spacing; dark palette from `colors-dark`.

## Imagery & Icons
<Photo/illustration style, aspect ratios, one icon set (e.g. Lucide) at 16/20/24 px with stroke width.>

## Do's and Don'ts
- Do: <…>
- Don't: <…> (default slate-and-purple gradients, three identical feature cards, stock shadows)

## Responsive Behavior
| Name | Width | Key changes |
|---|---|---|
| Mobile | < 768px | <nav collapses, display steps down, stacks> |
| Tablet | 768-1023px | <…> |
| Desktop | 1024-1439px | <…> |
| Wide | ≥ 1440px | <…> |
Touch targets ≥ 44 × 44 px. Images use `srcset`/`sizes` with art-directed crops where needed.

## Iteration Guide
1. Change one component at a time; reference tokens by name (`{colors.accent}`, `{rounded.pill}`).
2. After editing tokens: `python <skill>/scripts/design_tokens.py DESIGN.md --lint` then regenerate.
3. Add new variants as new entries; never hard-code a value in CSS/QSS.
