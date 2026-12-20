# YAGODKA NEXT 2.0 — Design System

## Purpose

Create one native Jetpack Compose design language for every YAGODKA NEXT screen. VKUI is a reference for component anatomy, interaction states, hierarchy and accessibility—not a runtime dependency and not a source of React code copied into Android.

## Visual identity

- Base: near-black plum surfaces.
- Primary accent: violet.
- Secondary highlight: soft lavender.
- Tertiary highlight: strawberry pink, used sparingly.
- Text: high-contrast warm white with lavender secondary text.
- Surface hierarchy: background → surface → elevated/container surfaces.
- No pure-black-on-dark text, low-contrast labels or decorative gradients that reduce readability.

## Token source

The canonical Android token implementation is generated at:

`core/ui/src/main/kotlin/dev/meloda/fast/ui/theme/YagodkaDesignTokens.kt`

Token groups:
- `Colors`: background, surfaces, accents, text, outline and semantic status colors.
- `Spacing`: screen gutters, section gaps and cell padding.
- `Radius`: consistent component corner shapes.
- `Sizes`: icon, avatar, touch target and navigation dimensions.
- `Typography`: named text sizes.
- `Motion`: shared animation durations.

Do not add one-off values to new screens when a token already exists. If a new value is genuinely needed, add it here first.

## VKUI-to-Compose adaptation map

| VKUI reference | YAGODKA Compose role | Rules |
|---|---|---|
| Avatar | YagodkaAvatar | Standard sizes, image/fallback, online indicator |
| Cell | YagodkaCell | 48dp minimum touch target, title/subtitle/trailing content |
| Group | YagodkaSection | Section title, optional action, consistent vertical rhythm |
| Header / PanelHeader | YagodkaTopBar | Screen title and contextual actions |
| Tabs | YagodkaTabs | Clear selected state and scroll-safe labels |
| Button | YagodkaButton | Primary, secondary, quiet and destructive variants |
| Input | YagodkaTextField | Persistent label, clear focus/error/disabled states |
| Modal | YagodkaModal | Consistent dim layer, shape and dismissal behavior |
| ActionSheet | YagodkaActionSheet | Action hierarchy and destructive separation |
| Placeholder | YagodkaEmptyState | Icon/illustration, concise explanation, optional action |

## Component contract

Every shared component must:
1. Accept a `Modifier` and expose only meaningful customization.
2. Use design tokens rather than hard-coded palette values.
3. Support enabled/disabled and relevant pressed, focused, selected, loading or error states.
4. Preserve readable contrast and Android accessibility semantics.
5. Avoid embedding business logic or VK API calls in presentation components.

## Screen migration order

1. Messages list and conversation.
2. Profile.
3. Feed and communities.
4. Home and navigation.
5. Settings, media and remaining secondary screens.

Migrate one screen at a time; do not replace the existing architecture or mass-upgrade dependencies as part of the visual-system pass.

## Verification

- Verify token generation without invoking APK builds.
- Add static checks for required token groups and component contracts.
- Run the existing UI verifier and unit tests only when explicitly approved to start a verification workflow.
- Keep all work on `work/yagodka-ui-unification`; do not merge into `main` without explicit approval.
