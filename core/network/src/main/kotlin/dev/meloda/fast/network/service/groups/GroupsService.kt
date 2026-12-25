package dev.meloda.fast.network.service.groups

import com.slack.eithernet.ApiResult
import dev.meloda.fast.model.api.responses.GetGroupsResponse
import dev.meloda.fast.network.ApiResponse
import dev.meloda.fast.network.RestApiError
import retrofit2.http.FieldMap
import retrofit2.http.FormUrlEncoded
import retrofit2.http.POST

interface GroupsService {
    @FormUrlEncoded
    @POST(GroupsUrls.GET)
    suspend fun getGroups(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<GetGroupsResponse>, RestApiError>

    @FormUrlEncoded
    @POST(GroupsUrls.SEARCH)
    suspend fun searchGroups(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<GetGroupsResponse>, RestApiError>

    @FormUrlEncoded
    @POST(GroupsUrls.JOIN)
    suspend fun joinGroup(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Int>, RestApiError>

    @FormUrlEncoded
    @POST(GroupsUrls.LEAVE)
    suspend fun leaveGroup(
        @FieldMap params: Map<String, String>
    ): ApiResult<ApiResponse<Int>, RestApiError>
}
