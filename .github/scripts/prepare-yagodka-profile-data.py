#!/usr/bin/env python3
"""Load real public VK profile fields, profile photos and friend avatars."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else "vendor/fast-messenger")


def replace_once(relative: str, old: str, new: str, label: str) -> None:
    path = root / relative
    source = path.read_text(encoding="utf-8")
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{relative}: expected one {label} anchor, found {count}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


# Extend the existing users.get fields list; do not introduce a second users.get.
replace_once(
    "core/common/src/main/kotlin/dev/meloda/fast/common/VkConstants.kt",
    '''    const val USER_FIELDS =
        "photo_50,photo_100,photo_200,photo_400_orig,status,screen_name,online_info,last_seen,verified,sex,bdate"
''',
    '''    const val USER_FIELDS =
        "photo_50,photo_100,photo_200,photo_400_orig,status,screen_name,online_info,last_seen,verified,sex,bdate"

    const val PROFILE_USER_FIELDS =
        "$USER_FIELDS,counters,city,career,friend_status"
''',
    "profile users.get fields"
)

# Parse the optional public users.get fields without changing the persisted user entity.
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkUserData.kt",
    '''    @Json(name = "bdate") val birthday: String?
    //...other fields
) {''',
    '''    @Json(name = "bdate") val birthday: String?,
    @Json(name = "counters") val counters: Counters? = null,
    @Json(name = "city") val city: City? = null,
    @Json(name = "career") val career: List<Career>? = null,
    @Json(name = "status") val status: String? = null,
    @Json(name = "cover") val cover: Cover? = null,
    @Json(name = "friend_status") val friendStatus: Int? = null
) {''',
    "VkUserData profile fields"
)
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkUserData.kt",
    '''    @JsonClass(generateAdapter = true)
    data class LastSeen(
        @Json(name = "platform") val platform: Int?,
        @Json(name = "time") val time: Int
    )

    fun mapToDomain() = VkUser(''',
    '''    @JsonClass(generateAdapter = true)
    data class LastSeen(
        @Json(name = "platform") val platform: Int?,
        @Json(name = "time") val time: Int
    )

    @JsonClass(generateAdapter = true)
    data class Counters(
        @Json(name = "friends") val friends: Int?,
        @Json(name = "followers") val followers: Int?,
        @Json(name = "mutual_friends") val mutualFriends: Int?
    )

    @JsonClass(generateAdapter = true)
    data class City(
        @Json(name = "id") val id: Long?,
        @Json(name = "title") val title: String?
    )

    @JsonClass(generateAdapter = true)
    data class Career(
        @Json(name = "company") val company: String?,
        @Json(name = "position") val position: String?,
        @Json(name = "from") val from: Int?,
        @Json(name = "until") val until: Int?,
        @Json(name = "current") val current: Int?
    )

    @JsonClass(generateAdapter = true)
    data class Cover(
        @Json(name = "enabled") val enabled: Int?,
        @Json(name = "images") val images: List<CoverImage>?
    )

    @JsonClass(generateAdapter = true)
    data class CoverImage(
        @Json(name = "url") val url: String?,
        @Json(name = "width") val width: Int?,
        @Json(name = "height") val height: Int?
    )

    fun mapToDomain() = VkUser(''',
    "VkUserData profile nested models"
)
replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/data/VkUserData.kt",
    '''        lastSeenStatus = onlineInfo?.status,
        birthday = birthday
    )''',
    '''        lastSeenStatus = onlineInfo?.status,
        birthday = birthday,
        friendsCount = counters?.friends,
        mutualFriendsCount = counters?.mutualFriends,
        followersCount = counters?.followers,
        city = city?.title?.takeIf { it.isNotBlank() },
        workplace = career?.lastOrNull()?.let { entry ->
            entry.company?.takeIf { it.isNotBlank() }
                ?: entry.position?.takeIf { it.isNotBlank() }
        },
        statusText = status?.takeIf { it.isNotBlank() },
        coverUrl = cover?.images.orEmpty()
            .filter { !it.url.isNullOrBlank() }
            .maxByOrNull { (it.width ?: 0).toLong() * (it.height ?: 0).toLong() }
            ?.url,
        friendStatus = friendStatus
    )''',
    "VkUserData domain mapping"
)

replace_once(
    "core/model/src/main/kotlin/dev/meloda/fast/model/api/domain/VkUser.kt",
    '''    val lastSeenStatus: String?,
    val birthday: String?,
) {''',
    '''    val lastSeenStatus: String?,
    val birthday: String?,
    val friendsCount: Int? = null,
    val mutualFriendsCount: Int? = null,
    val followersCount: Int? = null,
    val city: String? = null,
    val workplace: String? = null,
    val statusText: String? = null,
    val coverUrl: String? = null,
    val friendStatus: Int? = null
) {''',
    "VkUser optional profile fields"
)

# Add the public photos.get endpoint to the already registered PhotosService.
replace_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/photos/PhotoUrls.kt",
    '''    const val GET_MESSAGES_UPLOAD_SERVER = "${AppConstants.URL_API}/photos.getMessagesUploadServer"
''',
    '''    const val GET_MESSAGES_UPLOAD_SERVER = "${AppConstants.URL_API}/photos.getMessagesUploadServer"
    const val GET_PROFILE_PHOTOS = "${AppConstants.URL_API}/photos.get"
''',
    "photos.get endpoint"
)
replace_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/photos/PhotosService.kt",
    '''import dev.meloda.fast.model.api.responses.PhotosGetMessagesUploadServerResponse
''',
    '''import dev.meloda.fast.model.api.responses.PhotosGetMessagesUploadServerResponse
import dev.meloda.fast.model.api.responses.PhotosGetResponse
''',
    "photos.get response import"
)
replace_once(
    "core/network/src/main/kotlin/dev/meloda/fast/network/service/photos/PhotosService.kt",
    '''interface PhotosService {

    @FormUrlEncoded
    @POST(PhotoUrls.GET_MESSAGES_UPLOAD_SERVER)''',
    '''interface PhotosService {

    @FormUrlEncoded
    @POST(PhotoUrls.GET_PROFILE_PHOTOS)
    suspend fun getProfilePhotos(
        @FieldMap map: Map<String, String>
    ): ApiResult<ApiResponse<PhotosGetResponse>, RestApiError>

    @FormUrlEncoded
    @POST(PhotoUrls.GET_MESSAGES_UPLOAD_SERVER)''',
    "PhotosService photos.get method"
)

response_path = root / "core/model/src/main/kotlin/dev/meloda/fast/model/api/responses/PhotosGetResponse.kt"
response_path.write_text("""package dev.meloda.fast.model.api.responses

