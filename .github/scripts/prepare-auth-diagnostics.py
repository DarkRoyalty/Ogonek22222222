#!/usr/bin/env python3
"""Add privacy-safe, structured VK authentication diagnostics for Android Logcat."""
from pathlib import Path
import sys
root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")
path = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/LoginViewModel.kt"
source = path.read_text(encoding="utf-8")
def rep(old: str, new: str) -> None:
    global source
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"LoginViewModel.kt: expected one diagnostics anchor, found {count}: {old[:100]!r}")
    source = source.replace(old, new, 1)
rep("import android.os.Build\n", "import android.os.Build\nimport android.os.SystemClock\nimport android.util.Log\n")
rep("import dev.meloda.fast.data.State\\n", "import dev.meloda.fast.data.State\\nimport dev.meloda.fast.data.VkAuthRequestDiagnostics\\n")
rep("""    fun onValidationCodeReceived(code: String?) {
        logger.debug(this::class, "VALIDATION CODE: $code")
""", """    fun onValidationCodeReceived(code: String?) {
        Log.i("YAGODKA_AUTH", "stage=two_factor_code_received result=" + if (code.isNullOrBlank()) "empty" else "provided")
""")
rep("""        val currentState = screenState.value.copy()

        processValidation()
""", """        val authStartedAt = SystemClock.elapsedRealtime()
        fun authEvent(stage: String, result: String = "ok", detail: String? = null) {
            val elapsed = SystemClock.elapsedRealtime() - authStartedAt
            Log.i("YAGODKA_AUTH", "elapsed_ms=" + elapsed + " stage=" + stage + " result=" + result +
                (detail?.let { " detail=" + it } ?: ""))
            screenState.updateValue {
                copy(
                    authStage = stage,
                    authStageError = if (result == "error" || result == "exception" || result == "timeout" || result == "rejected") detail ?: result else null
                )
            }
        }
        authEvent("auth_start", detail = "force_sms=" + forceSms + "; has_validation_code=" + !code.isNullOrBlank())
        val currentState = screenState.value.copy()

        processValidation()
""")
rep("""        if (!validationState.value.contains(LoginValidationResult.Valid)) return

        screenState.updateValue""", """        if (!validationState.value.contains(LoginValidationResult.Valid)) {
            authEvent("input_validation", "rejected")
            return
        }
        authEvent("input_validation")

        screenState.updateValue""")
rep("        oAuthUseCase.getSilentToken(\n", "        authEvent(\"silent_token_request\")\n        oAuthUseCase.getSilentToken(\n")
rep("""                error = { error ->
                    logger.error(this::class, "getSilentToken(): ERROR: $error")
""", """                error = { error ->
                    authEvent("silent_token_request", "error", "type=" + error::class.simpleName)
                    logger.error(this::class, "getSilentToken(): ERROR: $error")
""")
rep("""                success = { response ->
                    val exceptionHandler =
                        CoroutineExceptionHandler { _, _ ->
                            screenState.updateValue { copy(isLoading = false) }
""", """                success = { response ->
                    authEvent("silent_token_request")
                    val exceptionHandler =
                        CoroutineExceptionHandler { _, throwable ->
                            authEvent("auth_pipeline", "exception", "type=" + throwable::class.simpleName)
                            screenState.updateValue { copy(isLoading = false) }
""")
rep("                        val (anonymToken) = authRepository.getAnonymToken(\n", "                        authEvent(\"anonymous_token_request\")\n                        val (anonymToken) = authRepository.getAnonymToken(\n")
rep("""                        ).success()

                        val exchangeSilentTokenResponse = authRepository.exchangeSilentToken(
""", """                        ).success()
                        authEvent("anonymous_token_request")

                        authEvent("silent_token_exchange")
                        val exchangeSilentTokenResponse = authRepository.exchangeSilentToken(
""")
rep("""                            silentUuid = response.silentTokenUuid
                        ).success()


                        val getExchangeTokenResponse =
""", """                            silentUuid = response.silentTokenUuid
                        ).success()
                        authEvent("silent_token_exchange")

                        authEvent("exchange_token_request")
                        val getExchangeTokenResponse =
""")
rep("""                                .success()

                        val exchangeToken =
""", """                                .success()
                        authEvent("exchange_token_request")

                        val exchangeToken =
""")
rep("""                        if (exchangeToken == null) {
                            screenState.updateValue""", """                        if (exchangeToken == null) {
                            authEvent("exchange_token_match", "error", "matching_user_token_missing")
                            screenState.updateValue""")
