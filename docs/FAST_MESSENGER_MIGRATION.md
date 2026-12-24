# Fast Messenger source migration

The former `vendor/fast-messenger` directory has been dismantled.

- Reusable Android source modules now live in the first-party project layout: `core/`, `feature/`, and `build-logic/`.
- Upstream-only project metadata, standalone app wrapper, original README and license are retained under `third_party/fast-messenger/` for provenance and license compliance.
- This is a source-layout migration, not a claim that every module is already wired into the YAGODKA application. Gradle integration and package/namespace migration are separate steps and must be verified before removing the upstream metadata.
- Media-related modules and API models remain subject to the YAGODKA scope exclusions (no VK Music/Video product integration and no new VK API methods without approval).

The upstream source revision is recorded in `THIRD_PARTY_NOTICES.md`. Preserve GPL-3.0 and all third-party notices when adapting or modifying this code.
