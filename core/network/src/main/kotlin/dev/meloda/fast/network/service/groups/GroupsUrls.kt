package dev.meloda.fast.network.service.groups
import dev.meloda.fast.common.AppConstants
object GroupsUrls {
 const val GET_BY_ID="${AppConstants.URL_API}/groups.getById"
 const val GET_MEMBERS="${AppConstants.URL_API}/groups.getMembers"
 const val SEARCH="${AppConstants.URL_API}/groups.search"
 const val IS_MEMBER="${AppConstants.URL_API}/groups.isMember"
 const val JOIN="${AppConstants.URL_API}/groups.join"
 const val LEAVE="${AppConstants.URL_API}/groups.leave"
}