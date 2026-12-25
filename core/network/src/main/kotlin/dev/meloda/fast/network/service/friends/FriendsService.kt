package dev.meloda.fast.network.service.friends
import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.data.FriendStatusData
import dev.meloda.fast.model.api.responses.FriendsUsersResponse
import dev.meloda.fast.model.api.responses.FriendsDeleteResponse
import dev.meloda.fast.model.api.responses.GetFriendsResponse
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST
interface FriendsService {
 @FormUrlEncoded @POST(FriendsUrls.ARE_FRIENDS) suspend fun areFriends(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<List<FriendStatusData>>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.GET_MUTUAL) suspend fun getMutual(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<List<Long>>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.GET_REQUESTS) suspend fun getRequests(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<FriendsUsersResponse>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.GET_SUGGESTIONS) suspend fun getSuggestions(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<FriendsUsersResponse>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.ADD) suspend fun add(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<Int>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.DELETE) suspend fun delete(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<FriendsDeleteResponse>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.GET) suspend fun getFriends(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<GetFriendsResponse>,RestApiError>
 @FormUrlEncoded @POST(FriendsUrls.GET_ONLINE) suspend fun getOnlineFriends(@FieldMap params:Map<String,String>):ApiResult<ApiResponse<List<Long>>,RestApiError>
}