# YAGODKA NEXT — Design System

This document records the approved visual baseline for the app-wide interface refresh.

## Approved profile

- **Visual language:** Glass
- **Density:** Compact
- **Motion:** Smooth
- **Brand identity:** YAGODKA NEXT berry / plum palette

## Glass surfaces

- Use layered, translucent surfaces with restrained shadows and fine outlines.
- Keep berry and plum accents as the identity; glass is the surface language, not a replacement brand palette.
- Prefer readable contrast over stronger blur or transparency.
- Use the shared Material 3 color roles so cards, dialogs, toolbars, search controls, and settings remain coherent.
- Where a screen has a gradient or image behind a panel, the translucent surface should reveal that layer subtly.
- Do not use blur as a reason to reduce text contrast or obscure VK content.

## Compact density

- Compact is the default persisted interface scale: 0.95.
- Target screen insets: 14 dp horizontally and 12 dp vertically.
- Target section spacing: 12 dp.
- Target card content padding: 14 dp.
- Preserve touch targets and accessibility; compact spacing must not make controls difficult to tap.
- Keep the existing user controls for font size and interface scale.

## Smooth motion

- Smooth is the default combined slide-and-fade transition.
- Default transition duration: 320 ms.
- The existing animation master switch and style/speed controls remain available.
- When animations are disabled, navigation must respect that preference.

## Typography and icons

- Keep the existing bundled typefaces until the original approved font assets are available in the repository.
- Use a compact hierarchy: clear screen title, restrained section labels, readable body text, and strong action labels.
- Keep icon stroke/weight and corner language consistent across destinations.

## Shared component behavior

- Reuse the common Glass surface treatment for cards and grouped panels.
- Keep loading, empty, offline, error, and permission states visually consistent.
- Preserve all existing VK data sources and action handlers while changing presentation.
- Never replace unavailable account data with fabricated sample content.

## Rollout order

1. Shared palette, surface tokens, density defaults, and motion defaults.
2. Sign-in, Home, drawer, and Settings.
3. Profile, Friends, Feed, Communities, Search, and Notifications.
4. Conversations, message history, and composer.
5. Media Hub, Story Studio, Video Studio, Voice Studio, and photo editor.
6. Final consistency pass across dialogs, loading states, and accessibility.

This is the approved design baseline; it does not mean every destination has already completed its visual pass.
