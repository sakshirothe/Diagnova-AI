---
name: "Diagnova AI"
description: "A clean, authoritative healthcare AI design system pairing deep clinical navy, medical teal, and soft sky-blue accents on crisp white surfaces."
---

## Overview

Diagnova AI is built for **Diagnova AI – AI-Powered Multi-Disease Risk Assessment Platform**. The visual language balances clinical credibility with modern software clarity: generous whitespace, structured data hierarchy, and calm, trustworthy color cues that never feel alarmist.

- **Style:** Corporate / Modern healthcare technology — crisp white elevated cards, subtle tonal separation, rounded geometry, and restrained ambient shadows.
- **Audience:** Clinicians, medical researchers, university evaluators, and patients exploring experimental AI risk assessments for Chronic Kidney Disease (CKD), Type 2 Diabetes, and Cardiovascular Disease.
- **Theme Polarity:** Light mode only, anchored by crisp white cards over a soft cool-slate canvas.

## Colors

The palette pairs **Clinical Navy** for primary navigation, headings, and key actions with **Medical Teal** for secondary clinical highlights and **Soft Blue** for informational containers and subtle data accents. Semantic status colors (`success`, `warning`, `error`) are reserved strictly for risk levels (Low, Moderate, High), validation states, and model metrics.

- **Primary (Clinical Navy):** Anchors brand authority, primary CTAs, and active navigation states.
- **Secondary (Medical Teal):** Highlights clinical biomarkers, active assessment steps, and positive model indicators.
- **Soft Blue:** Provides calm informational surfaces, subtle icon backdrops, and chart series accents.
- **Status Roles:** `success` (Low risk), `warning` (Moderate risk), and `error` (High risk) must always be paired with text labels and icons, never color alone.

```yaml
colors:
  soft-blue: "#0284C7"
  on-soft-blue: "#131313"
  soft-blue-container: "#E0F2FE"
  on-soft-blue-container: "#0C4A6E"
  success: "#047857"
  on-success: "#FFFFFF"
  success-container: "#D1FAE5"
  on-success-container: "#064E3B"
  warning: "#B45309"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  light:
    primary: "#001428"
    on-primary: "#FFFFFF"
    primary-container: "#0F2942"
    on-primary-container: "#D1E4FF"
    secondary: "#006A61"
    on-secondary: "#FFFFFF"
    secondary-container: "#B3FFF3"
    on-secondary-container: "#003732"
    tertiary: "#004B73"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#CCE5FF"
    on-tertiary-container: "#001D31"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F5F7FA"
    on-background: "#1B1C1E"
    surface: "#F5F7FA"
    surface-dim: "#DBD9DC"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F0F4F8"
    surface-container: "#E9EEF4"
    surface-container-high: "#E1E7EF"
    surface-container-highest: "#D8DFE9"
    on-surface: "#1B1C1E"
    surface-variant: "#E0E2EA"
    on-surface-variant: "#43474D"
    outline: "#74777E"
    outline-variant: "#C3C6CE"
    inverse-surface: "#0F2942"
    inverse-on-surface: "#F2F0F3"
    inverse-primary: "#B0C9E8"
    shadow: "#0F2942"
    scrim: "#000000"
```

## Typography

A three-role Google Fonts system balances geometric precision with clinical legibility: **Mulish** for display and section headlines, **Instrument Sans** for body copy, form labels, and navigation, and **Spline Sans Mono** for clinical biomarker values, probabilities, and model metrics. All numeric metrics, percentages, and table figures use `tabular-nums`.

```yaml
typography:
  display-lg:
    fontFamily: "Mulish"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-lg-mobile:
    fontFamily: "Mulish"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Mulish"
    fontSize: 24px
    fontWeight: 700
    lineHeight: 32px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Mulish"
    fontSize: 20px
    fontWeight: 700
    lineHeight: 28px
    letterSpacing: -0.15px
  headline-sm:
    fontFamily: "Mulish"
    fontSize: 16px
    fontWeight: 700
    lineHeight: 24px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Instrument Sans"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 20px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Instrument Sans"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.25px
  label-sm:
    fontFamily: "Instrument Sans"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 14px
    letterSpacing: 0.4px
  mono-md:
    fontFamily: "Spline Sans Mono"
    fontSize: 14px
    fontWeight: 500
    lineHeight: 20px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Spline Sans Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

Desktop screens use a persistent left navigation sidebar (`256px` wide) paired with a fluid main content area constrained to `1280px` max-width on a 12-column grid. On tablet and mobile viewports, the sidebar collapses behind a top header menu toggle and multi-column grids stack cleanly into single-column flows. An `8px` base grid (with `4px` micro-steps) governs all padding and gaps.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

Hierarchy relies primarily on **tonal surface contrast** (`surface` canvas `#F5F7FA` beneath `surface-container-lowest` `#FFFFFF` cards) reinforced by crisp `1px` `outline-variant` borders (`#C3C6CE` at low visual weight) and subtle, navy-tinted ambient shadows (`shadow-sm` / `shadow-md`) on interactive cards and elevated panels. Avoid heavy drop shadows or glassmorphism blurs.

## Shapes

Rounded, approachable clinical geometry softens dense medical data. Cards and panels use `16px` (`lg`), form inputs and buttons use `10px` (`md`), and status badges use full pill radii (`full`).

```yaml
rounded:
  sm: 6px
  DEFAULT: 10px
  md: 12px
  lg: 16px
  xl: 20px
  full: 9999px
```

## Motion & Micro-interaction

Transitions are crisp, purposeful, and restrained. Interactive controls respond immediately; drawers and result panels enter with smooth deceleration. Nothing loops or pulses decoratively.

```yaml
motion:
  state-change:
    duration: 150ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 240ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 160ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tone:** Clinical, clear, empathetic, and transparent. Never alarmist, never salesy, and never presenting experimental AI predictions as confirmed medical diagnoses.
- **Capitalisation:** Sentence case for headings, form labels, and table headers; Title Case for disease names (Chronic Kidney Disease, Type 2 Diabetes, Cardiovascular Disease) and navigation items.
- **Action Labels:** Specific verb phrases (`Start CKD Assessment`, `Run Risk Prediction`, `View Model Metrics`), never generic `Submit` or `OK`.
- **Numbers & Units:** Always include clinical units (`mg/dL`, `mmHg`, `g/dL`, `kg/m²`) and format probabilities to one decimal place (e.g., `18.4%`) with `tabular-nums`.
- **Disclaimer:** Every screen surfaces the experimental research disclaimer clearly in the footer or dedicated banner without obscuring primary workflows.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Typography** → `@components/typography.html` — `typography-display`, `typography-body`, `typography-label`
