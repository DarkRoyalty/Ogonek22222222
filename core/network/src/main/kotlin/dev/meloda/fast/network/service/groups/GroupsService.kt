package dev.meloda.fast.network.service.groups
import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.data.VkGroupData
import dev.meloda.fast.model.api.responses.GroupsGetMembersResponse
import dev.meloda.fast.model.api.responses.GroupsSearchResponse
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST
interface GroupsService {
 @FormUrlEncoded @POST(GroupsUrls.GET_BY_ID) suspend fun getById(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<List<VkGroupData>>,RestApiError>
 @FormUrlEncoded @POST(GroupsUrls.GET_MEMBERS) suspend fun getMembers(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<GroupsGetMembersResponse>,RestApiError>
 @FormUrlEncoded @POST(GroupsUrls.SEARCH) suspend fun search(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<GroupsSearchResponse>,RestApiError>
 @FormUrlEncoded @POST(GroupsUrls.IS_MEMBER) suspend fun isMember(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<Int>,RestApiError>
 @FormUrlEncoded @POST(GroupsUrls.JOIN) suspend fun join(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<Int>,RestApiError>
 @FormUrlEncoded @POST(GroupsUrls.LEAVE) suspend fun leave(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<Int>,RestApiError>
}