rep("""                        accountsRepository.storeAccounts(listOf(currentAccount.mapToEntity()))

                        startLongPoll()
""", """                        accountsRepository.storeAccounts(listOf(currentAccount.mapToEntity()))
                        authEvent("account_saved")

                        authEvent("longpoll_start")
                        startLongPoll()
""")
rep("                        val profileState = withTimeoutOrNull(30_000L) {\n", "                        authEvent(\"profile_request\")\n                        val profileState = withTimeoutOrNull(30_000L) {\n")
rep("""                        if (profileState == null) {
                            screenState.updateValue""", """                        if (profileState == null) {
                            authEvent("profile_request", "timeout", "timeout_ms=30000")
                            screenState.updateValue""")
old_error_line = '                                logger.error(this::class, "loadUserByIdUseCase(): ERROR: $' + '{error}")'
rep(old_error_line, """                                val safeDetail = when (error) {
                                    is State.Error.ApiError -> {
                                        val vkMessage = error.errorMessage
                                            .replace('\\n', ' ')
                                            .replace('\\r', ' ')
                                            .take(180)
                                        "vk_error=" + error.errorCode.name + "(" + error.errorCode.code + ")" +
                                            "; vk_message=" + vkMessage +
                                            "; " + VkAuthRequestDiagnostics.summary()
                                    }
                                    State.Error.ConnectionError -> "network_error; " + VkAuthRequestDiagnostics.summary()
                                    State.Error.UnknownError -> "unknown_api_error; " + VkAuthRequestDiagnostics.summary()
                                    State.Error.InternalError -> "internal_error; " + VkAuthRequestDiagnostics.summary()
                                    else -> "type=" + error::class.simpleName + "; " + VkAuthRequestDiagnostics.summary()
                                }
                                authEvent("profile_request", "error", safeDetail)
                                logger.error(this::class, "loadUserByIdUseCase(): ERROR: " + error::class.simpleName)""")
rep("""                                if (user == null) {
                                    setDialog(
""", """                                if (user == null) {
                                    authEvent("profile_response", "empty")
                                    setDialog(
""")
rep("""                                } else {
                                    screenState.updateValue { copy(login = "", password = "") }
                                    screenEffect.tryEmit(
""", """                                } else {
                                    authEvent("profile_response")
                                    authEvent("navigate_main")
                                    screenState.updateValue { copy(login = "", password = "") }
                                    screenEffect.tryEmit(
""")
path.write_text(source, encoding="utf-8")


# Show the live authentication stage directly on the login screen.
state_path = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/model/LoginScreenState.kt"
state_source = state_path.read_text(encoding="utf-8")
state_anchor = "    val dialog: LoginDialog?\n)"
state_replacement = "    val dialog: LoginDialog?,\n    val authStage: String = \"\",\n    val authStageError: String? = null\n)"
if state_source.count(state_anchor) != 1:
    raise RuntimeError("LoginScreenState.kt: expected one dialog field anchor")
state_path.write_text(state_source.replace(state_anchor, state_replacement, 1), encoding="utf-8")

screen_path = root / "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/presentation/LoginScreen.kt"
screen = screen_path.read_text(encoding="utf-8")
background_import = "import androidx.compose.foundation.background\n"
if background_import.strip() not in screen:
    screen = screen.replace("import androidx.compose.foundation.layout.Box\n", background_import + "import androidx.compose.foundation.layout.Box\n", 1)
