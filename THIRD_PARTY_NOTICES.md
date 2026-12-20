# Third-party notices

This file records the third-party material currently present in the YAGODKA NEXT source tree. It is an inventory, not a replacement for the original license texts shipped with each dependency.

## Fast Messenger upstream source

- Project: [melod1n/fast-messenger](https://github.com/melod1n/fast-messenger)
- Pinned source revision: `f422b543f28ac8d11f693635dbd6545001eeb62e`
- License at the pinned revision: GNU General Public License v3.0 (GPL-3.0).
- The upstream `LICENSE` file is retained in the submodule. YAGODKA NEXT modifications to this source are distributed under the repository's GPL-3.0 terms, subject to the rights and notices of third-party components.

## VKUI

- Project: [VKCOM/VKUI](https://github.com/VKCOM/VKUI)
- License: MIT, according to the project's license file.
- Current use in YAGODKA NEXT: design and interaction reference only. No VKUI React source files are copied or bundled by the native Android Compose component layer.
- If VKUI source code is copied or adapted in a future change, preserve the applicable copyright and MIT license notice and update this inventory.

## VKUI design assets

- Design resources: [VKUI design resources](https://vk.com/vkui)
- Attribution terms must be checked for each specific asset/library before importing it. Do not assume every Figma resource has identical terms.
- No VKUI Figma asset is declared as bundled by this notice. If an asset under CC BY 4.0 is added, record its exact title, creator, source URL, license URL, and any modifications here, and provide the required attribution.

## VK Android SDKs

The VK Android SDK and VK ID Android SDK are not declared here as bundled components merely because the application communicates with VK services. When either SDK is added as a dependency or its source/assets are incorporated, record the exact artifact/revision and preserve its license and notices from that release.

## Maintenance rule

Before adding third-party code, libraries, fonts, icons, illustrations, or design assets:
1. inspect the license at the exact version/revision being used;
2. preserve the original license and copyright notices;
3. add the component and its source/version/license to this file;
4. keep assets under their own license where their terms differ from the application code.

YAGODKA NEXT is an independent project and is not an official VK application or affiliated with VK.
