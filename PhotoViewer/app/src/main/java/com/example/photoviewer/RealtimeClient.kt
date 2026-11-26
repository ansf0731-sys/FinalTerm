package com.example.photoviewer

import android.os.Handler
import android.os.Looper
import com.google.gson.Gson
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import okhttp3.WebSocket
import okhttp3.WebSocketListener
import java.util.concurrent.TimeUnit

// QODER-ADD: F1 OkHttp WebSocket client with token auth, auto-reconnect (exponential backoff).
class RealtimeClient(
    private val token: String,
    private val wsUrl: String = BuildConfig.F1_WS_URL,
    private val listener: Listener
) {
    interface Listener {
        fun onConnected(username: String?)
        fun onEvent(event: RealtimeEvent)
        fun onDisconnected(reason: String)
        fun onAuthError(reason: String)
    }

    private val gson = Gson()
    private val mainHandler = Handler(Looper.getMainLooper())
    private val client = OkHttpClient.Builder()
        .pingInterval(20, TimeUnit.SECONDS)
        .retryOnConnectionFailure(true)
        .build()

    @Volatile
    var isConnected: Boolean = false
        private set

    private var webSocket: WebSocket? = null
    private var closedByUser = false
    private var authFailed = false
    private var attempts = 0

    fun connect() {
        if (closedByUser || authFailed) return
        val request = Request.Builder().url(wsUrl).build()
        webSocket = client.newWebSocket(request, socketListener)
    }

    fun close() {
        closedByUser = true
        isConnected = false
        mainHandler.removeCallbacksAndMessages(null)
        webSocket?.close(1000, "closed")
        webSocket = null
    }

    private fun scheduleReconnect(reason: String) {
        if (closedByUser || authFailed) return
        isConnected = false
        mainHandler.post { if (!closedByUser) listener.onDisconnected(reason) }
        val delay = (1000L shl attempts.coerceAtMost(5)).coerceAtMost(30_000L)
        attempts += 1
        mainHandler.postDelayed({ if (!closedByUser) connect() }, delay)
    }

    private val socketListener = object : WebSocketListener() {
        override fun onOpen(webSocket: WebSocket, response: Response) {
            webSocket.send(gson.toJson(mapOf("type" to "auth", "token" to token)))
        }

        override fun onMessage(webSocket: WebSocket, text: String) {
            val message = try {
                gson.fromJson(text, RealtimeEvent::class.java)
            } catch (e: Exception) {
                return
            }
            when (message.type) {
                "auth_ok" -> {
                    attempts = 0
                    isConnected = true
                    mainHandler.post { if (!closedByUser) listener.onConnected(message.username) }
                }
                "auth_error", "error" -> {
                    isConnected = false
                    if (message.type == "auth_error") authFailed = true
                    mainHandler.post {
                        if (!closedByUser) listener.onAuthError(message.reason ?: "auth error")
                    }
                    webSocket.close(1008, "auth error")
                }
                "event" -> mainHandler.post { if (!closedByUser) listener.onEvent(message) }
            }
        }

        override fun onFailure(webSocket: WebSocket, t: Throwable, response: Response?) {
            if (this@RealtimeClient.webSocket !== webSocket) return
            scheduleReconnect(t.message ?: "websocket failure")
        }

        override fun onClosed(webSocket: WebSocket, code: Int, reason: String) {
            if (this@RealtimeClient.webSocket !== webSocket) return
            scheduleReconnect("closed($code) $reason")
        }
    }
}