screen_anchor = """                    AnimatedVisibility(
                        visible = screenState.passwordError,
                        label = "Password error visibility"
                    ) {
                        TextFieldErrorText(text = stringResource(id = R.string.error_empty_field))
                    }
                }
            }
"""
screen_replacement = """                    AnimatedVisibility(
                        visible = screenState.passwordError,
                        label = "Password error visibility"
                    ) {
                        TextFieldErrorText(text = stringResource(id = R.string.error_empty_field))
                    }

                    AnimatedVisibility(
                        visible = screenState.isLoading || screenState.authStageError != null,
                        label = "Authentication progress visibility"
                    ) {
                        Column(
                            modifier = Modifier
                                .fillMaxWidth()
                                .padding(top = 20.dp)
                                .clip(RoundedCornerShape(14.dp))
                                .background(MaterialTheme.colorScheme.surfaceVariant)
                                .padding(16.dp)
                        ) {
                            Text(
                                text = "Вход в аккаунт VK",
                                style = MaterialTheme.typography.titleSmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            Spacer(modifier = Modifier.height(8.dp))
                            Text(
                                text = when (screenState.authStage) {
                                    "auth_start", "input_validation" -> "Проверка введённых данных"
                                    "silent_token_request" -> "Запрос авторизации VK"
                                    "anonymous_token_request" -> "Подготовка защищённого соединения"
                                    "silent_token_exchange" -> "Обмен временного ключа авторизации"
                                    "exchange_token_request" -> "Получение ключа доступа"
                                    "exchange_token_match" -> "Проверка ключа аккаунта"
                                    "account_saved" -> "Сохранение аккаунта"
                                    "longpoll_start" -> "Подключение к сообщениям VK"
                                    "profile_request" -> "Загрузка профиля VK"
                                    "profile_response" -> "Обработка профиля VK"
                                    "navigate_main" -> "Завершение входа"
                                    "auth_pipeline" -> "Обработка ответа авторизации"
                                    else -> "Подготовка входа"
                                },
                                style = MaterialTheme.typography.bodyMedium,
                                color = MaterialTheme.colorScheme.onSurfaceVariant
                            )
                            if (screenState.authStageError != null) {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(
                                    text = "Сбой на этом этапе: " + screenState.authStageError,
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.error
                                )
                            } else if (screenState.isLoading) {
                                Spacer(modifier = Modifier.height(6.dp))
                                Text(
                                    text = "Пожалуйста, подождите…",
                                    style = MaterialTheme.typography.bodySmall,
                                    color = MaterialTheme.colorScheme.onSurfaceVariant
                                )
                            }
                        }
                    }
                }
            }
"""
if screen.count(screen_anchor) != 1:
    raise RuntimeError("LoginScreen anchor missing or ambiguous")
screen_path.write_text(screen.replace(screen_anchor,screen_replacement,1),encoding="utf-8")


# Add a copyable, privacy-safe diagnostic report to the login progress panel.
state_source = state_path.read_text(encoding="utf-8")
state_field = '    val authStageError: String? = null\n)'
if state_source.count(state_field) != 1:
    raise RuntimeError("LoginScreenState.kt: diagnostics report field anchor missing")
state_path.write_text(state_source.replace(
    state_field,
    '    val authStageError: String? = null,\n    val authDiagnosticsReport: String = ""\n)',
    1
), encoding="utf-8")

