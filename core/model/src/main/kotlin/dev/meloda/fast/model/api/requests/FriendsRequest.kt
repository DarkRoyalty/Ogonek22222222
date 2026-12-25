package dev.meloda.fast.model.api.requests

data class FriendsGetRequestsRequest(val count:Int=100,val offset:Int=0,val outgoing:Boolean=false,val fields:String,val needMutual:Boolean=false,val needViewed:Boolean=false) {
 init { require(count in 1..1000); require(offset>=0); require(fields.isNotBlank()) }
 val map get()=mapOf("count" to count.toString(),"offset" to offset.toString(),"out" to if(outgoing)"1" else "0","extended" to "1","need_mutual" to if(needMutual)"1" else "0","need_viewed" to if(needViewed)"1" else "0","fields" to fields)
}
data class FriendsGetSuggestionsRequest(val count:Int=30,val offset:Int=0,val filter:String?=null,val fields:String) {
 init { require(count in 1..500); require(offset>=0); require(filter==null || filter in setOf("mutual","contacts","mutual_contacts")); require(fields.isNotBlank()) }
 val map get()=buildMap { put("count",count.toString());put("offset",offset.toString());put("fields",fields);filter?.let{put("filter",it)} }
}
data class GetFriendsRequest(val order:String?,val count:Int?,val offset:Int?,val fields:String?,val extended:Boolean?) {
 val map get()=mutableMapOf<String,String>().apply { order?.let{this["order"]=it};count?.let{this["count"]=it.toString()};offset?.let{this["offset"]=it.toString()};fields?.let{this["fields"]=it};extended?.let{this["extended"]=it.toString()} }
}
data class GetOnlineFriendsRequest(val order:String?,val count:Int?,val offset:Int?) {
 val map get()=mutableMapOf<String,String>().apply { order?.let{this["order"]=it};count?.let{this["count"]=it.toString()};offset?.let{this["offset"]=it.toString()} }
}
data class FriendsAreFriendsRequest(val userIds:List<Long>,val needSign:Boolean=false) {
 init { require(userIds.isNotEmpty());require(userIds.size<=1000);require(userIds.all{it>0L}) }
 val map get()=mapOf("user_ids" to userIds.distinct().joinToString(","),"need_sign" to if(needSign)"1" else "0")
}
data class FriendsGetMutualRequest(val sourceUid:Long,val targetUid:Long,val order:String?=null,val count:Int=100,val offset:Int=0) {
 init { require(sourceUid>0L);require(targetUid>0L);require(order==null||order in setOf("hints","random"));require(count in 1..1000);require(offset>=0) }
 val map get()=buildMap { put("source_uid",sourceUid.toString());put("target_uid",targetUid.toString());order?.let{put("order",it)};put("count",count.toString());put("offset",offset.toString()) }
}
data class FriendsAddRequest(val userId: Long, val text: String? = null) {
    init { require(userId > 0L); require(text == null || text.length <= 500) }
    val map get() = buildMap { put("user_id", userId.toString()); text?.let { put("text", it) } }
}
data class FriendsDeleteRequest(val userId: Long) {
    init { require(userId > 0L) }
    val map get() = mapOf("user_id" to userId.toString())
}