import com.squareup.moshi.Json
import com.squareup.moshi.JsonClass
import dev.meloda.fast.model.api.data.VkPhotoData

@JsonClass(generateAdapter = true)
data class PhotosGetResponse(
    @Json(name = "count") val count: Int,
    @Json(name = "items") val items: List<VkPhotoData>
)
""", encoding="utf-8")

# Profile uses the existing registered PhotosService for the public photos.get call.
replace_once(
    "feature/profile/build.gradle.kts",
    '''    implementation(projects.core.model)
    implementation(projects.core.ui)
''',
    '''    implementation(projects.core.model)
    implementation(projects.core.network)
    implementation(projects.core.ui)
''',
    "profile network dependency"
)

# Reuse the already registered FriendsUseCase (friends.get) and PhotosService.
view_model = "feature/profile/src/main/kotlin/dev/meloda/fast/profile/ProfileViewModel.kt"
replace_once(
    view_model,
    '''import dev.meloda.fast.domain.GetLocalUserByIdUseCase
import dev.meloda.fast.domain.LoadUserByIdUseCase
''',
    '''import com.slack.eithernet.successOrElse
import dev.meloda.fast.domain.FriendsUseCase
import dev.meloda.fast.domain.GetLocalUserByIdUseCase
import dev.meloda.fast.domain.LoadUserByIdUseCase
import dev.meloda.fast.network.service.photos.PhotosService
import kotlinx.coroutines.launch
''',
    "ProfileViewModel API imports"
)
replace_once(
    view_model,
    '''    private val getLocalUserByIdUseCase: GetLocalUserByIdUseCase,
    private val loadUserByIdUseCase: LoadUserByIdUseCase,
    private val logger: FastLogger
''',
    '''    private val getLocalUserByIdUseCase: GetLocalUserByIdUseCase,
    private val loadUserByIdUseCase: LoadUserByIdUseCase,
    private val friendsUseCase: FriendsUseCase,
    private val photosService: PhotosService,
    private val logger: FastLogger
''',
    "ProfileViewModel dependencies"
)
replace_once(
    view_model,
    '''            fields = VkConstants.USER_FIELDS,
            nomCase = null
''',
    '''            fields = VkConstants.PROFILE_USER_FIELDS,
            nomCase = null
''',
    "existing users.get profile fields"
)
replace_once(
    view_model,
    '''                        old.copy(
                            avatarUrl = user.photo200,
                            fullName = user.fullName,
                            online = user.onlineStatus.isOnline(),
                            userId = user.id,
                            birthday = user.birthday,
                            onlineLabel = profileOnlineLabel(user),
                            friendsCount = user.friendsCount,
                            mutualFriendsCount = user.mutualFriendsCount,
                            followersCount = user.followersCount,
                            city = user.city,
                            workplace = user.workplace,
                            statusText = user.statusText,
                            coverUrl = user.coverUrl,
                            friendStatus = user.friendStatus,
                            isFriend = user.friendStatus?.let { it == 3 }
                        )
                    }
''',
    '''                        old.copy(
                            avatarUrl = user.photo200,
                            fullName = user.fullName,
                            friendsCount = user.friendsCount,
                            mutualFriendsCount = user.mutualFriendsCount,
                            followersCount = user.followersCount,
                            city = user.city,
                            workplace = user.workplace,
                            statusText = user.statusText,
                            coverUrl = user.coverUrl,
                            friendStatus = user.friendStatus,
                            isFriend = user.friendStatus?.let { it == 3 },
                            online = user.onlineStatus.isOnline()
                        )
                    }
                    loadProfileExtras(user.id)
''',
    "ProfileViewModel users.get profile mapping"
)

anchor = '''    private fun emit(state: ProfileScreenState) {
'''
extra = '''    private fun loadProfileExtras(userId: Long) {
        // friends.get is already part of the public FriendsUseCase and returns real VK avatars.
        friendsUseCase.getFriends(count = 5, offset = 0).listenValue(viewModelScope) { state ->
            state.processState(
                error = { },
                success = { friends ->
                    screenState.setValue { old ->
                        old.copy(friendAvatars = friends.mapNotNull { it.photo100 }.take(5))
                    }
                }
            )
        }

        // photos.get is a public VK API method; absent/denied albums leave the grid empty.
        viewModelScope.launch {
            runCatching {
                photosService.getProfilePhotos(
                    mapOf(
                        "owner_id" to userId.toString(),
                        "album_id" to "profile",
                        "count" to "6",
                        "photo_sizes" to "1"
                    )
                ).successOrElse { failure ->
                    throw IllegalStateException(failure.toString())
                }.requireResponse().items.mapNotNull { photo ->
                    photo.sizes.maxByOrNull { size ->
                        size.width.toLong() * size.height.toLong()
                    }?.url?.takeIf { it.isNotBlank() }
                }.take(6)
            }.onSuccess { urls ->
                screenState.setValue { old -> old.copy(photos = urls) }
            }.onFailure { error ->
                logger.debug(this@ProfileViewModel::class, "Profile photos unavailable: ${error.message}")
            }
        }
    }

'''
replace_once(view_model, anchor, extra + anchor, "ProfileViewModel extra public API loaders")

print("Profile data integration prepared: extended users.get, existing friends.get, and public photos.get.")