# Collect only stage names, outcomes, elapsed time and safe error identifiers.
source = path.read_text(encoding="utf-8")
source = source.replace(
    '        fun authEvent(stage: String, result: String = "ok", detail: String? = null) {',
    '        val authReportEvents = mutableListOf<String>()\n        fun authEvent(stage: String, result: String = "ok", detail: String? = null) {',
    1
)
source = source.replace(
    '            Log.i("YAGODKA_AUTH", "elapsed_ms=" + elapsed + " stage=" + stage + " result=" + result +',
    '            authReportEvents.add("+" + elapsed + "ms | " + stage + " | " + result + (detail?.let { " | " + it } ?: ""))\n            Log.i("YAGODKA_AUTH", "elapsed_ms=" + elapsed + " stage=" + stage + " result=" + result +',
    1
)
source = source.replace(
    '                    authStageError = if (result == "error" || result == "exception" || result == "timeout" || result == "rejected") detail ?: result else null\n',
    '                    authStageError = if (result == "error" || result == "exception" || result == "timeout" || result == "rejected") detail ?: result else null,\n                    authDiagnosticsReport = authReportEvents.joinToString(" / ")\n',
    1
)
path.write_text(source, encoding="utf-8")

# Instrument the interceptor without logging URL query values or credentials.
interceptor_path = root / "core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt"
interceptor = interceptor_path.read_text(encoding="utf-8")
if 'YAGODKA_AUTH_INTERCEPTOR' not in interceptor:
    interceptor = interceptor.replace(
        'import okhttp3.Interceptor\n',
        'import android.util.Log\nimport okhttp3.Interceptor\n',
        1
    )
    interceptor = interceptor.replace(
        '        val builder = chain.request().url.newBuilder()',
        '        val originalRequest = chain.request()\n        val tokenPresent = UserConfig.accessToken.isNotBlank()\n        Log.i("YAGODKA_AUTH_INTERCEPTOR", "host=" + originalRequest.url.host + " path=" + originalRequest.url.encodedPath + " stored_token_present=" + tokenPresent)\n        val builder = originalRequest.url.newBuilder()',
        1
    )
    interceptor = interceptor.replace(
        '        return chain.proceed(chain.request().newBuilder().apply { url(builder.build()) }.build())',
        '        val finalRequest = originalRequest.newBuilder().apply { url(builder.build()) }.build()\n        Log.i("YAGODKA_AUTH_INTERCEPTOR", "request_token_parameter_present=" + (finalRequest.url.queryParameter("access_token")?.isNotBlank() == true))\n        return chain.proceed(finalRequest)',
        1
    )
    interceptor_path.write_text(interceptor, encoding="utf-8")

# Fix VK access-token query encoding. OkHttp addQueryParameter() performs
# percent-encoding itself; URLEncoder here double-encodes the token and VK
# rejects the resulting credential with ACCESS_DENIED.
interceptor_path = root / "core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt"
interceptor = interceptor_path.read_text(encoding="utf-8")
encoded_token = 'URLEncoder.encode(UserConfig.accessToken, "utf-8")'
if interceptor.count(encoded_token) != 1:
    raise RuntimeError("AccessTokenInterceptor.kt: expected one encoded access-token expression")
interceptor = interceptor.replace(encoded_token, "UserConfig.accessToken", 1)
interceptor = interceptor.replace("import java.net.URLEncoder\\n", "")
interceptor_path.write_text(interceptor, encoding="utf-8")

# Add a one-tap copy action beside the visible failure details.
screen = screen_path.read_text(encoding="utf-8")
if "import android.content.ClipData\n" not in screen:
    screen = screen.replace(
        "import android.content.Intent\n",
        "import android.content.ClipData\nimport android.content.ClipboardManager\nimport android.content.Intent\n",
        1
    )
# Add a one-tap copy action below the password field; this screen has no inline API-error Text.
if "import android.content.ClipData\n" not in screen:
    screen = screen.replace(
        "import android.content.Intent\n",
        "import android.content.ClipData\nimport android.content.ClipboardManager\nimport android.content.Intent\n",
        1
    )
button_anchor = """                    AnimatedVisibility(
                        visible = screenState.passwordError,
                        label = "Password error visibility"
                    ) {
                        TextFieldErrorText(text = stringResource(id = R.string.error_empty_field))
                    }
"""
if screen.count(button_anchor) != 1:
    raise RuntimeError("LoginScreen.kt: password field anchor missing or ambiguous")
