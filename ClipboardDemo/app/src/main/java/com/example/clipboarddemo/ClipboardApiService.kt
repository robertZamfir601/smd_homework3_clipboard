package com.example.clipboarddemo

import retrofit2.Call
import retrofit2.http.Body
import retrofit2.http.POST

interface ClipboardApiService {
    @POST("sync")
    fun syncEntries(@Body entries: List<ClipboardEntryRequest>): Call<SyncResponse>
}
