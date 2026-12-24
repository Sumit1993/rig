---
name: frontend
description: Use for building, changing or reviewing any interface - web, mobile, React Native or Swift. Covers layout, look, motion, gestures, toasts, worst-case data, accessibility review and UI libraries. Routes to 28 guides.
---

# Frontend

Read the smallest matching guide below, and add another only when the task crosses subjects. Follow links inside a guide relative to its own folder. Where a guide names another skill (`/animate`, "use review-animations"), read `references/<that name>/guide.md`. A name the operator types, such as "prototype" or "break-ui", means that guide.

The repo's own design rules (a `DESIGN.md`, a design system, a project skill) win over every guide. For a full design, critique, audit or polish pass, load the separate `impeccable` skill.

## Build

- [Interface design](references/interface-design/guide.md) for app UI: tools, dashboards, settings, tables.
- [Frontend design](references/frontend-design/guide.md) for pages that need a look of their own: landing, marketing, portfolio.
- [Emil's design engineering](references/emil-design-eng/guide.md) for a component's interactions and polish.
- [Apple design](references/apple-design/guide.md) for gesture-driven UI, springs, materials and typography.
- [UI SDK](references/ui-sdk/guide.md) in a project that has `@ui-sdk/*` installed.
- [Pick a UI library](references/pick-ui-library/guide.md) before adding a dependency or hand-building a common control.
- [Sonner](references/ask-sonner/guide.md) for toasts built on it.
- [Prototype](references/prototype/guide.md) for several versions of one piece behind a picker.
- [Swift](references/write-swift/guide.md) for Swift code.

## Phones and touch

- [Mobile native](references/mobile-native/guide.md) for a web app on a phone.
- [Gestures](references/gestures/guide.md) for drag, swipe, sheets and hold on the web.
- [Animate in Expo](references/animate-expo/guide.md) for motion and gestures in React Native.

## Motion on the web

- [Animate](references/animate/guide.md) for one animation: whether, which tool, which curve.
- [Choreograph](references/choreograph/guide.md) for several parts that move together.
- [Animation performance](references/animation-performance/guide.md) for dropped frames, and before choosing a property to animate.
- [Motion for web pages](references/motion-web/guide.md) for motion-first sites, scroll scenes and light 3D.
- GSAP: [core](references/gsap-core/guide.md), [timelines](references/gsap-timeline/guide.md), [performance](references/gsap-performance/guide.md), where the project uses it.
- [Animation vocabulary](references/animation-vocabulary/guide.md) to name an effect someone describes.

## Review and upkeep

- [Break the UI](references/break-ui/guide.md) with worst-case data: long names, nothing, huge counts, other scripts.
- [Web interface guidelines](references/web-design-guidelines/guide.md) for accessibility and best practice.
- [Review animations](references/review-animations/guide.md) for the motion in a diff.
- [Improve animations](references/improve-animations/guide.md), [find where motion is missing](references/find-animation-opportunities/guide.md) and [remove what isn't needed](references/remove-animations/guide.md) for a whole app.
- [Learn taste](references/learn-taste/guide.md) to turn the operator's corrections into rules.
- [Emil's own map](references/ask-emil/guide.md) of the motion guides, when none of these lines fits.
