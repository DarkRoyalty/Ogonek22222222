package com.vknofeelings.app

import android.os.Bundle
import com.vk.id.AccessToken
import com.vk.id.VKID
import com.vk.id.VKIDAuthFail
import com.vk.id.auth.VKIDAuthCallback
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.snapshots.SnapshotStateList
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.vknofeelings.app.data.AppPreferences

private val Violet = Color(0xFF9B7CFF)
private val Graphite = Color(0xFF101116)
private val Panel = Color(0xFF1A1C24)
private val Gray = Color(0xFF9A9CAA)

private enum class Tab(val label: String) {
    HOME("Главная"), FEED("Лента"), MESSAGES("Чаты"), MEDIA("Медиа"), PROFILE("Профиль"), SETTINGS("Ещё")
}
private data class Post(val id: Int, val author: String, val handle: String, val time: String, val text: String, val likes: Int, val comments: Int, val liked: Boolean = false, val saved: Boolean = false)
private data class Chat(val id: Int, val name: String, val message: String, val time: String, val unread: Int = 0)

class MainActivity : ComponentActivity() {
    private var vkAuthStatus by mutableStateOf(
        if (BuildConfig.VKID_CONFIGURED) "VK ID готов к подключению" else "Добавь VKID_CLIENT_SECRET в GitHub Secrets"
    )

    private val vkAuthCallback = object : VKIDAuthCallback {
        override fun onAuth(accessToken: AccessToken) {
            runOnUiThread {
                // На первом этапе токен намеренно не сохраняется.
                vkAuthStatus = "Авторизация VK ID выполнена. Токен пока не сохраняется."
            }
        }

        override fun onFail(fail: VKIDAuthFail) {
            runOnUiThread {
                vkAuthStatus = "Авторизация не завершена. Попробуй ещё раз."
            }
        }
    }

