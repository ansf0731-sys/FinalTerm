package com.example.photoviewer

import android.os.Bundle
import android.view.MenuItem
import android.view.View
import androidx.appcompat.app.AppCompatActivity
import com.bumptech.glide.Glide
import com.example.photoviewer.databinding.ActivityPostDetailBinding
import java.util.Locale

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
                .into(binding.ivImage)
            binding.ivImage.visibility = android.view.View.VISIBLE
        } else {
            binding.ivImage.visibility = android.view.View.GONE
        }

        // QODER-ADD: F1 draw the bbox received from the WebSocket event
        val bbox = intent.getDoubleArrayExtra("POST_BBOX")
        val className = intent.getStringExtra("POST_CLASS")
        val conf = intent.getDoubleExtra("POST_CONF", -1.0)
        val latency = intent.getDoubleExtra("POST_LATENCY", -1.0)

        if (bbox != null && bbox.size == 4) {
            val confText = if (conf >= 0) String.format(Locale.US, "%.2f", conf) else "-"
            val latencyText = if (latency >= 0) String.format(Locale.US, "%.1fms", latency) else "-"
            binding.bboxOverlay.setBox(bbox.toList(), "${className ?: "object"} $confText")
            binding.tvRealtimeInfo.visibility = View.VISIBLE
            binding.tvRealtimeInfo.text =
                "실시간 이벤트 · class=${className ?: "-"} · conf=$confText · " +
                    "bbox=[${bbox.joinToString(", ") { String.format(Locale.US, "%.3f", it) }}] · " +
                    "service latency=$latencyText"
        } else {
            binding.bboxOverlay.setBox(null, null)
            binding.tvRealtimeInfo.visibility = View.GONE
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
