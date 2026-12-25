package dev.meloda.fast.network.service.groups

import dev.meloda.fast.common.AppConstants

object GroupsUrls {
    const val GET_MEMBERS = "${AppConstants.URL_API}/groups.getMembers"
    const val SEARCH = "${AppConstants.URL_API}/groups.search"
    const val IS_MEMBER = "${AppConstants.URL_API}/groups.isMember"
}
