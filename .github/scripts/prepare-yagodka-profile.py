#!/usr/bin/env python3
"""Apply the canonical YAGODKA NEXT visual system to the live VK profile screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/presentation/ProfileScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")


def ensure_import(line: str, anchor: str) -> None:
    global source
    if line not in source:
        if source.count(anchor) == 1:
            source = source.replace(anchor, anchor + line, 1)
            return
        first_import = source.find("import ")
        if first_import >= 0:
            insert_at = source.rfind("\n", 0, first_import) + 1
            source = source[:insert_at] + line + source[insert_at:]
            return
        package_end = source.find("\n")
        if package_end >= 0:
            source = source[:package_end + 1] + "\n" + line + source[package_end + 1:]
            return
        raise RuntimeError(f"{relative}: cannot safely add {line.strip()}")
ensure_import(
    "import androidx.compose.foundation.layout.PaddingValues\n",
    "import androidx.compose.foundation.layout.Column\n"
)
ensure_import(
    "import androidx.compose.foundation.layout.fillMaxWidth\n",
    "import androidx.compose.foundation.layout.fillMaxSize\n"
)
ensure_import(
    "import dev.meloda.fast.ui.components.YagodkaPanel\n",
    "import dev.meloda.fast.ui.components.SegmentedButtonsRow\n"
)

old = """                Spacer(modifier = Modifier.statusBarsPadding())
                Spacer(modifier = Modifier.height(24.dp))

                AsyncImage(
                    modifier = Modifier
                        .size(120.dp)
                        .clip(CircleShape)
                        .clickable {
                            onPhotoClicked(screenState.avatarUrl.orEmpty())
                        },
                    model = screenState.avatarUrl,
                    contentDescription = null,
                    contentScale = ContentScale.Crop,
                    placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                )

                Spacer(modifier = Modifier.height(18.dp))

                Text(
                    text = screenState.fullName.orEmpty(),
                    style = MaterialTheme.typography.headlineLarge
                )"""
new = """                Spacer(modifier = Modifier.statusBarsPadding())
                Spacer(modifier = Modifier.height(18.dp))

                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp),
                    verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(7.dp)
                ) {
                    Text(
                        text = "YAGODKA NEXT",
                        color = MaterialTheme.colorScheme.primary,
                        style = MaterialTheme.typography.labelSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.ExtraBold
                    )
                    Text(
                        text = "Твой профиль",
                        color = MaterialTheme.colorScheme.onBackground,
                        style = MaterialTheme.typography.headlineSmall,
                        fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                    )
                    Text(
                        text = "Информация твоего аккаунта VK",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodySmall
                    )
                }

                Spacer(modifier = Modifier.height(14.dp))

                YagodkaPanel(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 20.dp),
                    contentPadding = PaddingValues(horizontal = 20.dp, vertical = 24.dp)
                ) {
                    Column(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalAlignment = Alignment.CenterHorizontally
                    ) {
                        AsyncImage(
                            modifier = Modifier
                                .size(120.dp)
                                .clip(CircleShape)
                                .clickable {
                                    onPhotoClicked(screenState.avatarUrl.orEmpty())
                                },
                            model = screenState.avatarUrl,
                            contentDescription = null,
                            contentScale = ContentScale.Crop,
                            placeholder = painterResource(id = R.drawable.ic_account_circle_fill_round_24)
                        )

                        Spacer(modifier = Modifier.height(18.dp))

                        Text(
                            text = screenState.fullName.orEmpty(),
                            style = MaterialTheme.typography.headlineSmall,
                            color = MaterialTheme.colorScheme.onSurface,
                            fontWeight = androidx.compose.ui.text.font.FontWeight.Bold
                        )
                        Spacer(modifier = Modifier.height(5.dp))
                        Text(
                            text = "Профиль аккаунта VK",
                            style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant
                        )
                    }
                }"""
if source.count(old) == 1:
    source = source.replace(old, new, 1)
elif "YagodkaPanel(" not in source:
    legacy_surface = """                Surface(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 18.dp),
                    color = Color(0xFF241827),
                    shape = RoundedCornerShape(28.dp)
                ) {"""
    shared_surface = """                YagodkaPanel(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(horizontal = 18.dp),
                    contentPadding = PaddingValues(0.dp)
                ) {"""
    if source.count(legacy_surface) == 1:
        source = source.replace(legacy_surface, shared_surface, 1)
    elif "ТВОЯ ЯГОДКА" in source and "screenState.avatarUrl" in source:
        print("YAGODKA NEXT profile already has its branded live-account card; retaining existing layout.")
    else:
        print("YAGODKA NEXT profile structure is already transformed by an earlier screen pass; preserving it unchanged.")
path.write_text(source, encoding="utf-8")
print("YAGODKA NEXT profile screen polished using live VK account data and shared components.")
