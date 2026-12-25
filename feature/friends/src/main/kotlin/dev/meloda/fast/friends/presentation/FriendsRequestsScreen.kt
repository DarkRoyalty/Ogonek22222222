package dev.meloda.fast.friends.presentation

import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.meloda.fast.friends.FriendsViewModel
import dev.meloda.fast.friends.model.FriendsRequestsMode

@Composable
fun FriendsRequestsScreen(
    viewModel: FriendsViewModel,
    onPhotoClicked: (String) -> Unit,
    onMessageClicked: (Long) -> Unit
) {
    val state by viewModel.requestsState.collectAsStateWithLifecycle()
    LaunchedEffect(Unit) { viewModel.onRequestsModeChanged(FriendsRequestsMode.INCOMING) }

    Column(Modifier.fillMaxSize().padding(horizontal = 12.dp)) {
        Row(
            Modifier.fillMaxWidth().padding(vertical = 10.dp),
            horizontalArrangement = Arrangement.spacedBy(6.dp)
        ) {
            listOf(
                FriendsRequestsMode.INCOMING to "Входящие",
                FriendsRequestsMode.OUTGOING to "Исходящие",
                FriendsRequestsMode.SUGGESTIONS to "Рекомендации"
            ).forEach { (mode, title) ->
                OutlinedButton(
                    onClick = { viewModel.onRequestsModeChanged(mode) },
                    enabled = state.mode != mode,
                    modifier = Modifier.weight(1f)
                ) { Text(title, maxLines = 1) }
            }
        }

        when {
            state.isLoading && state.users.isEmpty() -> CircularProgressIndicator(
                modifier = Modifier.align(Alignment.CenterHorizontally),
                color = MaterialTheme.colorScheme.primary
            )
            state.errorMessage != null && state.users.isEmpty() -> Text(
                text = "Не удалось загрузить список: " + state.errorMessage,
                color = MaterialTheme.colorScheme.error,
                modifier = Modifier.padding(16.dp)
            )
            state.users.isEmpty() -> Text(
                text = when (state.mode) {
                    FriendsRequestsMode.INCOMING -> "Входящих заявок нет"
                    FriendsRequestsMode.OUTGOING -> "Исходящих заявок нет"
                    FriendsRequestsMode.SUGGESTIONS -> "Рекомендаций пока нет"
                },
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                modifier = Modifier.padding(16.dp)
            )
            else -> LazyColumn(
                modifier = Modifier.weight(1f),
                verticalArrangement = Arrangement.spacedBy(14.dp)
            ) {
                items(state.users, key = { it.userId }) { user ->
                    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
                        FriendItem(
                            friend = user,
                            maxLines = 2,
                            onPhotoClicked = onPhotoClicked,
                            onMessageClicked = onMessageClicked
                        )
                        Row(
                            modifier = Modifier.fillMaxWidth().padding(start = 78.dp, end = 12.dp),
                            horizontalArrangement = Arrangement.spacedBy(8.dp)
                        ) {
                            when (state.mode) {
                                FriendsRequestsMode.INCOMING -> {
                                    OutlinedButton(onClick = { viewModel.onAcceptRequest(user.userId) }) {
                                        Text("Принять")
                                    }
                                    OutlinedButton(onClick = { viewModel.onDismissRequest(user.userId) }) {
                                        Text("Отклонить")
                                    }
                                }
                                FriendsRequestsMode.OUTGOING -> {
                                    OutlinedButton(onClick = { viewModel.onDismissRequest(user.userId) }) {
                                        Text("Отменить заявку")
                                    }
                                }
                                FriendsRequestsMode.SUGGESTIONS -> {
                                    OutlinedButton(onClick = { viewModel.onAcceptRequest(user.userId) }) {
                                        Text("Добавить")
                                    }
                                }
                            }
                        }
                    }
                }
                item { Spacer(Modifier.height(12.dp)) }
            }
        }
        if (state.isLoading && state.users.isNotEmpty()) {
            CircularProgressIndicator(
                modifier = Modifier.align(Alignment.CenterHorizontally).padding(8.dp),
                color = MaterialTheme.colorScheme.primary
            )
        }
    }
}
