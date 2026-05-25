package com.example.clipboarddemo

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory

object RetrofitClient {
    // 10.0.2.2 is the special IP address to access the host machine's localhost from the Android emulator
    private const val BASE_URL = "http://10.0.2.2:5000/"

    val instance: ClipboardApiService by lazy {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()

        retrofit.create(ClipboardApiService::class.java)
    }
}
