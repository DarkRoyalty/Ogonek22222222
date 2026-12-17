package com.vknofeelings.app

import androidx.compose.ui.test.assertExists
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performTextInput
import org.junit.Rule
import org.junit.Test

class ClientScreensTest {
    @get:Rule
    val composeRule = createAndroidComposeRule<MainActivity>()

    private fun enterGuestMode() {
        composeRule.onNodeWithText("Продолжить без авторизации").performClick()
        composeRule.waitForIdle()
    }

    @Test
    fun mainNavigationOpensEveryPrimaryScreen() {
        enterGuestMode()
        composeRule.onNodeWithText("Всё своё.\nБез лишнего.").assertExists()

        composeRule.onNodeWithText("Лента").performClick()
        composeRule.onNodeWithText("Публикации сохраняются на устройстве").assertExists()

        composeRule.onNodeWithText("Сообщения").performClick()
        composeRule.onNodeWithText("Локальная история переписок").assertExists()

        composeRule.onNodeWithText("Сервисы").performClick()
        composeRule.onNodeWithText("Медиа").assertExists()

        composeRule.onNodeWithText("Профиль").performClick()
        composeRule.onNodeWithText("Локальный профиль этого устройства").assertExists()

        composeRule.onNodeWithText("Настройки").performClick()
        composeRule.onNodeWithText("Параметры сохраняются на устройстве").assertExists()
    }

    @Test
    fun guestCanCreateAndPersistLocalPostDuringAppSession() {
        enterGuestMode()
        composeRule.onNodeWithText("Лента").performClick()
        composeRule.onNodeWithContentDescription("Создать запись").performClick()
        composeRule.onNodeWithText("О чём хотите рассказать?").performTextInput("Тестовая локальная публикация")
        composeRule.onNodeWithText("Сохранить").performClick()
        composeRule.onNodeWithText("Тестовая локальная публикация").assertExists()
    }

    @Test
    fun guestCanOpenLocalConversation() {
        enterGuestMode()
        composeRule.onNodeWithText("Сообщения").performClick()
        composeRule.onNodeWithText("Избранное").performClick()
        composeRule.onNodeWithText("локальная переписка").assertExists()
    }
}