package dev.meloda.fast.network.service.users

import dev.meloda.fast.common.AppConstants

object UsersUrls {
    const val GET_BY_ID = "${AppConstants.URL_API}/users.get"
    const val GET_FOLLOWERS = "${AppConstants.URL_API}/users.getFollowers"
    const val SEARCH = "${AppConstants.URL_API}/users.search"
    const val GET_SUBSCRIPTIONS = "${AppConstants.URL_API}/users.getSubscriptions"
}
