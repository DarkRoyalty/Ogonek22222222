#!/usr/bin/env python3
"""Remove the VK Video catalog from the generated YAGODKA Media Hub."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaMediaHubScreen.kt"
source = path.read_text(encoding="utf-8")

def replace_once(old: str, new: str, label: str) -> None:
    global source
    count = source.count(old)
    if count == 0 and new in source:
        print(f"Skip {label}: already applied by an earlier generator.")
        return
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {count}")
    source = source.replace(old, new, 1)

def remove_block(pattern: str, label: str, following: str = "") -> None:
    global source
    updated, count = re.subn(pattern, following, source, count=1, flags=re.S)
    if count == 0:
        print(f"Skip {label}: already absent from generated source.")
        return
    if count != 1:
        raise RuntimeError(f"{label}: expected one block, found {count}")
    source = updated

for line in (
    "    var videos by remember { mutableStateOf<List<YagodkaMediaEntry>>(emptyList()) }\n",
    "    var videoError by remember { mutableStateOf<String?>(null) }\n",
    "    var videoOffset by remember { mutableIntStateOf(0) }\n",
    "    var videoTotal by remember { mutableIntStateOf(0) }\n",
    "    var videoLoadingMore by remember { mutableStateOf(false) }\n",
    '            videoError = "Не удалось определить аккаунт VK."\n',
    "        videos = emptyList()\n",
    "        videoOffset = 0\n",
    "        videoTotal = 0\n",
    "        videoError = null\n",
    "        videos = videoResult.getOrDefault(emptyList()).distinctBy { it.key }\n",
    "        videoOffset = videos.size\n",
    "        videoError = videoResult.exceptionOrNull()?.message\n",
):
    count = source.count(line)
    if count > 1:
        raise RuntimeError(f"Expected at most one video state anchor: {line.strip()}")
    if count == 1:
        source = source.replace(line, "", 1)

remove_block(r"        val videoResult = runCatching \{.*?\n        \}\n(?=        val documentResult)", "initial VK Video request")
remove_block(r"    fun loadMoreVideos\(\) \{.*?\n    \}\n(?=    fun loadMoreDocuments)", "VK Video pagination")

replace_once(
    "                Text(\"Фотографии, видео и инструменты творчества.\", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)",
    "                Text(\"Фотографии, документы и инструменты творчества.\", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)",
    "Media Hub subtitle",
)
replace_once(
    '                        Text("Видео · ${videos.size}", style = MaterialTheme.typography.labelMedium, color = MaterialTheme.colorScheme.secondary)\n',
    "",
    "VK Video counter",
)
replace_once(
    '            listOf("Фото", "Видео", "Музыка", "Документы").forEachIndexed { index, title ->',
    '            listOf("Фото", "Музыка", "Документы").forEachIndexed { index, title ->',
    "Media Hub tabs",
)
replace_once("            0, 1 -> {\n                val entries = if (selectedTab == 0) photos else videos", "            0 -> {\n                val entries = photos", "photo-only tab branch")
replace_once(
    '                                if (selectedTab == 0) "Фотографии пока не найдены" else "Видео пока не найдены",',
    '                                "Фотографии пока не найдены",',
    "photo empty state",
)
replace_once(
    '                                (if (selectedTab == 0) photoError else videoError)\n                                    ?: "Когда VK вернёт элементы, они появятся здесь.",',
    '                                photoError ?: "Когда VK вернёт элементы, они появятся здесь.",',
    "photo error state",
)
replace_once(
    '''                                    .clickable {
                                        if (selectedTab == 0) {
                                            entry.previewUrl?.let(onPhotoClicked)
                                        } else {
                                            Toast.makeText(context, "Внешний переход к видео отключён. VK Видео не входит в приложение.", Toast.LENGTH_SHORT).show()
                                        }
                                    },''',
    '''                                    .clickable {
                                        entry.previewUrl?.let(onPhotoClicked)
                                    },''',
    "photo click handler",
)
replace_once(
    '                                        Text(if (selectedTab == 0) "ФОТОГРАФИЯ" else "ВИДЕО", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)',
    '                                        Text("ФОТОГРАФИЯ", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelSmall)',
    "photo card label",
)
replace_once(
    '                                        Text(if (selectedTab == 0) "Открыть просмотр" else "Открыть видео VK", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)',
    '                                        Text("Открыть просмотр", color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)',
    "photo card action",
)
replace_once(
    "                        val canLoadMore = if (selectedTab == 0) photoOffset < photoTotal else videoOffset < videoTotal\n                        val isLoadingMore = if (selectedTab == 0) photoLoadingMore else videoLoadingMore",
    "                        val canLoadMore = photoOffset < photoTotal\n                        val isLoadingMore = photoLoadingMore",
    "photo pagination state",
)
replace_once(
    "                                    onClick = { if (selectedTab == 0) loadMorePhotos() else loadMoreVideos() },",
    "                                    onClick = { loadMorePhotos() },",
    "photo pagination action",
)
replace_once(
    "                        val pageError = if (selectedTab == 0) photoError else videoError",
    "                        val pageError = photoError",
    "photo pagination error",
)
replace_once(
    '            2 -> MediaUnavailable("Музыка",',
    '            1 -> MediaUnavailable("Музыка",',
    "Music tab index",
)
replace_once("            3 -> {\n                when {", "            2 -> {\n                when {", "Documents tab index")

replace_once(
    "            parseMediaEntries(payload, accountId, false)",
    "            parseMediaEntries(payload, accountId)",
    "initial photo parser call",
)
replace_once(
    "                val next = parseMediaEntries(page, accountId, false)",
    "                val next = parseMediaEntries(page, accountId)",
    "photo pagination parser call",
)
remove_block(
    r"private fun parseMediaEntries\(\n    payload: Map<String, Any\?>,\n    accountId: Long,\n    isVideo: Boolean\n\): List<YagodkaMediaEntry> \{.*?\n\}",
    "photo parser video mode",
    '''private fun parseMediaEntries(payload: Map<String, Any?>, accountId: Long): List<YagodkaMediaEntry> {
    return (payload["items"] as? List<*>)
        .orEmpty()
        .mapNotNull { it as? Map<*, *> }
        .mapNotNull { item ->
            val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
            val ownerId = (item["owner_id"] as? Number)?.toLong() ?: accountId
            val preview = (item["sizes"] as? List<*>)
                .orEmpty()
                .mapNotNull { it as? Map<*, *> }
                .lastOrNull()
                ?.get("url") as? String
            YagodkaMediaEntry(
                key = "photo_" + ownerId + "_" + id,
                id = id,
                ownerId = ownerId,
                title = "Фотография",
                previewUrl = preview
            )
        }
}''',
)

for forbidden in ("getMyVideos(", "loadMoreVideos(", '"Видео"', '"ВИДЕО"', "isVideo", "videoResult", "videoOffset", "videoTotal", "videoError", "videoLoadingMore"):
    if forbidden in source:
        raise RuntimeError(f"VK Video reference remains in generated Media Hub: {forbidden}")

path.write_text(source, encoding="utf-8")
print("YAGODKA Media Hub now contains only Photos, Music and Documents; VK Video catalog and API calls removed.")
