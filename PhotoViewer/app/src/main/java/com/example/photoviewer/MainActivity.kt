package com.example.photoviewer

import android.content.Intent
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.Menu
import android.view.MenuItem
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.photoviewer.databinding.ActivityMainBinding
import kotlinx.coroutines.launch
import java.util.Locale

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: PostAdapter
    private val posts = mutableListOf<Post>()

    // QODER-ADD: F1 realtime state
    private var realtimeClient: RealtimeClient? = null
    private var highlightPostId: Int? = null
    private val latestEvents = mutableMapOf<Int, RealtimeEvent>()
    private val pollHandler = Handler(Looper.getMainLooper())
    private val pollRunnable = object : Runnable {
        override fun run() {
            // QODER-ADD: F1 30s HTTP polling fallback while the WebSocket is down
            if (realtimeClient?.isConnected != true) {
                setStatus("WS 연결 없음 · 30초 폴링 중")
                loadPosts(silent = true)
            }
            pollHandler.postDelayed(this, 30_000L)
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        supportActionBar?.title = "침입자 감지 게시물"

        setupRecyclerView()
        loadPosts()
        startRealtime()
        pollHandler.postDelayed(pollRunnable, 30_000L)
    }

    override fun onDestroy() {
        // QODER-ADD: F1 stop reconnect loop and polling timers
        pollHandler.removeCallbacksAndMessages(null)
        realtimeClient?.close()
        super.onDestroy()
    }

    private fun setupRecyclerView() {
        adapter = PostAdapter(posts) { post ->
            val event = latestEvents[post.id]
            val intent = Intent(this, PostDetailActivity::class.java).apply {
                putExtra("POST_ID", post.id)
                putExtra("POST_TITLE", post.title)
                putExtra("POST_AUTHOR", post.author_name)
                putExtra("POST_TEXT", post.text)
                putExtra("POST_IMAGE_URL", post.image_url)
                putExtra("POST_DATE", post.created_date)
                // QODER-ADD: F1 pass bbox/class/conf/latency of the realtime event
                putExtra("POST_BBOX", event?.bbox?.toDoubleArray())
                putExtra("POST_CLASS", event?.className)
                putExtra("POST_CONF", event?.conf ?: -1.0)
                putExtra("POST_LATENCY", event?.service_latency_ms ?: -1.0)
            }
            startActivity(intent)
        }

        binding.recyclerView.layoutManager = LinearLayoutManager(this)
        binding.recyclerView.adapter = adapter
    }

    private fun loadPosts(silent: Boolean = false) {
        if (!silent) {
            binding.progressBar.visibility = View.VISIBLE
            binding.emptyView.visibility = View.GONE
        }

        lifecycleScope.launch {
            try {
                val response = RetrofitClient.apiService.getPosts()
                if (response.isSuccessful) {
                    posts.clear()
                    response.body()?.let {
                        posts.addAll(it)
                        adapter.notifyDataSetChanged()
                    }

                    if (posts.isEmpty()) {
                        binding.emptyView.visibility = View.VISIBLE
                        binding.emptyView.text = "등록된 게시물이 없습니다."
                    } else {
                        binding.emptyView.visibility = View.GONE
                    }
                    scrollToHighlight()
                } else {
                    Toast.makeText(
                        this@MainActivity,
                        "데이터를 불러오는데 실패했습니다: ${response.code()}",
                        Toast.LENGTH_SHORT
                    ).show()
                    binding.emptyView.visibility = View.VISIBLE
                    binding.emptyView.text = "오류가 발생했습니다."
                }
            } catch (e: Exception) {
                Toast.makeText(
                    this@MainActivity,
                    "네트워크 오류: ${e.message}",
                    Toast.LENGTH_SHORT
                ).show()
                binding.emptyView.visibility = View.VISIBLE
                binding.emptyView.text = "서버에 연결할 수 없습니다."
            } finally {
                binding.progressBar.visibility = View.GONE
                binding.swipeRefresh.isRefreshing = false
            }
        }
    }

    private fun scrollToHighlight() {
        val id = highlightPostId ?: return
        val index = posts.indexOfFirst { it.id == id }
        if (index >= 0) {
            (binding.recyclerView.layoutManager as? LinearLayoutManager)
                ?.scrollToPositionWithOffset(index, 0)
        }
    }

    // QODER-ADD: F1 token auto-login (admin) then connect to the WebSocket relay
    private fun startRealtime() {
        setStatus("실시간 연결 준비 중...")
        lifecycleScope.launch {
            try {
                val response = RetrofitClient.apiService.getToken(
                    BuildConfig.F1_USERNAME,
                    BuildConfig.F1_PASSWORD
                )
                val token = response.body()?.token
                if (!response.isSuccessful || token.isNullOrEmpty()) {
                    setStatus("토큰 발급 실패 · 30초 폴링만 동작")
                    return@launch
                }
                realtimeClient = RealtimeClient(token, BuildConfig.F1_WS_URL, realtimeListener)
                realtimeClient?.connect()
            } catch (e: Exception) {
                setStatus("WS 연결 실패 · 30초 폴링만 동작")
            }
        }
    }

    private val realtimeListener = object : RealtimeClient.Listener {
        override fun onConnected(username: String?) {
            setStatus("실시간 연결됨 · ${username ?: "user"}")
        }

        override fun onDisconnected(reason: String) {
            setStatus("실시간 재연결 중... (30초 폴링)")
        }

        override fun onAuthError(reason: String) {
            setStatus("실시간 인증 실패 · 폴링 전환")
        }

        override fun onEvent(event: RealtimeEvent) {
            event.post_id?.let { latestEvents[it] = event }
            highlightPostId = event.post_id
            adapter.highlightPostId = highlightPostId
            adapter.notifyDataSetChanged()

            val conf = event.conf?.let { String.format(Locale.US, "%.2f", it) } ?: "-"
            val latency = event.service_latency_ms?.let { String.format(Locale.US, "%.1fms", it) } ?: "-"
            setStatus("실시간 · ${event.className ?: "?"} $conf · $latency")

            Toast.makeText(
                this@MainActivity,
                "새 침입자 감지: ${event.title ?: event.className ?: "event"}",
                Toast.LENGTH_SHORT
            ).show()

            loadPosts(silent = true)
        }
    }

    override fun onCreateOptionsMenu(menu: Menu): Boolean {
        // QODER-ADD: F2 AI search chatbot entry point
        menuInflater.inflate(R.menu.menu_main, menu)
        return true
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        if (item.itemId == R.id.action_chatbot) {
            startActivity(Intent(this, ChatbotActivity::class.java))
            return true
        }
        return super.onOptionsItemSelected(item)
    }

    private fun setStatus(text: String) {
        supportActionBar?.subtitle = text
    }
}