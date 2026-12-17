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
                                    is State.Error.ApiError -> "vk_code=" + error.errorCode
                                    else -> "type=" + error::class.simpleName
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
print("YAGODKA_AUTH diagnostics added. Credentials, tokens, phone numbers, and validation codes are not logged.")