screen = screen.replace(
    button_anchor,
    button_anchor + """                    AnimatedVisibility(
                        visible = screenState.authDiagnosticsReport.isNotBlank(),
                        label = "Authentication diagnostics copy visibility"
                    ) {
                        TextButton(onClick = {
                            val clipboard = context.getSystemService(ClipboardManager::class.java)
                            clipboard?.setPrimaryClip(
                                ClipData.newPlainText(
                                    "YAGODKA auth diagnostics",
                                    screenState.authDiagnosticsReport
                                )
                            )
                        }) {
                            Text("Скопировать диагностику входа")
                        }
                    }
""",
    1
)
screen_path.write_text(screen, encoding="utf-8")


# Capture request metadata for users.get only. Never store or log credential values.
interceptor_path = root / "core/data/src/main/kotlin/dev/meloda/fast/data/AccessTokenInterceptor.kt"
interceptor_source = """package dev.meloda.fast.data

import android.os.SystemClock
import okhttp3.Interceptor
import okhttp3.Request
import okhttp3.Response
import java.io.IOException

object VkAuthRequestDiagnostics {
    @Volatile private var host: String = "not_recorded"
    @Volatile private var path: String = "not_recorded"
    @Volatile private var method: String = "not_recorded"
    @Volatile private var tokenParameterPresent: Boolean = false
    @Volatile private var tokenInjected: Boolean = false
    @Volatile private var httpStatus: Int = -1
    @Volatile private var elapsedMs: Long = -1
    @Volatile private var transportError: String = "none"

    fun recordRequest(request: Request, injected: Boolean) {
        host = request.url.host
        path = request.url.encodedPath
        method = request.method
        tokenParameterPresent = request.url.queryParameter("access_token")?.isNotBlank() == true
        tokenInjected = injected
        httpStatus = -1
        elapsedMs = -1
        transportError = "none"
    }

    fun recordResponse(status: Int, elapsed: Long) {
        httpStatus = status
        elapsedMs = elapsed
    }

    fun recordFailure(type: String, elapsed: Long) {
        transportError = type.take(60)
        elapsedMs = elapsed
    }

    fun summary(): String =
        "request_host=" + host +
            "; request_path=" + path +
            "; request_method=" + method +
            "; token_parameter_present=" + tokenParameterPresent +
            "; token_injected=" + tokenInjected +
            "; http_status=" + httpStatus +
            "; request_elapsed_ms=" + elapsedMs +
            "; transport_error=" + transportError
}

class AccessTokenInterceptor : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val original = chain.request()
        val isProfileRequest = original.url.encodedPath.endsWith("/users.get")
        val builder = original.url.newBuilder()
        val hadToken = original.url.queryParameter("access_token") != null
        val storedTokenPresent = UserConfig.accessToken.isNotBlank()

        if (!hadToken && storedTokenPresent) {
            builder.addQueryParameter("access_token", UserConfig.accessToken)
        }

        val request = original.newBuilder().url(builder.build()).build()
        if (!isProfileRequest) return chain.proceed(request)

        VkAuthRequestDiagnostics.recordRequest(
            request = request,
            injected = !hadToken && storedTokenPresent
        )
        val startedAt = SystemClock.elapsedRealtime()
        return try {
            chain.proceed(request).also { response ->
                VkAuthRequestDiagnostics.recordResponse(
                    response.code,
                    SystemClock.elapsedRealtime() - startedAt
                )
            }
        } catch (error: IOException) {
            VkAuthRequestDiagnostics.recordFailure(
                error::class.simpleName ?: "IOException",
                SystemClock.elapsedRealtime() - startedAt
            )
            throw error
        }
    }
}
"""
interceptor_path.write_text(interceptor_source, encoding="utf-8")
