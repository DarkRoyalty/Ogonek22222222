#!/usr/bin/env python3
"""Fix VK sign-in completion and localize/restyle the 2FA screen."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")

def replace_once(relative: str, old: str, new: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected exactly one patch anchor, got {count}: {old[:120]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")

vm = "feature/auth/src/main/kotlin/dev/meloda/fast/auth/login/LoginViewModel.kt"
replace_once(vm, "import kotlinx.coroutines.flow.map\n",
    "import kotlinx.coroutines.flow.map\nimport kotlinx.coroutines.flow.first\nimport kotlinx.coroutines.withTimeoutOrNull\n")

old_profile = """                        loadUserByIdUseCase(
                            userId = userId,
                            fields = VkConstants.USER_FIELDS,
                            nomCase = null
                        ).listenValue(viewModelScope) { state ->
                            state.processState(
                                any = {
                                    screenState.updateValue { copy(isLoading = false) }
                                },
                                error = ::parseError,
                                success = { user ->
                                    if (user == null) {
                                        setDialog(LoginDialog.Error())
                                    } else {
                                        screenState.updateValue { copy(login = "", password = "") }
                                        screenEffect.tryEmit(
                                            LoginEffect.Navigate(
                                                LoginNavigationIntent.Main
                                            )
                                        )
                                    }
                                }
                            )
                        }
"""
new_profile = """                        val profileState = withTimeoutOrNull(30_000L) {
                            loadUserByIdUseCase(
                                userId = userId,
                                fields = VkConstants.USER_FIELDS,
                                nomCase = null
                            ).first { it !is State.Loading }
                        }

                        if (profileState == null) {
                            screenState.updateValue { copy(isLoading = false) }
                            setDialog(
                                LoginDialog.Error(
                                    errorText = "VK не ответил при загрузке профиля. Проверьте интернет и повторите вход."
                                )
                            )
                            return@launch
                        }

                        profileState.processState(
                            any = {
                                screenState.updateValue { copy(isLoading = false) }
                            },
                            error = { error ->
                                logger.error(this::class, "loadUserByIdUseCase(): ERROR: ${error}")
                                screenState.updateValue { copy(isLoading = false) }
                                when (error) {
                                    is State.Error.OAuthError -> parseError(error)
                                    is State.Error.ApiError -> setDialog(
                                        LoginDialog.Error(
                                            errorText = "Ошибка VK ${error.errorCode}: ${error.errorMessage}"
                                        )
                                    )
                                    State.Error.ConnectionError -> setDialog(
                                        LoginDialog.Error(
                                            errorText = "Нет соединения с VK. Проверьте интернет и повторите вход."
                                        )
                                    )
                                    State.Error.UnknownError, State.Error.InternalError -> setDialog(
                                        LoginDialog.Error(
                                            errorText = "VK вернул неизвестную ошибку при загрузке профиля. Попробуйте позже."
                                        )
                                    )
                                }
                            },
                            success = { user ->
                                if (user == null) {
                                    setDialog(
                                        LoginDialog.Error(
                                            errorText = "VK не вернул данные профиля. Попробуйте войти ещё раз."
                                        )
                                    )
                                } else {
                                    screenState.updateValue { copy(login = "", password = "") }
                                    screenEffect.tryEmit(
                                        LoginEffect.Navigate(LoginNavigationIntent.Main)
                                    )
                                }
                            }
                        )
"""
replace_once(vm, old_profile, new_profile)

route = "feature/auth/src/main/kotlin/dev/meloda/fast/auth/validation/presentation/ValidationScreen.kt"
replace_once(route,
"""            viewModel.onNavigatedToLogin()

            val code = screenState.code
""",
"""            // Read the code before clearing the validation screen state.
            val code = screenState.code
            viewModel.onNavigatedToLogin()
""")
replacements = [
    ('"SMS with the code is sent to ${screenState.phoneMask}"', '"Код подтверждения отправлен на ${screenState.phoneMask}"'),
    ('"Enter the code from the code generator application"', '"Введите код из приложения-аутентификатора"'),
    ('"Two-Factor\\nAuthentication"', '"Подтверждение входа"'),
    ('"Can resend after ${screenState.delayTime} seconds"', '"Повторный запрос будет доступен через ${screenState.delayTime} сек."'),
    ('text = "Cancel"', 'text = "Назад"'),
    ('contentDescription = "Close icon"', 'contentDescription = "Назад"'),
    ('label = { Text(text = "Code") }', 'label = { Text(text = "Код подтверждения") }'),
    ('placeholder = { Text(text = "Code") }', 'placeholder = { Text(text = "Введите шестизначный код") }'),
    ('TextFieldErrorText(text = "Field must not be empty")', 'TextFieldErrorText(text = "Введите код подтверждения")'),
    ('text = "Request SMS"', 'text = "Запросить SMS"'),
    ('contentDescription = "SMS icon"', 'contentDescription = "Запросить SMS"'),
]
for old, new in replacements:
    replace_once(route, old, new)

replace_once(route,
"""                AnimatedVisibility(
                    visible = true,
                ) {
                    ExtendedFloatingActionButton(
""",
"""                AnimatedVisibility(
                    visible = canResendSms,
                ) {
                    ExtendedFloatingActionButton(
""")

print("Auth fixes applied: preserve 2FA code during navigation, bound profile loading, and localize the validation UI.")
