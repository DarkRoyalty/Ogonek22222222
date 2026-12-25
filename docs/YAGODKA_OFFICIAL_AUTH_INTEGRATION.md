# Authentication scope — superseded decision

This document's earlier proposal to integrate the VK ID SDK into YAGODKA is superseded by the product decision recorded in `docs/YAGODKA_HOST_EXTENSION_ARCHITECTURE.md`.

## Current decision

YAGODKA is a modification layer over the original VK APK, not a replacement VK client.

- Keep the original VK authentication UI and implementation.
- Keep original account switching, session persistence, refresh and logout behavior.
- Do not add a separate VK ID SDK authorization flow.
- Do not add a Fast Messenger password grant or credential exchange.
- Do not extract, export, transform or bridge host cookies/tokens.
- YAGODKA-owned screens must use the authenticated host context only through a narrow integration boundary validated against the exact APK build.

A rebuilt derivative APK has a YAGODKA-controlled signature, not VK's private signing identity. Authentication, deep links, push and app-to-app integrations may be affected by repackaging and must be tested on a device. No signature spoofing or authentication bypass is part of this project.

See the current architecture and implementation stages:
`docs/YAGODKA_HOST_EXTENSION_ARCHITECTURE.md`.
