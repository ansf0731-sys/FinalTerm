package com.example.photoviewer

import retrofit2.Response
import retrofit2.http.Field
import retrofit2.http.FormUrlEncoded
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface ApiService {
    @GET("api_root/Post/")
    suspend fun getPosts(): Response<List<Post>>

    @GET("api_root/Post/{id}/")
    suspend fun getPost(@Path("id") id: Int): Response<Post>

    // QODER-ADD: F1 token auto-login for the WebSocket relay
    @FormUrlEncoded
    @POST("api-token-auth/")
    suspend fun getToken(
        @Field("username") username: String,
        @Field("password") password: String
    ): Response<TokenResponse>

    companion object {
        // QODER-ADD: local debugging (emulator -> host Django on 8000)
        const val BASE_URL = "http://10.0.2.2:8000/"
    }
}
