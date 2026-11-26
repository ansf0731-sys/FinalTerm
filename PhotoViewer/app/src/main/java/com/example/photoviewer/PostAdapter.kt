package com.example.photoviewer

import android.view.LayoutInflater
import android.view.View
import android.view.ViewGroup
import androidx.recyclerview.widget.RecyclerView
import com.bumptech.glide.Glide
import com.example.photoviewer.databinding.ItemPostBinding

class PostAdapter(
    private val posts: List<Post>,
    private val onItemClick: (Post) -> Unit
) : RecyclerView.Adapter<PostAdapter.PostViewHolder>() {

    // QODER-ADD: F1 post id to highlight when its realtime event arrives
    var highlightPostId: Int? = null

    inner class PostViewHolder(val binding: ItemPostBinding) : RecyclerView.ViewHolder(binding.root) {
        fun bind(post: Post) {
            binding.tvTitle.text = post.title
            binding.tvAuthor.text = "작성자: ${post.author_name}"
            binding.tvDate.text = "작성일: ${post.created_date.substring(0, 10)}"
            binding.tvText.text = post.text

            if (!post.image_url.isNullOrEmpty()) {
                Glide.with(binding.ivImage.context)
                    .load(post.image_url)
                    .centerCrop()
                    .into(binding.ivImage)
                binding.ivImage.visibility = View.VISIBLE
            } else {
                binding.ivImage.visibility = View.GONE
            }

            // QODER-ADD: F1 red stroke for the post just pushed over WebSocket
            val highlighted = post.id == highlightPostId
            binding.root.strokeWidth = if (highlighted) {
                (4 * binding.root.resources.displayMetrics.density).toInt()
            } else {
                0
            }
            binding.root.strokeColor = if (highlighted) 0xFFFF3B30.toInt() else 0x00000000

            binding.root.setOnClickListener {
                onItemClick(post)
            }
        }
    }

    override fun onCreateViewHolder(parent: ViewGroup, viewType: Int): PostViewHolder {
        val binding = ItemPostBinding.inflate(
            LayoutInflater.from(parent.context),
            parent,
            false
        )
        return PostViewHolder(binding)
    }

    override fun onBindViewHolder(holder: PostViewHolder, position: Int) {
        holder.bind(posts[position])
    }

    override fun getItemCount() = posts.size
}