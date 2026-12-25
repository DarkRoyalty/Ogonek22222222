package dev.meloda.fast.model.api.domain

data class VkSubscriptions(
    val userIds: List<Long>,
    val groupIds: List<Long>,
    val usersCount: Int,
    val groupsCount: Int
)
