package dev.meloda.fast.data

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

    private fun scoped(id: Long): Pair<Long, Long>? = AccountSessionContext.processActiveAccountId
        .takeIf { it > 0L }
        ?.let { it to id }

    private fun scoped(accountId: Long, id: Long): Pair<Long, Long> {
        require(accountId > 0L) { "accountId must be positive" }
        return accountId to id
    }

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
        val accountId = AccountSessionContext.processActiveAccountId
        if (accountId > 0L) appendUsers(accountId, values)
    }

    @Synchronized
    fun appendUsers(accountId: Long, values: List<VkUser>) {
        values.forEach { users[scoped(accountId, it.id)] = it }
    }

    @Synchronized
    fun appendGroups(values: List<VkGroupDomain>) {
        val accountId = AccountSessionContext.processActiveAccountId
        if (accountId > 0L) appendGroups(accountId, values)
    }

    @Synchronized
    fun appendGroups(accountId: Long, values: List<VkGroupDomain>) {
        values.forEach { groups[scoped(accountId, abs(it.id))] = it }
    }

    @Synchronized
    fun appendMessages(values: List<VkMessage>) {
        val accountId = AccountSessionContext.processActiveAccountId
        if (accountId > 0L) appendMessages(accountId, values)
    }

    @Synchronized
    fun appendMessages(accountId: Long, values: List<VkMessage>) {
        values.forEach { messages[scoped(accountId, it.id)] = it }
    }

    @Synchronized
    fun appendConvos(values: List<VkConvo>) {
        val accountId = AccountSessionContext.processActiveAccountId
        if (accountId > 0L) appendConvos(accountId, values)
    }

    @Synchronized
    fun appendConvos(accountId: Long, values: List<VkConvo>) {
        values.forEach { convos[scoped(accountId, it.id)] = it }
    }

    @Synchronized
    fun appendContacts(values: List<VkContactDomain>) {
        val accountId = AccountSessionContext.processActiveAccountId
        if (accountId > 0L) appendContacts(accountId, values)
    }

    @Synchronized
    fun appendContacts(accountId: Long, values: List<VkContactDomain>) {
        values.forEach { contacts[scoped(accountId, it.userId)] = it }
    }

    @Synchronized
    operator fun set(userid: Long, user: VkUser) { scoped(userid)?.let { users[it] = user } }

    @Synchronized
    fun putUser(accountId: Long, id: Long, user: VkUser) { users[scoped(accountId, id)] = user }

    @Synchronized
    operator fun set(groupId: Long, group: VkGroupDomain) { scoped(abs(groupId))?.let { groups[it] = group } }

    @Synchronized
    fun putGroup(accountId: Long, id: Long, group: VkGroupDomain) { groups[scoped(accountId, id)] = group }

    @Synchronized
    operator fun set(messageId: Long, message: VkMessage) { scoped(messageId)?.let { messages[it] = message } }

    @Synchronized
    fun putMessage(accountId: Long, id: Long, message: VkMessage) { messages[scoped(accountId, id)] = message }

    @Synchronized
    operator fun set(convoId: Long, convo: VkConvo) { scoped(convoId)?.let { convos[it] = convo } }

    @Synchronized
    fun putConvo(accountId: Long, id: Long, convo: VkConvo) { convos[scoped(accountId, id)] = convo }

    @Synchronized
    operator fun set(contactId: Long, contact: VkContactDomain) { scoped(contactId)?.let { contacts[it] = contact } }

    @Synchronized
    fun putContact(accountId: Long, id: Long, contact: VkContactDomain) { contacts[scoped(accountId, id)] = contact }

    @Synchronized
    fun getUser(id: Long): VkUser? = scoped(id)?.let(users::get)

    fun getUsers(vararg ids: Long): List<VkUser> = getUsers(ids.toList())

    @Synchronized
    fun getUsers(ids: List<Long>): List<VkUser> = ids.mapNotNull { scoped(it)?.let(users::get) }

    @Synchronized
    fun getGroup(id: Long): VkGroupDomain? = scoped(abs(id))?.let(groups::get)

    fun getGroups(vararg ids: Long): List<VkGroupDomain> = getGroups(ids.toList())

    @Synchronized
    fun getGroups(ids: List<Long>): List<VkGroupDomain> = ids.mapNotNull { scoped(abs(it))?.let(groups::get) }

    @Synchronized
    fun getMessage(id: Long): VkMessage? = scoped(id)?.let(messages::get)

    fun getMessages(vararg ids: Long): List<VkMessage> = getMessages(ids.toList())

    @Synchronized
    fun getMessages(ids: List<Long>): List<VkMessage> = ids.mapNotNull { scoped(it)?.let(messages::get) }

    @Synchronized
    fun getConvo(id: Long): VkConvo? = scoped(id)?.let(convos::get)

    fun getConvos(vararg ids: Long): List<VkConvo> = getConvos(ids.toList())

    @Synchronized
    fun getConvos(ids: List<Long>): List<VkConvo> = ids.mapNotNull { scoped(it)?.let(convos::get) }

    @Synchronized
    fun getContact(id: Long): VkContactDomain? = scoped(id)?.let(contacts::get)

    fun getContacts(vararg ids: Long): List<VkContactDomain> = getContacts(ids.toList())

    @Synchronized
    fun getContacts(ids: List<Long>): List<VkContactDomain> = ids.mapNotNull { scoped(it)?.let(contacts::get) }
}
