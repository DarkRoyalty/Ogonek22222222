package dev.meloda.fast.data

import dev.meloda.fast.data.UserConfig.currentUserId
import dev.meloda.fast.model.api.domain.VkContactDomain
import dev.meloda.fast.model.api.domain.VkConvo
import dev.meloda.fast.model.api.domain.VkGroupDomain
import dev.meloda.fast.model.api.domain.VkMessage
import dev.meloda.fast.model.api.domain.VkUser
import kotlin.math.abs

/**
 * In-memory cache partitioned by the currently authenticated VK account.
 *
 * Numeric VK entity IDs are not globally unique across account contexts in
 * this application: conversation IDs and message IDs in particular can
 * collide. Pairing every key with the account ID prevents accidental reuse
 * after account switching. Persistent Room caches are migrated separately.
 */
object VkMemoryCache {
    private val users = HashMap<Pair<Long, Long>, VkUser>()
    private val groups = HashMap<Pair<Long, Long>, VkGroupDomain>()
    private val messages = HashMap<Pair<Long, Long>, VkMessage>()
    private val convos = HashMap<Pair<Long, Long>, VkConvo>()
    private val contacts = HashMap<Pair<Long, Long>, VkContactDomain>()

    private fun scoped(id: Long): Pair<Long, Long> = currentUserId to id

    @Synchronized
    fun clear() {
        users.clear()
        groups.clear()
        messages.clear()
        convos.clear()
        contacts.clear()
    }

    @Synchronized
    fun clearAccount(accountId: Long) {
        users.keys.removeAll { it.first == accountId }
        groups.keys.removeAll { it.first == accountId }
        messages.keys.removeAll { it.first == accountId }
        convos.keys.removeAll { it.first == accountId }
        contacts.keys.removeAll { it.first == accountId }
    }

    @Synchronized
    fun appendUsers(values: List<VkUser>) {
        values.forEach { users[scoped(it.id)] = it }
    }

    @Synchronized
    fun appendGroups(values: List<VkGroupDomain>) {
        values.forEach { groups[scoped(abs(it.id))] = it }
    }

    @Synchronized
    fun appendMessages(values: List<VkMessage>) {
        values.forEach { messages[scoped(it.id)] = it }
    }

    @Synchronized
    fun appendConvos(values: List<VkConvo>) {
        values.forEach { convos[scoped(it.id)] = it }
    }

    @Synchronized
    fun appendContacts(values: List<VkContactDomain>) {
        values.forEach { contacts[scoped(it.userId)] = it }
    }

    @Synchronized
    operator fun set(userid: Long, user: VkUser) {
        users[scoped(userid)] = user
    }

    @Synchronized
    operator fun set(groupId: Long, group: VkGroupDomain) {
        groups[scoped(groupId)] = group
    }

    @Synchronized
    operator fun set(messageId: Long, message: VkMessage) {
        messages[scoped(messageId)] = message
    }

    @Synchronized
    operator fun set(convoId: Long, convo: VkConvo) {
        convos[scoped(convoId)] = convo
    }

    @Synchronized
    operator fun set(contactId: Long, contact: VkContactDomain) {
        contacts[scoped(contactId)] = contact
    }

    @Synchronized
    fun getUser(id: Long): VkUser? = users[scoped(id)]

    fun getUsers(vararg ids: Long): List<VkUser> = getUsers(ids.toList())

    @Synchronized
    fun getUsers(ids: List<Long>): List<VkUser> = ids.mapNotNull { users[scoped(it)] }

    @Synchronized
    fun getGroup(id: Long): VkGroupDomain? = groups[scoped(id)]

    fun getGroups(vararg ids: Long): List<VkGroupDomain> = getGroups(ids.toList())

    @Synchronized
    fun getGroups(ids: List<Long>): List<VkGroupDomain> = ids.mapNotNull { groups[scoped(it)] }

    @Synchronized
    fun getMessage(id: Long): VkMessage? = messages[scoped(id)]

    fun getMessages(vararg ids: Long): List<VkMessage> = getMessages(ids.toList())

    @Synchronized
    fun getMessages(ids: List<Long>): List<VkMessage> = ids.mapNotNull { messages[scoped(it)] }

    @Synchronized
    fun getConvo(id: Long): VkConvo? = convos[scoped(id)]

    fun getConvos(vararg ids: Long): List<VkConvo> = getConvos(ids.toList())

    @Synchronized
    fun getConvos(ids: List<Long>): List<VkConvo> = ids.mapNotNull { convos[scoped(it)] }

    @Synchronized
    fun getContact(id: Long): VkContactDomain? = contacts[scoped(id)]

    fun getContacts(vararg ids: Long): List<VkContactDomain> = getContacts(ids.toList())

    @Synchronized
    fun getContacts(ids: List<Long>): List<VkContactDomain> = ids.mapNotNull { contacts[scoped(it)] }
}
