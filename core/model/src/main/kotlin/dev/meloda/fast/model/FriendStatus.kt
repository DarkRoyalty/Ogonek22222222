package dev.meloda.fast.model

data class FriendStatus(
    val userId: Long,
    /** 0 = not friends, 1 = outgoing request, 2 = incoming request, 3 = friends. */
    val status: Int,
    val requestMessage: String? = null,
    val readState: Int? = null
) {
    init {
        require(userId > 0L)
        require(status in 0..3)
    }
}
