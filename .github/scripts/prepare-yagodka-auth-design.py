#!/usr/bin/env python3
"""Install the branded YAGODKA NEXT VK sign-in and two-factor screens."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

# Canonical YAGODKA uses the official VK WebView session; do not overwrite
# the retired Fast Messenger password-auth screens or inject legacy state fields.
canonical_entry = root / "app/src/main/java/com/vknofeelings/app/MainActivity.kt"
if canonical_entry.is_file():
    print("Skipping retired Fast Messenger password-auth UI for canonical YAGODKA.")
    raise SystemExit(0)

login = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
login.write_text(r'''package dev.meloda.fast.auth.login.presentation

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Intent
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.ArrowForward
import androidx.compose.material.icons.outlined.Lock
import androidx.compose.material.icons.outlined.Person
import androidx.compose.material.icons.outlined.Visibility
import androidx.compose.material.icons.outlined.VisibilityOff
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardActions
import androidx.compose.ui.text.input.KeyboardOptions
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.net.toUri
import dev.meloda.fast.auth.login.model.LoginDialog
import dev.meloda.fast.auth.login.model.LoginIntent
import dev.meloda.fast.auth.login.model.LoginScreenState
import dev.meloda.fast.ui.components.MaterialDialog

@Composable
fun LoginRoute(
    handleIntent: (LoginIntent) -> Unit,
    screenState: LoginScreenState
) {
    BackHandler(enabled = !screenState.showLogo) {
        handleIntent(LoginIntent.Back)
    }
    LoginScreen(handleIntent = handleIntent, screenState = screenState)
    HandleDialogs(
        screenState = screenState,
        onDismissed = { handleIntent(LoginIntent.Dialog.Dismiss) }
    )
}

@Composable
private fun YagodkaBerryMark(modifier: Modifier = Modifier.size(190.dp)) {
    Canvas(modifier = modifier) {
        val w = size.width
        val h = size.height
        val leafLeft = Path().apply {
            moveTo(w * 0.47f, h * 0.34f)
            quadraticTo(w * 0.18f, h * 0.04f, w * 0.16f, h * 0.18f)
            quadraticTo(w * 0.20f, h * 0.37f, w * 0.47f, h * 0.45f)
            close()
        }
        val leafRight = Path().apply {
            moveTo(w * 0.53f, h * 0.34f)
            quadraticTo(w * 0.82f, h * 0.04f, w * 0.84f, h * 0.18f)
            quadraticTo(w * 0.80f, h * 0.37f, w * 0.53f, h * 0.45f)
            close()
        }
        drawCircle(
            brush = Brush.radialGradient(
                colors = listOf(Color(0x66FF4DB8), Color(0x228A35FF), Color.Transparent),
                center = Offset(w * 0.5f, h * 0.58f),
                radius = w * 0.62f
            ),
            radius = w * 0.62f,
            center = Offset(w * 0.5f, h * 0.58f)
        )
        drawPath(leafLeft, Brush.linearGradient(listOf(Color(0xFFE3A6FF), Color(0xFF8A35FF))))
        drawPath(leafRight, Brush.linearGradient(listOf(Color(0xFFFFB3E3), Color(0xFFB238F5))))
        val berryBrush = Brush.radialGradient(
            colors = listOf(Color(0xFFF9D8FF), Color(0xFFB238F5), Color(0xFF7020B5), Color(0xFF350B62)),
            center = Offset(w * 0.38f, h * 0.52f),
            radius = w * 0.30f
        )
        drawCircle(berryBrush, radius = w * 0.19f, center = Offset(w * 0.37f, h * 0.57f))
        drawCircle(
            Brush.radialGradient(
                colors = listOf(Color(0xFFFFD6F1), Color(0xFFFF4DB8), Color(0xFF8A35FF), Color(0xFF350B62)),
                center = Offset(w * 0.64f, h * 0.52f),
                radius = w * 0.30f
            ),
            radius = w * 0.19f,
            center = Offset(w * 0.63f, h * 0.57f)
        )
        drawCircle(
            Brush.radialGradient(
                colors = listOf(Color(0xFFEED0FF), Color(0xFF9D35E8), Color(0xFF4A147F)),
                center = Offset(w * 0.50f, h * 0.72f),
                radius = w * 0.30f
            ),
            radius = w * 0.19f,
            center = Offset(w * 0.50f, h * 0.72f)
        )
        drawCircle(Color.White.copy(alpha = 0.52f), radius = w * 0.025f, center = Offset(w * 0.31f, h * 0.51f))
        drawCircle(Color.White.copy(alpha = 0.42f), radius = w * 0.022f, center = Offset(w * 0.57f, h * 0.51f))
        drawCircle(Color.White.copy(alpha = 0.38f), radius = w * 0.020f, center = Offset(w * 0.44f, h * 0.66f))
        drawLine(Color(0xFFFFB3E3), Offset(w * 0.13f, h * 0.48f), Offset(w * 0.13f, h * 0.58f), w * 0.012f)
        drawLine(Color(0xFFFFB3E3), Offset(w * 0.08f, h * 0.53f), Offset(w * 0.18f, h * 0.53f), w * 0.012f)
        drawLine(Color(0xFFE3A6FF), Offset(w * 0.84f, h * 0.30f), Offset(w * 0.84f, h * 0.39f), w * 0.012f)
        drawLine(Color(0xFFE3A6FF), Offset(w * 0.795f, h * 0.345f), Offset(w * 0.885f, h * 0.345f), w * 0.012f)
    }
}

@Composable
fun LoginScreen(
    handleIntent: (LoginIntent) -> Unit,
    screenState: LoginScreenState
) {
    val context = LocalContext.current
    val focusManager = LocalFocusManager.current
    val berry = Color(0xFFB238F5)
    val panel = Color(0xE6120B1D)
    val brightText = Color(0xFFFFF5FF)
    val mutedText = Color(0xFFD4C3E5)

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(Brush.verticalGradient(listOf(Color(0xFF08050E), Color(0xFF170B29), Color(0xFF08050E))))
            .imePadding()
    ) {
        Canvas(modifier = Modifier.fillMaxSize()) {
            drawCircle(
                Brush.radialGradient(listOf(Color(0x88FF2EAA), Color.Transparent), center = Offset(size.width * 0.50f, size.height * 0.34f), radius = size.width * 0.82f),
                radius = size.width * 0.82f,
                center = Offset(size.width * 0.50f, size.height * 0.34f)
            )
            drawCircle(
                Brush.radialGradient(listOf(Color(0x668A35FF), Color.Transparent), center = Offset(size.width * 0.95f, size.height * 0.88f), radius = size.width * 0.58f),
                radius = size.width * 0.58f,
                center = Offset(size.width * 0.95f, size.height * 0.88f)
            )
        }

        if (screenState.showLogo) {
            Column(
                modifier = Modifier.fillMaxSize().statusBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 28.dp, vertical = 24.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Spacer(Modifier.height(12.dp))
                Surface(modifier = Modifier.size(76.dp), shape = CircleShape, color = Color(0xFF0077FF)) {
                    Box(contentAlignment = Alignment.Center) {
                        Text("VK", color = Color.White, style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Black)
                    }
                }
                Spacer(Modifier.height(18.dp))
                Text("Ягодка NEXT", color = brightText, style = MaterialTheme.typography.displayLarge, fontWeight = FontWeight.Bold, letterSpacing = 1.2.sp)
                Spacer(Modifier.height(8.dp))
                Text(
                    "Твой мир. Твои возможности. ♡",
                    color = mutedText,
                    style = MaterialTheme.typography.titleMedium,
                    textAlign = TextAlign.Center,
                    lineHeight = MaterialTheme.typography.titleMedium.lineHeight
                )
                Spacer(Modifier.height(48.dp))
                Button(
                    onClick = { handleIntent(LoginIntent.SignInButtonClick) },
                    modifier = Modifier.fillMaxWidth().height(56.dp).testTag("sing_in_fab"),
                    shape = RoundedCornerShape(18.dp),
                    elevation = ButtonDefaults.buttonElevation(defaultElevation = 12.dp, pressedElevation = 16.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = berry, contentColor = Color.White)
                ) {
                    Text("Войти", fontWeight = FontWeight.Bold)
                }
                TextButton(onClick = { handleIntent(LoginIntent.SignInButtonClick) }, modifier = Modifier.padding(top = 8.dp)) {
                    Text("Другой аккаунт", color = Color(0xFFFF5BBE))
                }
                Spacer(Modifier.height(22.dp))
                Text("Ягодка NEXT", color = Color(0xFFFF62C8), style = MaterialTheme.typography.labelSmall, fontWeight = FontWeight.SemiBold, letterSpacing = 2.sp)
            }
        } else {
            Column(
                modifier = Modifier.fillMaxSize().statusBarsPadding().verticalScroll(rememberScrollState()).padding(horizontal = 22.dp, vertical = 24.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
                verticalArrangement = Arrangement.Center
            ) {
                Text("Ягодка NEXT", color = Color(0xFFFF62C8), style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                Spacer(Modifier.height(18.dp))
                Surface(modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(28.dp), color = panel, tonalElevation = 1.dp, shadowElevation = 20.dp, border = BorderStroke(1.dp, Color(0xCCB84BFF))) {
                    Column(modifier = Modifier.padding(22.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                        Text("С возвращением ♡", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.ExtraBold, color = brightText)
                        Text("Войдите в свой аккаунт VK, чтобы продолжить.", style = MaterialTheme.typography.bodyMedium, color = mutedText)
                        OutlinedTextField(
                            value = screenState.login,
                            onValueChange = { handleIntent(LoginIntent.LoginInputChange(it)) },
                            modifier = Modifier.fillMaxWidth(),
                            label = { Text("Email или телефон") },
                            leadingIcon = { Icon(Icons.Outlined.Person, contentDescription = null) },
                            singleLine = true,
                            isError = screenState.loginError,
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email, imeAction = ImeAction.Next)
                        )
                        if (screenState.loginError) Text("Укажите телефон или e-mail.", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                        OutlinedTextField(
                            value = screenState.password,
                            onValueChange = { handleIntent(LoginIntent.PasswordInputChange(it)) },
                            modifier = Modifier.fillMaxWidth(),
                            label = { Text("Пароль") },
                            leadingIcon = { Icon(Icons.Outlined.Lock, contentDescription = null) },
                            trailingIcon = {
                                IconButton(onClick = { handleIntent(LoginIntent.PasswordVisibilityButtonClick) }) {
                                    Icon(if (screenState.passwordVisible) Icons.Outlined.VisibilityOff else Icons.Outlined.Visibility, contentDescription = if (screenState.passwordVisible) "Скрыть пароль" else "Показать пароль")
                                }
                            },
                            singleLine = true,
                            isError = screenState.passwordError,
                            visualTransformation = if (screenState.passwordVisible) VisualTransformation.None else PasswordVisualTransformation(),
                            keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password, imeAction = ImeAction.Go),
                            keyboardActions = KeyboardActions(onGo = {
                                focusManager.clearFocus()
                                handleIntent(LoginIntent.PasswordFieldGoKeyClick)
                            })
                        )
                        if (screenState.passwordError) Text("Введите пароль.", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                        Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.End) {
                            TextButton(onClick = {
                                runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, "https://vk.com/restore".toUri())) }
                            }) { Text("Забыли?", color = Color(0xFFFF5BBE)) }
                        }
                        Button(
                            onClick = {
                                if (!screenState.isLoading) {
                                    focusManager.clearFocus()
                                    handleIntent(LoginIntent.SignInButtonClick)
                                }
                            },
                            modifier = Modifier.fillMaxWidth().height(54.dp).testTag("sing_in_fab"),
                            enabled = !screenState.isLoading,
                            shape = RoundedCornerShape(17.dp),
                            elevation = ButtonDefaults.buttonElevation(defaultElevation = 10.dp, pressedElevation = 14.dp),
                            colors = ButtonDefaults.buttonColors(containerColor = berry, contentColor = Color.White)
                        ) {
                            if (screenState.isLoading) {
                                CircularProgressIndicator(strokeWidth = 2.dp, modifier = Modifier.height(20.dp), color = Color.White)
                                Spacer(Modifier.width(8.dp))
                                Text("Выполняется вход…")
                            } else {
                                Text("Войти", fontWeight = FontWeight.Bold)
                                Spacer(Modifier.width(8.dp))
                                Icon(Icons.Outlined.ArrowForward, contentDescription = null)
                            }
                        }
                        TextButton(
                            onClick = {
                                runCatching { context.startActivity(Intent(Intent.ACTION_VIEW, "https://vk.com/join".toUri())) }
                            },
                            modifier = Modifier.fillMaxWidth()
                        ) { Text("Зарегистрироваться", color = Color(0xFFFF5BBE)) }
                        if (screenState.authStage.isNotBlank() && screenState.isLoading) {
                            Text(
                                text = when (screenState.authStage) {
                                    "silent_token_request" -> "Связываемся с VK…"
                                    "anonymous_token_request", "silent_token_exchange" -> "Защищённая авторизация…"
                                    "exchange_token_request" -> "Получаем доступ к аккаунту…"
                                    "profile_request" -> "Загружаем профиль…"
                                    else -> "Подготавливаем вход…"
                                },
                                color = mutedText,
                                style = MaterialTheme.typography.bodySmall
                            )
                        }
                        if (screenState.authStageError != null) {
                            Text("Не удалось завершить вход: \${screenState.authStageError}", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                        }
                        if (screenState.authDiagnosticsReport.isNotBlank()) {
                            TextButton(
                                onClick = {
                                    val clipboard = context.getSystemService(ClipboardManager::class.java)
                                    clipboard?.setPrimaryClip(ClipData.newPlainText("YAGODKA auth diagnostics", screenState.authDiagnosticsReport))
                                },
                                modifier = Modifier.align(Alignment.CenterHorizontally)
                            ) { Text("Скопировать диагностику входа", color = Color(0xFFFF5BBE)) }
                        }
                    }
                }
                Spacer(Modifier.height(16.dp))
                Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
                    TextButton(onClick = { context.startActivity(Intent(Intent.ACTION_VIEW, "https://vk.ru/join".toUri())) }) { Text("Создать аккаунт", color = Color(0xFFFF5BBE)) }
                    Text("·", color = mutedText)
                    TextButton(onClick = { context.startActivity(Intent(Intent.ACTION_VIEW, "https://vk.ru/restore".toUri())) }) { Text("Не помню пароль", color = Color(0xFFFF5BBE)) }
                }
                Spacer(Modifier.height(18.dp))
                Text(
                    "Продолжая, вы входите в свой аккаунт VK. Пароль обрабатывается существующим механизмом авторизации приложения.",
                    color = mutedText,
                    style = MaterialTheme.typography.bodySmall,
                    textAlign = TextAlign.Center
                )
            }
        }
    }
}

@Composable
fun HandleDialogs(
    screenState: LoginScreenState,
    onDismissed: (LoginDialog) -> Unit = {},
) {
    when (val dialog = screenState.dialog) {
        null -> Unit
        is LoginDialog.Error -> {
            MaterialDialog(
                onDismissRequest = { onDismissed(dialog) },
                title = "Не удалось войти",
                text = dialog.errorTextResId?.let { androidx.compose.ui.res.stringResource(it) }
                    ?: dialog.errorText
                    ?: "Попробуйте ещё раз.",
                confirmText = "Понятно"
            )
        }
    }
}
''', encoding="utf-8")

validation = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt"
validation.write_text(r'''package dev.meloda.fast.auth.validation.presentation

import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.outlined.ArrowBack
import androidx.compose.material.icons.outlined.Check
import androidx.compose.material.icons.outlined.Sms
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.semantics.contentType
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.autofill.ContentType
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.TextFieldValue
import androidx.compose.ui.unit.dp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import dev.meloda.fast.auth.validation.ValidationViewModel
import dev.meloda.fast.auth.validation.ValidationViewModelImpl
import dev.meloda.fast.auth.validation.model.ValidationScreenState
import dev.meloda.fast.network.ValidationType
import dev.meloda.fast.ui.components.ActionInvokeDismiss
import dev.meloda.fast.ui.components.MaterialDialog
import org.koin.androidx.compose.koinViewModel

@Composable
fun ValidationRoute(
    onBack: () -> Unit,
    onResult: (String) -> Unit,
    viewModel: ValidationViewModel = koinViewModel<ValidationViewModelImpl>()
) {
    val screenState by viewModel.screenState.collectAsStateWithLifecycle()
    val isNeedToOpenLogin by viewModel.isNeedToOpenLogin.collectAsStateWithLifecycle()
    val validationType by viewModel.validationType.collectAsStateWithLifecycle()

    LaunchedEffect(isNeedToOpenLogin) {
        if (isNeedToOpenLogin) {
            val code = screenState.code
            viewModel.onNavigatedToLogin()
            if (code == null) onBack() else onResult(code)
        }
    }

    ValidationScreen(
        screenState = screenState,
        validationType = validationType,
        onBack = onBack,
        onCodeInputChanged = viewModel::onCodeInputChanged,
        onTextFieldDoneAction = viewModel::onTextFieldDoneAction,
        onRequestSmsButtonClicked = viewModel::onRequestSmsButtonClicked,
        onDoneButtonClicked = viewModel::onDoneButtonClicked
    )
}

@Composable
fun ValidationScreen(
    screenState: ValidationScreenState = ValidationScreenState.EMPTY,
    validationType: ValidationType? = null,
    onBack: () -> Unit = {},
    onCodeInputChanged: (String) -> Unit = {},
    onTextFieldDoneAction: () -> Unit = {},
    onRequestSmsButtonClicked: () -> Unit = {},
    onDoneButtonClicked: () -> Unit = {}
) {
    val focusManager = LocalFocusManager.current
    var confirmedExit by remember { mutableStateOf(false) }
    var showExitAlert by rememberSaveable { mutableStateOf(false) }
    var code by remember { mutableStateOf(TextFieldValue(screenState.code.orEmpty())) }

    val validationText = when (validationType) {
        ValidationType.SMS, ValidationType.SMS2 -> "Код подтверждения отправлен на ${screenState.phoneMask}."
        ValidationType.APP -> "Откройте приложение-аутентификатор и введите актуальный код."
        null -> "Введите код, который VK запросил для подтверждения входа."
    }

    LaunchedEffect(confirmedExit) {
        if (confirmedExit) onBack()
    }
    BackHandler(enabled = !confirmedExit) {
        showExitAlert = true
    }

    if (showExitAlert) {
        MaterialDialog(
            onDismissRequest = { showExitAlert = false },
            title = "Прервать вход?",
            text = "Если вернуться назад, подтверждение входа будет отменено.",
            confirmAction = { confirmedExit = true },
            confirmText = "Выйти",
            cancelText = "Продолжить",
            actionInvokeDismiss = ActionInvokeDismiss.Always
        )
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .statusBarsPadding()
            .background(Brush.verticalGradient(listOf(Color(0xFF170B29), MaterialTheme.colorScheme.background)))
            .imePadding()
    ) {
        Canvas(modifier = Modifier.fillMaxSize()) {
            drawCircle(
                brush = Brush.radialGradient(
                    colors = listOf(Color(0x88FF2EAA), Color.Transparent),
                    center = Offset(size.width * 0.52f, size.height * 0.26f),
                    radius = size.width * 0.82f
                ),
                radius = size.width * 0.82f,
                center = Offset(size.width * 0.52f, size.height * 0.26f)
            )
            drawCircle(
                brush = Brush.radialGradient(
                    colors = listOf(Color(0x668A35FF), Color.Transparent),
                    center = Offset(size.width * 0.92f, size.height * 0.82f),
                    radius = size.width * 0.66f
                ),
                radius = size.width * 0.66f,
                center = Offset(size.width * 0.92f, size.height * 0.82f)
            )
        }
        Column(
            modifier = Modifier
                .fillMaxSize()
                .verticalScroll(rememberScrollState())
                .padding(horizontal = 22.dp, vertical = 24.dp),
            verticalArrangement = Arrangement.spacedBy(20.dp)
        ) {
            OutlinedButton(onClick = { showExitAlert = true }, shape = RoundedCornerShape(14.dp)) {
                Icon(Icons.Outlined.ArrowBack, contentDescription = null)
                Text("  Назад")
            }

            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("Ягодка NEXT", color = MaterialTheme.colorScheme.primary, style = MaterialTheme.typography.labelLarge, fontWeight = FontWeight.Bold)
                Text("Подтверждение\nвхода", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.ExtraBold)
                Text(validationText, style = MaterialTheme.typography.bodyLarge, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }

            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(26.dp),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surface.copy(alpha = 0.82f)),
                border = BorderStroke(1.dp, Color(0xCCB84BFF)),
                elevation = CardDefaults.cardElevation(defaultElevation = 14.dp)
            ) {
                Column(
                    modifier = Modifier.padding(20.dp),
                    verticalArrangement = Arrangement.spacedBy(14.dp)
                ) {
                Text("Защита аккаунта", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                Text("Введите шестизначный код. Не сообщайте его другим людям.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)

                OutlinedTextField(
                    value = code,
                    onValueChange = { next ->
                        if (next.text.length <= 6 && next.text.all { it.isDigit() }) {
                            code = next
                            onCodeInputChanged(next.text)
                        }
                    },
                    modifier = Modifier.fillMaxWidth().semantics { contentType = ContentType.SmsOtpCode },
                    label = { Text("Код подтверждения") },
                    placeholder = { Text("000000") },
                    singleLine = true,
                    isError = screenState.codeError,
                    keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword, imeAction = ImeAction.Done),
                    keyboardActions = KeyboardActions(onDone = {
                        focusManager.clearFocus()
                        onTextFieldDoneAction()
                    })
                )
                if (screenState.codeError) {
                    Text("Проверьте код и попробуйте ещё раз.", color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall)
                }

                Button(
                    onClick = {
                        focusManager.clearFocus()
                        onDoneButtonClicked()
                    },
                    modifier = Modifier.fillMaxWidth().height(52.dp),
                    shape = RoundedCornerShape(16.dp)
                ) {
                    Icon(Icons.Outlined.Check, contentDescription = null)
                    Text("  Подтвердить")
                }

                if (screenState.isSmsButtonVisible) {
                    OutlinedButton(
                        onClick = onRequestSmsButtonClicked,
                        modifier = Modifier.fillMaxWidth(),
                        shape = RoundedCornerShape(16.dp)
                    ) {
                        Icon(Icons.Outlined.Sms, contentDescription = null)
                        Text("  Запросить SMS")
                    }
                } else if (screenState.delayTime > 0) {
                    Text(
                        "Повторный запрос будет доступен через ${screenState.delayTime} сек.",
                        color = MaterialTheme.colorScheme.onSurfaceVariant,
                        style = MaterialTheme.typography.bodySmall
                    )
                }
            }
            }

            Spacer(Modifier.height(4.dp))
            Text(
                "Код используется только для завершения текущего входа в VK.",
                color = MaterialTheme.colorScheme.onSurfaceVariant,
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}
''', encoding="utf-8")


# The upstream auth module intentionally keeps its Compose bundle minimal.
# Add the icon artifact used by the branded screens and use the correct
# foundation.text package for keyboard actions/options.
auth_gradle = root / "feature/auth/build.gradle.kts"
gradle_text = auth_gradle.read_text(encoding="utf-8")
dependency = '    implementation("androidx.compose.material:material-icons-extended")'
if dependency not in gradle_text:
    anchor = '    implementation(platform(libs.compose.bom))'
    if anchor not in gradle_text:
        raise SystemExit("Auth Gradle dependency anchor not found")
    gradle_text = gradle_text.replace(anchor, anchor + "\n" + dependency, 1)
    auth_gradle.write_text(gradle_text, encoding="utf-8")

login_text = login.read_text(encoding="utf-8")
login_text = login_text.replace(
    "import androidx.compose.ui.text.input.KeyboardActions",
    "import androidx.compose.foundation.text.KeyboardActions"
).replace(
    "import androidx.compose.ui.text.input.KeyboardOptions",
    "import androidx.compose.foundation.text.KeyboardOptions"
)
login.write_text(login_text, encoding="utf-8")

print("YAGODKA NEXT purple-pink Neon UI sign-in and two-factor screens installed.")
