package dev.meloda.fast.model.api.requests

data class GroupsGetByIdRequest(val groupIds:List<String>,val fields:String?=null) {
 init { require(groupIds.isNotEmpty());require(groupIds.size<=500);require(groupIds.all{it.isNotBlank()&&it.length<=100}) }
 val map get()=buildMap { put("group_ids",groupIds.distinct().joinToString(","));fields?.takeIf{it.isNotBlank()}?.let{put("fields",it)} }
}
data class GroupsGetMembersRequest(val groupId:Long,val count:Int=100,val offset:Int=0,val sort:String="id_asc",val fields:String) {
 init { require(groupId>0L);require(count in 1..1000);require(offset>=0);require(sort in setOf("id_asc","id_desc","time_asc","time_desc"));require(fields.isNotBlank()) }
 val map get()=mapOf("group_id" to groupId.toString(),"count" to count.toString(),"offset" to offset.toString(),"sort" to sort,"fields" to fields)
}
data class GroupsSearchRequest(val query:String,val count:Int=30,val offset:Int=0,val type:String?=null,val cityId:Long?=null,val countryId:Long?=null) {
 init { require(query.isNotBlank()&&query.length<=200);require(count in 1..1000);require(offset>=0);require(type==null||type in setOf("group","page","event"));require(cityId==null||cityId>=0L);require(countryId==null||countryId>=0L) }
 val map get()=buildMap { put("q",query.trim());put("count",count.toString());put("offset",offset.toString());type?.let{put("type",it)};cityId?.let{put("city_id",it.toString())};countryId?.let{put("country_id",it.toString())} }
}
data class GroupsIsMemberRequest(val groupId:Long,val userId:Long?=null,val userIds:List<Long>?=null) {
 init { require(groupId>0L);require(userId==null||userId>0L);require(userIds==null||(userIds.isNotEmpty()&&userIds.size<=500&&userIds.all{it>0L}));require(userId!=null||userIds!=null) }
 val map get()=buildMap { put("group_id",groupId.toString());userId?.let{put("user_id",it.toString())};userIds?.let{put("user_ids",it.distinct().joinToString(","))} }
}
data class GroupsJoinRequest(val groupId: Long, val notSure: Boolean? = null) {
    init { require(groupId > 0L) }
    val map get() = buildMap { put("group_id", groupId.toString()); notSure?.let { put("not_sure", if (it) "1" else "0") } }
}
data class GroupsLeaveRequest(val groupId: Long) {
    init { require(groupId > 0L) }
    val map get() = mapOf("group_id" to groupId.toString())
}
