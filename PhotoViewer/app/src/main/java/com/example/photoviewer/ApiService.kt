package com.example.photoviewer

import retrofit2.Response
import retrofit2.http.GET
import retrofit2.http.Path

interface ApiService {
    @GET("api_root/Post/")
    suspend fun getPosts(): Response<List<Post>>

    @GET("api_root/Post/{id}/")
    suspend fun getPost(@Path("id") id: Int): Response<Post>

    companion object {
        const val BASE_URL = "https://ansf.pythonanywhere.com/"
    }
}
