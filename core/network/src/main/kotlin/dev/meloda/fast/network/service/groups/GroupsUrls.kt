package dev.meloda.fast.network.service.groups

import dev.meloda.fast.common.AppConstants

object GroupsUrls {
    const val GET = "${AppConstants.URL_API}/groups.get"
    const val SEARCH = "${AppConstants.URL_API}/groups.search"
    const val JOIN = "${AppConstants.URL_API}/groups.join"
    const val LEAVE = "${AppConstants.URL_API}/groups.leave"
}
