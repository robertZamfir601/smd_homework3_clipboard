package com.example.clipboarddemo

data class ClipboardEntryRequest(
    val id: Int,
    val deviceId: String,
    val content: String,
    val timestamp: Long,
    val length: Int,
    val type: String,
    val confidence: Float,
    val riskLevel: String
)

data class SyncResponse(
    val status: String,
    val message: String
)
