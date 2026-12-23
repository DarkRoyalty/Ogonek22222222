#!/usr/bin/env python3
"""Render VK-style Communities overview and subscriptions list using existing API methods."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
relative = "app/src/main/kotlin/dev/meloda/fast/presentation/YagodkaDiscoveryScreen.kt"
path = root / relative
source = path.read_text(encoding="utf-8")
for import_line, import_anchor in (
    ("import androidx.compose.foundation.layout.Box\n", "import androidx.compose.foundation.layout.Arrangement\n"),
    ("import androidx.compose.foundation.layout.Spacer\n", "import androidx.compose.foundation.layout.Size\n"),
    ("import androidx.compose.material3.Surface\n", "import androidx.compose.material3.Tab\n"),
    ("import androidx.compose.ui.unit.sp\n", "import androidx.compose.ui.unit.dp\n"),
):
    if import_line not in source:
        if import_anchor not in source:
            raise RuntimeError("Missing import anchor: " + import_anchor.strip())
        source = source.replace(import_anchor, import_anchor + import_line, 1)

def patch(old, new, label):
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    source = source.replace(old, new, 1)

patch(
"""    val isAdmin: Boolean = false
)""",
"""    val isAdmin: Boolean = false,
    val communityType: String = "Сообщество",
    val membersCount: Int? = null
)""",
"community row fields"
)

patch(
"""private data class DiscoveryRow(
""",
"""private fun communityTypeLabel(item: Map<*, *>): String {
    if ((item["is_closed"] as? Number)?.toInt() == 2) return "Частное сообщество"
    return when (item["type"] as? String) {
        "page" -> "Публичная страница"
        "event" -> "Мероприятие"
        else -> "Группа, объединение людей"
    }
}

private data class DiscoveryRow(
""",
"community type formatter"
)

patch(
"""    var communityFilter by remember { mutableStateOf("mine") }
    var query by remember { mutableStateOf("") }""",
"""    var communityFilter by remember { mutableStateOf("mine") }
    var communityTotalCount by remember { mutableIntStateOf(0) }
    var showAllCommunities by remember { mutableStateOf(false) }
    var managedOnly by remember { mutableStateOf(false) }
    var recommendationRows by remember { mutableStateOf<List<DiscoveryRow>>(emptyList()) }
    var recommendationsLoading by remember { mutableStateOf(false) }
    var communitySearchText by remember { mutableStateOf("") }
    var communitySearchRows by remember { mutableStateOf<List<DiscoveryRow>>(emptyList()) }
    var communitySearchLoading by remember { mutableStateOf(false) }
    var query by remember { mutableStateOf("") }""",
"community screen state"
)

patch(
"""    fun load(target: Int = tab, term: String = query, append: Boolean = false) {
""",
r'''    fun loadRecommendations() {
        scope.launch {
            recommendationsLoading = true
            runCatching {
                val catalog = service.getCommunityCatalogInfo(
                    mapOf("extended" to "1", "subcategories" to "1")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                (catalog["categories"] as? List<*>).orEmpty().flatMap { category ->
                    val categoryMap = category as? Map<*, *> ?: return@flatMap emptyList()
                    (categoryMap["page_previews"] as? List<*>).orEmpty().mapNotNull { raw ->
                        val item = raw as? Map<*, *> ?: return@mapNotNull null
                        val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                        DiscoveryRow(
                            key = "recommended_group_" + id,
                            title = (item["name"] as? String).orEmpty().ifBlank { "Сообщество VK" },
                            subtitle = (item["activity"] as? String).orEmpty().ifBlank {
                                (categoryMap["name"] as? String).orEmpty().ifBlank { "Рекомендация VK" }
                            },
                            detail = (item["members_count"] as? Number)?.let { "Участников: " + it.toInt() }.orEmpty(),
                            imageUrl = item["photo_100"] as? String,
                            communityId = id,
                            isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                            isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1),
                            communityType = communityTypeLabel(item),
                            membersCount = (item["members_count"] as? Number)?.toInt()
                        )
                    }
                }.distinctBy { it.communityId }
            }.onSuccess { recommendationRows = it }
                .onFailure { recommendationRows = emptyList() }
            recommendationsLoading = false
        }
    }

    fun searchCommunityCatalog() {
        val term = communitySearchText.trim()
        if (term.length < 2) {
            communitySearchRows = emptyList()
            return
        }
        scope.launch {
            communitySearchLoading = true
            runCatching {
                val response = service.searchCommunities(
                    mapOf("q" to term, "count" to "30", "type" to "group", "fields" to "photo_100,members_count,activity")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                (response["items"] as? List<*>).orEmpty().mapNotNull { raw ->
                    val item = raw as? Map<*, *> ?: return@mapNotNull null
                    val id = (item["id"] as? Number)?.toLong() ?: return@mapNotNull null
                    DiscoveryRow(
                        key = "community_search_" + id,
                        title = (item["name"] as? String).orEmpty().ifBlank { "Сообщество VK" },
                        subtitle = (item["activity"] as? String).orEmpty(),
                        imageUrl = item["photo_100"] as? String,
                        communityId = id,
                        isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                        isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1),
                        communityType = communityTypeLabel(item),
                        membersCount = (item["members_count"] as? Number)?.toInt()
                    )
                }
            }.onSuccess { communitySearchRows = it }
                .onFailure { communitySearchRows = emptyList() }
            communitySearchLoading = false
        }
    }

    fun openCommunity(row: DiscoveryRow) {
        val id = row.communityId ?: return
        selectedCommunityId = id
        communityDetails = null
        communityDetailsError = null
        communityDetailsLoading = true
        scope.launch {
            try {
                val detail = service.getCommunityById(
                    mapOf("group_ids" to id.toString(), "fields" to "description,cover,members_count,site,status,activity")
                ).successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                communityDetails = detail.firstOrNull()?.entries?.associate { it.key.toString() to it.value }
            } catch (failure: Throwable) {
                communityDetailsError = failure.message ?: "Не удалось открыть сообщество."
            } finally {
                communityDetailsLoading = false
            }
        }
    }

    fun toggleCommunity(row: DiscoveryRow) {
        val id = row.communityId ?: return
        if (id in busyCommunityIds) return
        busyCommunityIds = busyCommunityIds + id
        scope.launch {
            try {
                val result = if (row.isMember) service.leaveCommunity(mapOf("group_id" to id.toString()))
                    else service.joinCommunity(mapOf("group_id" to id.toString()))
                result.successOrElse { throw IllegalStateException(it.toString()) }.requireResponse()
                val joined = !row.isMember
                rows = rows.map { if (it.communityId == id) it.copy(isMember = joined) else it }
                recommendationRows = recommendationRows.map { if (it.communityId == id) it.copy(isMember = joined) else it }
                communitySearchRows = communitySearchRows.map { if (it.communityId == id) it.copy(isMember = joined) else it }
            } catch (failure: Throwable) {
                error = failure.message ?: "Не удалось изменить подписку."
            } finally {
                busyCommunityIds = busyCommunityIds - id
            }
        }
    }

    fun load(target: Int = tab, term: String = query, append: Boolean = false) {''',
"existing community method helpers"
)

patch(
"""                            val communityItems = (data["items"] as? List<*>).orEmpty()
                            communitiesOffset = offset + communityItems.size""",
"""                            val communityItems = (data["items"] as? List<*>).orEmpty()
                            communityTotalCount = (data["count"] as? Number)?.toInt() ?: communityTotalCount
                            communitiesOffset = offset + communityItems.size""",
"groups.get count"
)

patch(
"""                                "fields" to "photo_100,activity"
""",
"""                                "fields" to "photo_100,activity,members_count"
""",
"groups.get existing fields"
)

patch(
"""                                    isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                                    isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1))""",
"""                                    isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                                    isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1),
                                    communityType = communityTypeLabel(item),
                                    membersCount = (item["members_count"] as? Number)?.toInt())""",
"subscription metadata"
)

patch(
"""                                        isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                                        isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1)
                                    )""",
"""                                        isMember = ((item["is_member"] as? Number)?.toInt() == 1),
                                        isAdmin = ((item["is_admin"] as? Number)?.toInt() == 1),
                                        communityType = communityTypeLabel(item),
                                        membersCount = (item["members_count"] as? Number)?.toInt()
                                    )""",
"recommendation metadata"
)

patch(
"""                if (index != 3) load(index)
""",
"""                if (index != 3) {
                    load(index)
                    if (index == 1) loadRecommendations()
                }
                if (index != 1) showAllCommunities = false