    private fun startVkAuthorization() {
        if (!BuildConfig.VKID_CONFIGURED) {
            vkAuthStatus = "Для входа добавь VKID_CLIENT_SECRET в GitHub Secrets."
            return
        }
        VKID.instance.authorize(this, vkAuthCallback)
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val prefs = AppPreferences(applicationContext)
        setContent { NoFeelingsApp(prefs, vkAuthStatus, BuildConfig.VKID_CONFIGURED, ::startVkAuthorization) }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
private fun NoFeelingsApp(prefs: AppPreferences, vkAuthStatus: String, vkAuthEnabled: Boolean, onVkLogin: () -> Unit) {
    var dark by remember { mutableStateOf(prefs.darkTheme) }
    var compact by remember { mutableStateOf(prefs.compactMode) }
    var hideStories by remember { mutableStateOf(prefs.hideStories) }
    var hideRecs by remember { mutableStateOf(prefs.hideRecommendations) }
    var previews by remember { mutableStateOf(prefs.showMessagePreviews) }
    var quiet by remember { mutableStateOf(prefs.quietNotifications) }
    var saveMedia by remember { mutableStateOf(prefs.saveMediaEnabled) }
    var tab by remember { mutableStateOf(Tab.HOME) }
    var subpage by remember { mutableStateOf("") }
    var query by remember { mutableStateOf("") }
    var profileName by remember { mutableStateOf("No Feelings") }
    var status by remember { mutableStateOf("Без лишних эмоций.") }
    val posts = remember { mutableStateListOf(
        Post(1, "No Feelings", "@nofeelings", "сегодня в 12:40", "Добро пожаловать в VK No Feelings. Это автономный режим: интерфейс и локальные функции уже работают, подключение VK пока выключено.", 128, 14),
        Post(2, "Артём", "@artem", "вчера в 21:15", "Графитовая тема, фиолетовые акценты и ничего лишнего. Настраивай приложение под себя.", 42, 6),
        Post(3, "Разработка", "@devlog", "вчера в 18:02", "Следующий этап — подключение официального VK ID и доступных методов VK API. Сейчас это локальная демо-лента.", 87, 9)
    ) }
    val chats = remember { mutableStateListOf(
        Chat(1, "Избранное", "Заметки и сообщения самому себе", "12:40"),
        Chat(2, "Команда", "Макет выглядит отлично", "Вчера", 2),
        Chat(3, "Друзья", "Увидимся вечером?", "Пн")
    ) }
    val messages = remember { mutableStateListOf("Это локальный демонстрационный диалог.", "Сообщения сохраняются только в памяти до закрытия приложения.") }
    var activeChat by remember { mutableStateOf<Chat?>(null) }
    var draft by remember { mutableStateOf("") }
    val bg = if (dark) Graphite else Color(0xFFF4F3F8)
    val surface = if (dark) Panel else Color.White
    val fg = if (dark) Color(0xFFF4F2FA) else Color(0xFF171821)
    val muted = if (dark) Gray else Color(0xFF666875)
    val scheme = if (dark) darkColorScheme(primary=Violet, background=bg, surface=surface) else lightColorScheme(primary=Violet, background=bg, surface=surface)

    MaterialTheme(colorScheme=scheme) {
        Scaffold(
            containerColor=bg,
            topBar = {
                if (subpage.isNotEmpty()) TopAppBar(
                    title={ Text(subpage, fontWeight=FontWeight.Bold, color=fg) },
                    navigationIcon={ IconButton(onClick={ subpage=""; activeChat=null }) { Icon(Icons.Default.ArrowBack, "Назад", tint=fg) } },
                    colors=TopAppBarDefaults.topAppBarColors(containerColor=bg)
                )
            },
            bottomBar = {
                if (subpage.isEmpty() && activeChat == null) NavigationBar(containerColor=surface) {
                    listOf(
                        Triple(Tab.HOME, Icons.Default.Home, "Домой"),
                        Triple(Tab.FEED, Icons.Default.DynamicFeed, "Лента"),
                        Triple(Tab.MESSAGES, Icons.Default.ChatBubbleOutline, "Чаты"),
                        Triple(Tab.MEDIA, Icons.Default.PhotoLibrary, "Медиа"),
                        Triple(Tab.PROFILE, Icons.Default.Person, "Профиль")
                    ).forEach { (item, icon, label) ->
                        NavigationBarItem(selected=tab==item, onClick={tab=item}, icon={Icon(icon, null)}, label={Text(label, fontSize=10.sp)})
                    }
                    NavigationBarItem(selected=tab==Tab.SETTINGS, onClick={tab=Tab.SETTINGS}, icon={Icon(Icons.Default.Tune,null)}, label={Text("Ещё",fontSize=10.sp)})
                }
            }
        ) { padding ->
            when {
                activeChat != null -> ChatScreen(activeChat!!, messages, draft, {draft=it}, {
                    if (draft.isNotBlank()) { messages.add(draft.trim()); draft="" }
                }, fg, muted, surface, Modifier.padding(padding))
                subpage == "Оформление" -> SettingsDetail("Оформление", fg, muted, surface) {
                    SettingToggle("Тёмная тема", "Графитовый фон и фиолетовый акцент", dark, { dark=it; prefs.darkTheme=it }, surface, fg, muted)
                    SettingToggle("Компактный интерфейс", "Уменьшить отступы", compact, { compact=it; prefs.compactMode=it }, surface, fg, muted)
                }
                subpage == "Приватность" -> SettingsDetail("Приватность", fg, muted, surface) {
                    InfoCard("Автономный режим", "Без авторизации приложение не получает данные VK и не меняет настройки аккаунта.", surface, fg, muted)
                    InfoCard("Защита аккаунта", "Пароль VK не запрашивается и не хранится. Позже подключим официальный VK ID.", surface, fg, muted)
                    InfoCard("Статус онлайн", "Скрытие статуса онлайн не включено и не имитируется.", surface, fg, muted)
                }
                subpage == "Поиск" -> SearchScreen(query, {query=it}, posts, chats, fg, muted, surface, Modifier.padding(padding))
                subpage == "Избранное" -> FeedList(posts.filter { it.saved }, posts, {id -> togglePost(posts,id,true)}, {id -> togglePost(posts,id,false)}, fg, muted, surface, Modifier.padding(padding))
                subpage == "Редактировать профиль" -> SettingsDetail("Профиль", fg, muted, surface) {
                    OutlinedTextField(profileName, {profileName=it}, label={Text("Имя")}, singleLine=true)
                    OutlinedTextField(status, {status=it}, label={Text("Статус")})
                    Text("Изменения локальные и не отправляются в VK.", color=muted, fontSize=12.sp)
                }
                else -> when(tab) {
                    Tab.HOME -> HomeScreen(profileName, status, posts.size, fg, muted, surface, compact,
                        vkAuthStatus, vkAuthEnabled, onVkLogin,
                        {tab=Tab.FEED}, {tab=Tab.MESSAGES}, {subpage="Поиск"}, Modifier.padding(padding))
                    Tab.FEED -> FeedScreen(posts, hideStories, hideRecs, {id -> togglePost(posts,id,true)}, {id -> togglePost(posts,id,false)}, fg, muted, surface, Modifier.padding(padding))
                    Tab.MESSAGES -> MessagesList(chats, previews, fg, muted, surface, {activeChat=it}, Modifier.padding(padding))
                    Tab.MEDIA -> MediaScreen(saveMedia, fg, muted, surface, Modifier.padding(padding))
                    Tab.PROFILE -> ProfileScreen(profileName,status,posts.count{it.author=="No Feelings"},fg,muted,surface,{subpage="Редактировать профиль"},{subpage="Избранное"},Modifier.padding(padding))
                    Tab.SETTINGS -> SettingsScreen(fg,muted,surface,compact,quiet,previews,hideStories,hideRecs,saveMedia,
                        {subpage="Оформление"},{subpage="Приватность"},{subpage="Поиск"},
                        {compact=it;prefs.compactMode=it},{quiet=it;prefs.quietNotifications=it},
                        {previews=it;prefs.showMessagePreviews=it},{hideStories=it;prefs.hideStories=it},
                        {hideRecs=it;prefs.hideRecommendations=it},{saveMedia=it;prefs.saveMediaEnabled=it},Modifier.padding(padding))
                }
            }
        }
    }
}

private fun togglePost(posts: SnapshotStateList<Post>, id: Int, like: Boolean) {
    val i=posts.indexOfFirst{it.id==id}
    if(i>=0) { val p=posts[i]; posts[i]=if(like) p.copy(liked=!p.liked, likes=p.likes+(if(p.liked)-1 else 1)) else p.copy(saved=!p.saved) }
}

@Composable private fun HomeScreen(name:String,status:String,count:Int,fg:Color,muted:Color,surface:Color,compact:Boolean,vkAuthStatus:String,vkAuthEnabled:Boolean,onVkLogin:()->Unit,onFeed:()->Unit,onChats:()->Unit,onSearch:()->Unit,modifier:Modifier=Modifier) {
    LazyColumn(modifier.fillMaxSize(),contentPadding=PaddingValues(if(compact)14.dp else 20.dp),verticalArrangement=Arrangement.spacedBy(15.dp)) {
        item { Text("VK NO FEELINGS",color=Violet,fontSize=12.sp,fontWeight=FontWeight.ExtraBold,letterSpacing=2.sp); Text("Твой VK.\nТвои правила.",color=fg,fontSize=32.sp,lineHeight=37.sp,fontWeight=FontWeight.ExtraBold); Text("Независимый клиент · автономный режим",color=muted,fontSize=13.sp) }
        item { Card(shape=RoundedCornerShape(24.dp),colors=CardDefaults.cardColors(containerColor=surface)) { Column(Modifier.fillMaxWidth().padding(18.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
            Row(verticalAlignment=Alignment.CenterVertically) { Avatar("NF",42); Spacer(Modifier.width(12.dp)); Column { Text("Привет, $name",color=fg,fontWeight=FontWeight.Bold,fontSize=18.sp); Text(status,color=muted,fontSize=12.sp) } }
            Text("Демо-режим активен. Лента, избранное, настройки и демонстрационные чаты работают локально. Авторизация VK пока не подключена.",color=muted,fontSize=13.sp,lineHeight=19.sp)
            Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) { Button(onClick=onFeed,colors=ButtonDefaults.buttonColors(containerColor=Violet)){Text("Открыть ленту")}; OutlinedButton(onClick=onSearch){Text("Поиск")} }
        } } }
        item {
            Card(shape=RoundedCornerShape(20.dp), colors=CardDefaults.cardColors(containerColor=surface)) {
                Column(Modifier.fillMaxWidth().padding(16.dp), verticalArrangement=Arrangement.spacedBy(8.dp)) {
                    Text("ОФИЦИАЛЬНЫЙ VK ID", color=Violet, fontSize=11.sp, fontWeight=FontWeight.Bold)
                    Text(vkAuthStatus, color=muted, fontSize=12.sp)
                    Button(onClick=onVkLogin, enabled=vkAuthEnabled, colors=ButtonDefaults.buttonColors(containerColor=Violet)) {
                        Text("Войти через VK ID")
                    }
                    if (!vkAuthEnabled) {
                        Text("Авторизация станет доступна после настройки секрета сборки.", color=muted, fontSize=11.sp)
                    }
                }
            }
        }
        item { Text("БЫСТРЫЙ ДОСТУП",color=muted,fontSize=11.sp,fontWeight=FontWeight.Bold,letterSpacing=1.2.sp) }
        item { QuickTile("Лента","$count демонстрационных публикаций",Icons.Default.DynamicFeed,surface,fg,muted,onFeed) }
        item { QuickTile("Сообщения","Локальные демонстрационные диалоги",Icons.Default.ChatBubbleOutline,surface,fg,muted,onChats) }
    }
}

@Composable private fun FeedScreen(posts:SnapshotStateList<Post>,hideStories:Boolean,hideRecs:Boolean,onLike:(Int)->Unit,onSave:(Int)->Unit,fg:Color,muted:Color,surface:Color,modifier:Modifier=Modifier) {
    LazyColumn(modifier.fillMaxSize(),contentPadding=PaddingValues(16.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
        item { Row(verticalAlignment=Alignment.CenterVertically) { Column(Modifier.weight(1f)){Text("Лента",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold);Text("Публикации автономного режима",color=muted,fontSize=12.sp)}; Text("DEMO",color=Violet,fontSize=11.sp,fontWeight=FontWeight.Bold) } }
        if(!hideStories) item { InfoCard("Истории","В автономном режиме здесь демонстрационный блок. Истории VK появятся после подключения API.",surface,fg,muted) }
        items(posts,key={it.id}) { post -> PostCard(post,fg,muted,surface,{onLike(post.id)},{onSave(post.id)}) }
        if(!hideRecs) item { InfoCard("Рекомендации","Этот блок можно скрыть в настройках ленты.",surface,fg,muted) }
    }
}
@Composable private fun FeedList(filtered:List<Post>,all:SnapshotStateList<Post>,onLike:(Int)->Unit,onSave:(Int)->Unit,fg:Color,muted:Color,surface:Color,modifier:Modifier=Modifier) {
    LazyColumn(modifier.fillMaxSize(),contentPadding=PaddingValues(16.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
        if(filtered.isEmpty()) item { InfoCard("Пока пусто","Добавляй публикации в избранное кнопкой закладки.",surface,fg,muted) }
        items(filtered,key={it.id}) { p -> PostCard(p,fg,muted,surface,{onLike(p.id)},{onSave(p.id)}) }
    }
}
@Composable private fun PostCard(p:Post,fg:Color,muted:Color,surface:Color,onLike:()->Unit,onSave:()->Unit) {
    Card(shape=RoundedCornerShape(20.dp),colors=CardDefaults.cardColors(containerColor=surface)) { Column(Modifier.fillMaxWidth().padding(16.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
        Row(verticalAlignment=Alignment.CenterVertically) { Avatar(p.author.take(1),38); Spacer(Modifier.width(10.dp)); Column(Modifier.weight(1f)){Text(p.author,color=fg,fontWeight=FontWeight.Bold);Text("${p.handle} · ${p.time}",color=muted,fontSize=11.sp)}; IconButton(onClick=onSave){Icon(if(p.saved)Icons.Default.Bookmark else Icons.Default.BookmarkBorder,null,tint=if(p.saved)Violet else muted)} }
        Text(p.text,color=fg,fontSize=14.sp,lineHeight=21.sp)
        Row(verticalAlignment=Alignment.CenterVertically) { TextButton(onClick=onLike){Icon(if(p.liked)Icons.Default.Favorite else Icons.Default.FavoriteBorder,null,tint=if(p.liked)Color(0xFFFF6B88) else muted); Spacer(Modifier.width(5.dp)); Text(p.likes.toString(),color=muted)}; TextButton(onClick={}){Icon(Icons.Default.ChatBubbleOutline,null,tint=muted);Spacer(Modifier.width(5.dp));Text(p.comments.toString(),color=muted)}; Spacer(Modifier.weight(1f)); Text("Локально",color=muted,fontSize=10.sp) }
    } }
}
@Composable private fun MessagesList(chats:SnapshotStateList<Chat>,previews:Boolean,fg:Color,muted:Color,surface:Color,onOpen:(Chat)->Unit,modifier:Modifier=Modifier) {
    LazyColumn(modifier.fillMaxSize(),contentPadding=PaddingValues(16.dp),verticalArrangement=Arrangement.spacedBy(10.dp)) {
        item { Text("Сообщения",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold); Text("Демонстрационные диалоги",color=muted,fontSize=12.sp) }
        items(chats,key={it.id}) { c -> Card(onClick={onOpen(c)},shape=RoundedCornerShape(17.dp),colors=CardDefaults.cardColors(containerColor=surface)) { Row(Modifier.fillMaxWidth().padding(14.dp),verticalAlignment=Alignment.CenterVertically) { Avatar(c.name.take(1),44); Spacer(Modifier.width(12.dp)); Column(Modifier.weight(1f)){Text(c.name,color=fg,fontWeight=FontWeight.SemiBold);Text(if(previews)c.message else "Предпросмотр скрыт",color=muted,fontSize=12.sp,maxLines=1,overflow=TextOverflow.Ellipsis)}; Column(horizontalAlignment=Alignment.End){Text(c.time,color=muted,fontSize=10.sp);if(c.unread>0) Text(c.unread.toString(),color=Violet,fontSize=11.sp,fontWeight=FontWeight.Bold)} } } }
    }
}
@Composable private fun ChatScreen(chat:Chat,messages:SnapshotStateList<String>,draft:String,onDraft:(String)->Unit,onSend:()->Unit,fg:Color,muted:Color,surface:Color,modifier:Modifier=Modifier) {
    Column(modifier.fillMaxSize().padding(14.dp)) {
        Text(chat.name,color=fg,fontSize=22.sp,fontWeight=FontWeight.Bold); Text("Демонстрационный чат · не VK",color=muted,fontSize=11.sp)
        LazyColumn(Modifier.weight(1f).fillMaxWidth(),contentPadding=PaddingValues(vertical=14.dp),verticalArrangement=Arrangement.spacedBy(8.dp)) { items(messages){m-> Row(Modifier.fillMaxWidth(),horizontalArrangement=Arrangement.End){Surface(color=surface,shape=RoundedCornerShape(16.dp)){Text(m,color=fg,modifier=Modifier.padding(12.dp))}} } }
        Row(verticalAlignment=Alignment.CenterVertically,horizontalArrangement=Arrangement.spacedBy(8.dp)) { OutlinedTextField(draft,onDraft,modifier=Modifier.weight(1f),placeholder={Text("Сообщение")},singleLine=true); IconButton(onClick=onSend){Icon(Icons.Default.Send,"Отправить",tint=Violet)} }
    }
}
@Composable private fun MediaScreen(enabled:Boolean,fg:Color,muted:Color,surface:Color,modifier:Modifier=Modifier) {
    Column(modifier.fillMaxSize().padding(18.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
        Text("Медиа",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold)
        InfoCard("Медиатека","В автономной сборке нет подключения к VK и реальных медиафайлов.",surface,fg,muted)
        InfoCard("Сохранение файлов",if(enabled)"Настройка сохранения включена. Загрузка станет доступна после подключения разрешённых источников." else "Сохранение выключено в настройках.",surface,fg,muted)
        InfoCard("Ограничения","Приложение не обходит приватность, DRM и ограничения владельцев контента.",surface,fg,muted)
    }
}
@Composable private fun ProfileScreen(name:String,status:String,count:Int,fg:Color,muted:Color,surface:Color,onEdit:()->Unit,onSaved:()->Unit,modifier:Modifier=Modifier) {
    Column(modifier.fillMaxSize().padding(18.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
        Text("Профиль",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold)
        Card(shape=RoundedCornerShape(22.dp),colors=CardDefaults.cardColors(containerColor=surface)){Column(Modifier.fillMaxWidth().padding(20.dp),horizontalAlignment=Alignment.CenterHorizontally,verticalArrangement=Arrangement.spacedBy(8.dp)){Avatar("NF",76);Text(name,color=fg,fontSize=22.sp,fontWeight=FontWeight.Bold);Text(status,color=muted);Text("$count публикаций в демо-ленте",color=muted,fontSize=12.sp);Button(onClick=onEdit,colors=ButtonDefaults.buttonColors(containerColor=Violet)){Text("Редактировать профиль")}}}
        QuickTile("Избранное","Сохранённые публикации",Icons.Default.Bookmarks,surface,fg,muted,onSaved)
        InfoCard("Аккаунт VK","Не подключён. Этот профиль существует только внутри приложения.",surface,fg,muted)
    }
}
@Composable private fun SettingsScreen(fg:Color,muted:Color,surface:Color,compact:Boolean,quiet:Boolean,previews:Boolean,hideStories:Boolean,hideRecs:Boolean,saveMedia:Boolean,onAppearance:()->Unit,onPrivacy:()->Unit,onSearch:()->Unit,onCompact:(Boolean)->Unit,onQuiet:(Boolean)->Unit,onPreviews:(Boolean)->Unit,onHideStories:(Boolean)->Unit,onHideRecs:(Boolean)->Unit,onSaveMedia:(Boolean)->Unit,modifier:Modifier=Modifier) {
    LazyColumn(modifier.fillMaxSize(),contentPadding=PaddingValues(18.dp),verticalArrangement=Arrangement.spacedBy(11.dp)) {
        item { Text("Ещё",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold); Text("Настрой приложение под себя",color=muted) }
        item { QuickTile("Поиск","Поиск по демо-публикациям и чатам",Icons.Default.Search,surface,fg,muted,onSearch) }
        item { QuickTile("Оформление","Тёмная тема и плотность интерфейса",Icons.Default.Palette,surface,fg,muted,onAppearance) }
        item { QuickTile("Приватность","Что приложение делает локально",Icons.Default.Shield,surface,fg,muted,onPrivacy) }
        item { Text("ЛЕНТА",color=Violet,fontSize=11.sp,fontWeight=FontWeight.Bold) }
        item { SettingToggle("Скрывать истории","Скрывает демонстрационный блок",hideStories,onHideStories,surface,fg,muted) }
        item { SettingToggle("Скрывать рекомендации","Скрывает блок рекомендаций",hideRecs,onHideRecs,surface,fg,muted) }
        item { Text("УВЕДОМЛЕНИЯ",color=Violet,fontSize=11.sp,fontWeight=FontWeight.Bold) }
        item { SettingToggle("Тихий режим","Локальная настройка интерфейса",quiet,onQuiet,surface,fg,muted) }
        item { SettingToggle("Предпросмотр сообщений","Показывать текст в списке чатов",previews,onPreviews,surface,fg,muted) }
        item { Text("ПРОЧЕЕ",color=Violet,fontSize=11.sp,fontWeight=FontWeight.Bold) }
        item { SettingToggle("Компактный интерфейс","Уменьшенные отступы",compact,onCompact,surface,fg,muted) }
        item { SettingToggle("Разрешить сохранение медиа","Настройка для будущей функции",saveMedia,onSaveMedia,surface,fg,muted) }
        item { InfoCard("VK No Feelings · 0.3.0","Независимый неофициальный клиент. Сейчас работает в автономном режиме.",surface,fg,muted) }
    }
}
@Composable private fun SearchScreen(query:String,onQuery:(String)->Unit,posts:SnapshotStateList<Post>,chats:SnapshotStateList<Chat>,fg:Color,muted:Color,surface:Color,modifier:Modifier=Modifier) {
    val matches=posts.filter{it.text.contains(query,true)||it.author.contains(query,true)}
    Column(modifier.fillMaxSize().padding(16.dp),verticalArrangement=Arrangement.spacedBy(12.dp)) {
        Text("Поиск",color=fg,fontSize=28.sp,fontWeight=FontWeight.Bold)
        OutlinedTextField(query,onQuery,modifier=Modifier.fillMaxWidth(),placeholder={Text("Публикации и авторы")},singleLine=true,leadingIcon={Icon(Icons.Default.Search,null)})
        if(query.isBlank()) Text("Начни вводить запрос. Поиск работает по локальным демо-данным.",color=muted,fontSize=12.sp)
        else {
            Text("ПУБЛИКАЦИИ · ${matches.size}",color=Violet,fontWeight=FontWeight.Bold,fontSize=11.sp)
            matches.forEach { Text("${it.author}: ${it.text}",color=fg,fontSize=13.sp,modifier=Modifier.padding(vertical=5.dp)) }
            Text("ЧАТЫ · ${chats.count{it.name.contains(query,true)}}",color=Violet,fontWeight=FontWeight.Bold,fontSize=11.sp)
            chats.filter{it.name.contains(query,true)}.forEach{Text(it.name,color=fg)}
        }
    }
}
@Composable private fun SettingsDetail(title:String,fg:Color,muted:Color,surface:Color,content:@Composable ColumnScope.()->Unit) {
    Column(Modifier.fillMaxSize().padding(18.dp),verticalArrangement=Arrangement.spacedBy(12.dp),content=content)
}
@Composable private fun SettingToggle(title:String,subtitle:String,checked:Boolean,onChange:(Boolean)->Unit,surface:Color,fg:Color,muted:Color) {
    Card(shape=RoundedCornerShape(17.dp),colors=CardDefaults.cardColors(containerColor=surface)){Row(Modifier.fillMaxWidth().padding(14.dp),verticalAlignment=Alignment.CenterVertically){Column(Modifier.weight(1f)){Text(title,color=fg,fontWeight=FontWeight.SemiBold);Text(subtitle,color=muted,fontSize=11.sp)};Switch(checked,onChange)}}
}
@Composable private fun InfoCard(title:String,body:String,surface:Color,fg:Color,muted:Color) {
    Card(shape=RoundedCornerShape(18.dp),colors=CardDefaults.cardColors(containerColor=surface)){Column(Modifier.fillMaxWidth().padding(16.dp),verticalArrangement=Arrangement.spacedBy(6.dp)){Text(title,color=fg,fontWeight=FontWeight.Bold);Text(body,color=muted,fontSize=12.sp,lineHeight=18.sp)}}
}
@Composable private fun QuickTile(title:String,subtitle:String,icon:androidx.compose.ui.graphics.vector.ImageVector,surface:Color,fg:Color,muted:Color,onClick:()->Unit) {
    Card(onClick=onClick,shape=RoundedCornerShape(17.dp),colors=CardDefaults.cardColors(containerColor=surface)){Row(Modifier.fillMaxWidth().padding(15.dp),verticalAlignment=Alignment.CenterVertically){Icon(icon,null,tint=Violet,modifier=Modifier.size(24.dp));Spacer(Modifier.width(12.dp));Column(Modifier.weight(1f)){Text(title,color=fg,fontWeight=FontWeight.SemiBold);Text(subtitle,color=muted,fontSize=11.sp)};Icon(Icons.Default.ChevronRight,null,tint=muted)}}
}
@Composable private fun Avatar(text:String,size:Int) {
    Box(Modifier.size(size.dp).clip(CircleShape).background(Violet),contentAlignment=Alignment.Center){Text(text,color=Color.White,fontWeight=FontWeight.Black,fontSize=(size/2.6).sp)}
}
