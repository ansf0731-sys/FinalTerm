package com.example.photoviewer

import android.os.Bundle
import android.view.MenuItem
import androidx.appcompat.app.AppCompatActivity
import com.bumptech.glide.Glide
import com.example.photoviewer.databinding.ActivityPostDetailBinding

class PostDetailActivity : AppCompatActivity() {
    private lateinit var binding: ActivityPostDetailBinding

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityPostDetailBinding.inflate(layoutInflater)
        setContentView(binding.root)

        setSupportActionBar(binding.toolbar)
        supportActionBar?.setDisplayHomeAsUpEnabled(true)

        val title = intent.getStringExtra("POST_TITLE") ?: ""
        val author = intent.getStringExtra("POST_AUTHOR") ?: ""
        val text = intent.getStringExtra("POST_TEXT") ?: ""
        val imageUrl = intent.getStringExtra("POST_IMAGE_URL")
        val date = intent.getStringExtra("POST_DATE") ?: ""

        supportActionBar?.title = title

        binding.tvTitle.text = title
        binding.tvAuthor.text = "작성자: $author"
        binding.tvDate.text = "작성일: ${date.substring(0, 10)}"
        binding.tvText.text = text

        if (!imageUrl.isNullOrEmpty()) {
            Glide.with(this)
                .load(imageUrl)
                .centerCrop()
                .into(binding.ivImage)
            binding.ivImage.visibility = android.view.View.VISIBLE
        } else {
            binding.ivImage.visibility = android.view.View.GONE
        }
    }

    override fun onOptionsItemSelected(item: MenuItem): Boolean {
        return when (item.itemId) {
            android.R.id.home -> {
                onBackPressed()
                true
            }
            else -> super.onOptionsItemSelected(item)
        }
    }
}
