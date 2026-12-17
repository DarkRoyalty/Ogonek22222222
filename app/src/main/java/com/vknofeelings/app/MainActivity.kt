package com.vknofeelings.app

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.padding
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import kotlinx.coroutines.launch
import com.vknofeelings.app.data.AppPreferences
import com.vknofeelings.app.data.ChatPreview
import com.vknofeelings.app.data.ClientSection
import com.vknofeelings.app.data.DemoNoFeelingsRepository
import com.vknofeelings.app.data.LocalDataStore
import com.vknofeelings.app.ui.*

private data class NavItem(val section: ClientSection, val icon: ImageVector)

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { NoFeelingsTheme { NoFeelingsRoot() } }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun NoFeelingsRoot() {
    var entered by remember { mutableStateOf(false) }
    var showVkWebLogin by remember { mutableStateOf(false) }
    var section by remember { mutableStateOf(ClientSection.HOME) }
    val sectionHistory = remember { mutableStateListOf<ClientSection>() }
    val navigateToSection: (ClientSection) -> Unit = { target ->
        if (target != section) {
            sectionHistory.add(section)
            section = target
        }
    }
    var extraPage by remember { mutableStateOf<String?>(null) }
    var activeChat by remember { mutableStateOf<ChatPreview?>(null) }
    val context = LocalContext.current
    val preferences = remember(context) { AppPreferences(context) }
    val store = remember(context) { LocalDataStore(context) }
    val repository = remember { DemoNoFeelingsRepository() }
    val snackbar = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    val navItems = remember {
        listOf(
            NavItem(ClientSection.HOME, Icons.Default.Home),
            NavItem(ClientSection.FEED, Icons.Default.DynamicFeed),
            NavItem(ClientSection.MESSAGES, Icons.Default.ChatBubbleOutline),
            NavItem(ClientSection.PROFILE, Icons.Default.Person)
        )
    }

    BackHandler(
        enabled = entered && !showVkWebLogin &&
            (activeChat != null || extraPage != null || sectionHistory.isNotEmpty() || section != ClientSection.HOME)
    ) {
        when {
            activeChat != null -> activeChat = null
            extraPage != null -> extraPage = null
            sectionHistory.isNotEmpty() -> section = sectionHistory.removeAt(sectionHistory.lastIndex)
            section != ClientSection.HOME -> section = ClientSection.HOME
        }
    }

    if (showVkWebLogin) {
        VkWebLoginScreen(onBack = { showVkWebLogin = false })
        return
    }

    if (!entered) {
        LoginScreen(
            onContinue = { entered = true },
            onVkLogin = { showVkWebLogin = true }
        )
        SnackbarHost(hostState = snackbar)
        return
    }

    Scaffold(
        snackbarHost = { SnackbarHost(snackbar) },
        topBar = {
            if (activeChat == null) {
                TopAppBar(
                    title = {
                        Column(verticalArrangement = androidx.compose.foundation.layout.Arrangement.spacedBy(0.dp)) {
                            Text(extraPage ?: if (section == ClientSection.HOME) "Ягодка" else section.title, style = MaterialTheme.typography.titleMedium)
                            if (extraPage == null && section == ClientSection.HOME) {
                                Text("ТВОЙ VK-КЛИЕНТ", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            }
                        }
                    },
                    navigationIcon = {
                        if (extraPage != null) IconButton(onClick = { extraPage = null }) {
                            Icon(Icons.Default.ArrowBack, contentDescription = "Назад")
                        }
                    },
                    actions = {
                        if (extraPage == null) {
                            IconButton(onClick = { extraPage = "Поиск" }) { Icon(Icons.Default.Search, contentDescription = "Поиск") }
                            IconButton(onClick = { navigateToSection(ClientSection.SETTINGS) }) { Icon(Icons.Default.Settings, contentDescription = "Настройки") }
                        }
                    },
                    colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background)
                )
            }
        },
        bottomBar = {
            if (extraPage == null && activeChat == null) {
                NavigationBar(
                    containerColor = MaterialTheme.colorScheme.surface,
                    tonalElevation = 0.dp,
                    windowInsets = NavigationBarDefaults.windowInsets
                ) {
                    navItems.forEach { item ->
                        NavigationBarItem(
                            modifier = Modifier.testTag("nav_${item.section.name.lowercase()}"),
                            selected = section == item.section,
                            onClick = { navigateToSection(item.section) },
                            icon = { Icon(item.icon, contentDescription = item.section.title) },
                            label = { Text(item.section.title, maxLines = 1, style = MaterialTheme.typography.labelSmall) }
                        )
                    }
                }
            }
        },
        containerColor = MaterialTheme.colorScheme.background
    ) { padding ->
        Box(Modifier.padding(padding)) {
            when {
                activeChat != null -> LocalChatScreen(activeChat!!, store, preferences) { activeChat = null }
                extraPage != null -> MediaHubScreen(extraPage!!, { extraPage = it }, store)
                else -> when (section) {
                    ClientSection.HOME -> HomeScreen { target ->
                        when (target) {
                            "Лента" -> navigateToSection(ClientSection.FEED)
                            "Сообщения" -> navigateToSection(ClientSection.MESSAGES)
                            "Профиль" -> navigateToSection(ClientSection.PROFILE)
                            else -> extraPage = target
                        }
                    }
                    ClientSection.FEED -> InteractiveFeedScreen(store)
                    ClientSection.MESSAGES -> InteractiveMessagesScreen(repository.getChats(), { activeChat = it }, store)
                    ClientSection.SERVICES -> MediaHubScreen("Медиа", { extraPage = it }, store)
                    ClientSection.PROFILE -> EditableGuestProfile(preferences)
                    ClientSection.SETTINGS -> PreferencesScreen(preferences)
                }
            }
        }
    }
}
