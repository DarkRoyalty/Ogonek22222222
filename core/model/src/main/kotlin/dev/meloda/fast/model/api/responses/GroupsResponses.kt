package dev.meloda.fast.model.api.responses
import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass
import dev.meloda.fast.model.api.data.VkGroupData
import dev.meloda.fast.model.api.data.VkUserData
@JsonClass(generateAdapter=true)
data class GroupsGetByIdResponse(@Json(name="items") val items:List<VkGroupData> = emptyList())
@JsonClass(generateAdapter=true)
data class GroupsGetMembersResponse(@Json(name="count") val count:Int=0,@Json(name="items") val items:List<VkUserData> = emptyList())
@JsonClass(generateAdapter=true)
data class GroupsSearchResponse(@Json(name="count") val count:Int=0,@Json(name="items") val items:List<VkGroupData> = emptyList())
@JsonClass(generateAdapter=true)
data class GroupsIsMemberResponse(@Json(name="member") val member:Int=0,@Json(name="user_id") val userId:Long?=null)