""",
"recommendations on communities entry"
)

# Swap the generic community list for the VK overview and second-level subscriptions list.
patch(
"""        Column(Modifier.fillMaxSize()) {
""",
"""        if (tab == 1) {
            YagodkaCommunitiesScreen(
                subscriptions = rows,
                recommendations = recommendationRows,
                searchResults = communitySearchRows,
                loading = loading,
                recommendationsLoading = recommendationsLoading,
                searchLoading = communitySearchLoading,
                showAll = showAllCommunities,
                managedOnly = managedOnly,
                totalCount = communityTotalCount,
                canLoadMore = canLoadMore,
                loadingMore = loadingMore,
                searchText = communitySearchText,
                busyIds = busyCommunityIds,
                onBack = {
                    if (showAllCommunities) showAllCommunities = false
                    else { tab = 0; load(0) }
                },
                onSearchTextChange = { communitySearchText = it },
                onSearch = { searchCommunityCatalog() },
                onShowAll = { showAllCommunities = true },
                onManagedOnly = { managedOnly = it },
                onOpen = { openCommunity(it) },
                onToggle = { toggleCommunity(it) },
                onLoadMore = { load(1, append = true) },
                onRefresh = {
                    rows = emptyList()
                    communitiesOffset = 0
                    load(1)
                    loadRecommendations()
                }
            )
        } else {
        Column(Modifier.fillMaxSize()) {
""",
"communities screen branch"
)

patch(
"""    }
    if (selectedCommunityId != null) {
""",
"""    }
    }
    if (selectedCommunityId != null) {
""",
"close branch before community detail dialog"
)

patch(
"""            ?: rows.firstOrNull { it.communityId == detailId }?.title
""",
"""            ?: (rows + recommendationRows + communitySearchRows).firstOrNull { it.communityId == detailId }?.title
""",
"community dialog title"
)
patch(
"""        val currentMembership = rows.firstOrNull { it.communityId == detailId }?.isMember == true
""",
"""        val currentMembership = (rows + recommendationRows + communitySearchRows)
            .firstOrNull { it.communityId == detailId }?.isMember == true
""",
"community dialog membership"
)

component = r'''

@Composable
private fun YagodkaCommunitiesScreen(
    subscriptions: List<DiscoveryRow>,
    recommendations: List<DiscoveryRow>,
    searchResults: List<DiscoveryRow>,
    loading: Boolean,
    recommendationsLoading: Boolean,
    searchLoading: Boolean,
    showAll: Boolean,
    managedOnly: Boolean,
    totalCount: Int,
    canLoadMore: Boolean,
    loadingMore: Boolean,
    searchText: String,
    busyIds: Set<Long>,
    onBack: () -> Unit,
    onSearchTextChange: (String) -> Unit,
    onSearch: () -> Unit,
    onShowAll: () -> Unit,
    onManagedOnly: (Boolean) -> Unit,
    onOpen: (DiscoveryRow) -> Unit,
    onToggle: (DiscoveryRow) -> Unit,
    onLoadMore: () -> Unit,
    onRefresh: () -> Unit
) {
    val managed = subscriptions.filter { it.isAdmin }
    val visible = if (managedOnly) managed else subscriptions
    val hasSearch = searchText.trim().length >= 2
    LazyColumn(
        modifier = Modifier.fillMaxSize(),
        contentPadding = PaddingValues(horizontal = 16.dp, vertical = 12.dp),
        verticalArrangement = Arrangement.spacedBy(20.dp)
    ) {
        item {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Text("‹", color = Color.White, fontSize = 30.sp,
                    modifier = Modifier.clickable(onClick = onBack).padding(horizontal = 4.dp))
                Text(if (showAll) "Мои подписки" else "Сообщества", color = Color.White,
                    fontSize = 22.sp, fontWeight = FontWeight.Bold, modifier = Modifier.weight(1f))
                if (!showAll) Text("↻", color = Color(0xFFFF8CDC), fontSize = 22.sp,
                    modifier = Modifier.clickable(onClick = onRefresh).padding(6.dp))
            }
        }
        if (!showAll) {
            item {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedTextField(
                        value = searchText, onValueChange = onSearchTextChange,
                        modifier = Modifier.weight(1f), singleLine = true,
                        shape = RoundedCornerShape(16.dp),
                        placeholder = { Text("Поиск сообществ", color = Color(0xFFBDAFC5)) },
                        leadingIcon = { Text("⌕", color = Color(0xFFFF8CDC), fontSize = 22.sp) }
                    )
                    TextButton(onClick = onSearch, enabled = hasSearch && !searchLoading) {
                        Text(if (searchLoading) "…" else "Найти", color = Color(0xFFFF8CDC))
                    }
                }
            }
            if (hasSearch) {
                item { Text("Результаты поиска", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 18.sp) }
                if (searchLoading) item { CircularProgressIndicator(color = Color(0xFFFF4DB8)) }
                items(searchResults, key = { it.key }) { row ->
                    CommunityCompactRow(row, row.communityId?.let(busyIds::contains) == true, onOpen, onToggle)
                }
                if (!searchLoading && searchResults.isEmpty()) item {
                    Text("Сообщества по этому запросу не найдены.", color = Color(0xFFBDAFC5))
                }
            } else {
                item {
                    Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        Row(verticalAlignment = Alignment.CenterVertically) {
                            Text("Мои подписки", color = Color.White, fontWeight = FontWeight.Bold,
                                fontSize = 20.sp, modifier = Modifier.weight(1f))
                            Text("›", color = Color(0xFFFF8CDC), fontSize = 26.sp,
                                modifier = Modifier.clickable(onClick = onShowAll).padding(horizontal = 8.dp))
                        }
                        if (loading && subscriptions.isEmpty()) CircularProgressIndicator(color = Color(0xFFFF4DB8))
                        else if (subscriptions.isEmpty()) Text("У вас пока нет подписок на сообщества.", color = Color(0xFFBDAFC5), fontSize = 13.sp)
                        else subscriptions.take(8).chunked(4).forEach { group ->
                            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceAround) {
                                group.forEach { row ->
                                    Column(
                                        modifier = Modifier.width(76.dp).clickable { onOpen(row) },
                                        horizontalAlignment = Alignment.CenterHorizontally,
                                        verticalArrangement = Arrangement.spacedBy(6.dp)
                                    ) {
                                        AsyncImage(
                                            model = row.imageUrl, contentDescription = row.title,
                                            modifier = Modifier.size(64.dp).clip(CircleShape)
                                                .border(1.dp, Color(0x29FF8CDC), CircleShape),
                                            contentScale = ContentScale.Crop
                                        )
                                        Text(row.title, color = Color.White, fontSize = 12.sp,
                                            maxLines = 1, overflow = TextOverflow.Ellipsis)
                                    }
                                }
                                repeat(4 - group.size) { Spacer(Modifier.width(76.dp)) }
                            }
                        }
                    }
                }
                if (recommendations.isNotEmpty()) {
                    item {
                        Column(verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            Text("Для вас", color = Color.White, fontWeight = FontWeight.Bold, fontSize = 20.sp)
                            LazyRow(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                items(recommendations, key = { it.key }) { row ->
                                    YagodkaPanel(modifier = Modifier.width(270.dp), contentPadding = PaddingValues(10.dp)) {
                                        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                                            Box(Modifier.fillMaxWidth().height(160.dp).clip(RoundedCornerShape(16.dp))) {
                                                AsyncImage(model = row.imageUrl, contentDescription = row.title,
                                                    modifier = Modifier.fillMaxSize(), contentScale = ContentScale.Crop)
                                                row.membersCount?.let { count ->
                                                    Surface(
                                                        modifier = Modifier.align(Alignment.BottomStart).padding(8.dp),
                                                        color = Color(0xCC0E0810), shape = RoundedCornerShape(10.dp)
                                                    ) {
                                                        Text(count.toString() + " подписчиков", color = Color.White, fontSize = 11.sp,
                                                            modifier = Modifier.padding(horizontal = 9.dp, vertical = 5.dp))
                                                    }
                                                }
                                            }
                                            Text(row.title, color = Color.White, fontWeight = FontWeight.Bold,
                                                fontSize = 16.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
                                            Text(row.subtitle, color = Color(0xFFBDAFC5), fontSize = 12.sp,
                                                maxLines = 1, overflow = TextOverflow.Ellipsis)
                                            Button(
                                                onClick = { onToggle(row) },
                                                enabled = row.communityId?.let { it !in busyIds } == true && !row.isMember,
                                                modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(10.dp)
                                            ) { Text(if (row.isMember) "Вы подписаны" else "Подписаться") }
                                        }
                                    }
                                }
                            }
                        }
                    }
                } else if (recommendationsLoading) item { CircularProgressIndicator(color = Color(0xFFFF4DB8)) }
            }
        } else {
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    FilterChip(
                        selected = !managedOnly, onClick = { onManagedOnly(false) },
                        label = { Text("Все сообщества " + if (totalCount > 0) totalCount else subscriptions.size) }
                    )
                    if (managed.isNotEmpty()) FilterChip(
                        selected = managedOnly, onClick = { onManagedOnly(true) },
                        label = { Text("Управляемые " + managed.size) }
                    )
                }
            }
            if (loading && subscriptions.isEmpty()) item { CircularProgressIndicator(color = Color(0xFFFF4DB8)) }
            else if (visible.isEmpty()) item {
                Text(if (managedOnly) "Нет сообществ, которыми вы управляете." else "У вас пока нет подписок на сообщества.",
                    color = Color(0xFFBDAFC5), fontSize = 13.sp)
            } else items(visible, key = { it.key }) { row ->
                CommunityCompactRow(row, busyIds.contains(row.communityId), onOpen, onToggle)
            }
            if (canLoadMore && !managedOnly) item {
                Button(onClick = onLoadMore, enabled = !loadingMore, modifier = Modifier.fillMaxWidth()) {
                    if (loadingMore) CircularProgressIndicator() else Text("Загрузить ещё")
                }
            }
        }
    }
}

@Composable
private fun CommunityCompactRow(
    row: DiscoveryRow,
    busy: Boolean,
    onOpen: (DiscoveryRow) -> Unit,
    onToggle: (DiscoveryRow) -> Unit
) {
    Column {
        Row(
            modifier = Modifier.fillMaxWidth().clickable { onOpen(row) }.padding(vertical = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            AsyncImage(model = row.imageUrl, contentDescription = row.title,
                modifier = Modifier.size(48.dp).clip(CircleShape).border(1.dp, Color(0x29FF8CDC), CircleShape),
                contentScale = ContentScale.Crop)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(row.title, color = Color.White, fontSize = 15.sp, fontWeight = FontWeight.Bold,
                    maxLines = 1, overflow = TextOverflow.Ellipsis)
                val members = row.membersCount?.let { it.toString() + " подписчиков" }.orEmpty()
                Text(listOf(row.communityType, members).filter { it.isNotBlank() }.joinToString(" · "),
                    color = Color(0xFFBDAFC5), fontSize = 12.sp, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
            if (row.communityId != null && !row.isMember) TextButton(onClick = { onToggle(row) }, enabled = !busy) {
                Text("Подписаться", color = Color(0xFFFF8CDC), fontSize = 11.sp)
            }
        }
        Box(Modifier.fillMaxWidth().height(1.dp).background(Color.White.copy(alpha = 0.06f)))
    }
}
'''
source += component
path.write_text(source, encoding="utf-8")
print("VK Communities overview, subscriptions list, managed filter, search and recommendations installed.")
