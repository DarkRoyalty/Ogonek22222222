package dev.meloda.fast.network.service.friends

import dev.meloda.fast.common.AppConstants

object FriendsUrls {
    const val GET = "${AppConstants.URL_API}/friends.get"
    const val GET_ONLINE = "${AppConstants.URL_API}/friends.getOnline"
    const val ARE_FRIENDS = "${AppConstants.URL_API}/friends.areFriends"
    const val GET_MUTUAL = "${AppConstants.URL_API}/friends.getMutual"
}
