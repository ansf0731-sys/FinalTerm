package com.example.photoviewer

import android.content.Intent
import android.os.Bundle
import android.view.View
import android.widget.Toast
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import androidx.recyclerview.widget.LinearLayoutManager
import com.example.photoviewer.databinding.ActivityMainBinding
import kotlinx.coroutines.launch

class MainActivity : AppCompatActivity() {
    private lateinit var binding: ActivityMainBinding
    private lateinit var adapter: PostAdapter
    private var posts = mutableListOf<Post>()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        supportActionBar?.title = "침입자 감지 게시물"

        setupRecyclerView()
        loadPosts()

        binding.swipeRefresh.setOnRefreshListener {
            loadPosts()
        }
    }

    private fun setupRecyclerView() {
        adapter = PostAdapter(posts) { post ->
            val intent = Intent(this, PostDetailActivity::class.java).apply {
                putExtra("POST_ID", post.id)
                putExtra("POST_TITLE", post.title)
                putExtra("POST_AUTHOR", post.author_name)
                putExtra("POST_TEXT", post.text)
                putExtra("POST_IMAGE_URL", post.image_url)
                putExtra("POST_DATE", post.created_date)
            }
            startActivity(intent)
        }

        binding.recyclerView.layoutManager = LinearLayoutManager(this)
        binding.recyclerView.adapter = adapter
    }

    private fun loadPosts() {
        binding.progressBar.visibility = View.VISIBLE
        binding.emptyView.visibility = View.GONE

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
}
