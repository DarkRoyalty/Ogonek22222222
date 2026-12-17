package com.vknofeelings.app

import androidx.compose.ui.test.assertExists
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onNodeWithTag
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
        composeRule.onNodeWithText("Всё важное рядом").assertExists()

        composeRule.onNodeWithTag("nav_feed").performClick()
        composeRule.onNodeWithText("Публикации сохраняются на устройстве").assertExists()

        composeRule.onNodeWithTag("nav_messages").performClick()
        composeRule.onNodeWithText("Локальная история переписок").assertExists()

        composeRule.onNodeWithTag("nav_home").performClick()
        composeRule.onNodeWithText("Медиа").performClick()
        composeRule.onNodeWithText("Медиа").assertExists()
        composeRule.onNodeWithText("Добавить файл").assertExists()
        composeRule.onNodeWithContentDescription("Поиск").performClick()
        composeRule.onNodeWithText("По локальным публикациям и файлам").assertExists()
        composeRule.onNodeWithContentDescription("Назад").performClick()

        composeRule.onNodeWithTag("nav_profile").performClick()
        composeRule.onNodeWithText("Локальный профиль").assertExists()
        composeRule.onNodeWithText("Изменить профиль").performClick()
        composeRule.onNodeWithText("Редактировать профиль").assertExists()
        composeRule.onNodeWithText("Отмена").performClick()

        composeRule.onNodeWithContentDescription("Настройки").performClick()
        composeRule.onNodeWithText("Параметры сохраняются на устройстве").assertExists()
    }

    @Test
    fun guestCanCreateAndPersistLocalPostDuringAppSession() {
        enterGuestMode()
        composeRule.onNodeWithTag("nav_feed").performClick()
        composeRule.onNodeWithContentDescription("Создать запись").performClick()
        composeRule.onNodeWithText("О чём хотите рассказать?").performTextInput("Тестовая локальная публикация")
        composeRule.onNodeWithText("Сохранить").performClick()
        composeRule.onNodeWithText("Тестовая локальная публикация").assertExists()
        composeRule.activityRule.scenario.recreate()
        composeRule.waitForIdle()
        enterGuestMode()
        composeRule.onNodeWithTag("nav_feed").performClick()
        composeRule.onNodeWithText("Тестовая локальная публикация").assertExists()
    }

    @Test
    fun guestCanOpenLocalConversation() {
        enterGuestMode()
        composeRule.onNodeWithTag("nav_messages").performClick()
        composeRule.onNodeWithText("Избранное").performClick()
        composeRule.onNodeWithText("локальная переписка").assertExists()
    }
}