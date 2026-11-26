package com.example.photoviewer

import com.google.gson.annotations.SerializedName

// QODER-ADD: F1 realtime event pushed by the WebSocket relay
// `class` is a Kotlin keyword, so it is mapped from the JSON field name.
data class RealtimeEvent(
    val type: String? = null,
    val event: String? = null,
    val image_id: Int? = null,
    val post_id: Int? = null,
    val title: String? = null,
    val text: String? = null,
    @SerializedName("class") val className: String? = null,
    val conf: Double? = null,
    val bbox: List<Double>? = null,
    val image_url: String? = null,
    val owner_tag: String? = null,
    val ts: String? = null,
    val service_recv_ts: String? = null,
    val service_latency_ms: Double? = null,
    val username: String? = null,
    val events: List<RealtimeEvent>? = null,
    val reason: String? = null
)