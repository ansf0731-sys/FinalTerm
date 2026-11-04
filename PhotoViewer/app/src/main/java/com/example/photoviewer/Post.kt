package com.example.photoviewer

data class Post(
    val id: Int,
    val author: Int,
    val author_name: String,
    val title: String,
    val text: String,
    val image: String?,
    val image_url: String?,
    val created_date: String,
    val published_date: String?
)
