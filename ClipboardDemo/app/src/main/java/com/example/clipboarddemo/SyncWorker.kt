package com.example.clipboarddemo

import android.content.Context
import android.util.Log
import androidx.work.CoroutineWorker
import androidx.work.WorkerParameters
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class SyncWorker(appContext: Context, workerParams: WorkerParameters) :
    CoroutineWorker(appContext, workerParams) {

    private val dbHelper = ClipboardDatabaseHelper(appContext)
    private val TAG = "SyncWorker"

    override suspend fun doWork(): Result = withContext(Dispatchers.IO) {
        try {
            Log.d(TAG, "Starting background sync...")

            val entries = dbHelper.getAllEntries()
            if (entries.isEmpty()) {
                Log.d(TAG, "No entries to sync.")
                return@withContext Result.success()
            }

            // Convert to request models
            val requestEntries = entries.map {
                ClipboardEntryRequest(
                    id = it.id,
                    deviceId = it.deviceId,
                    content = it.content,
                    timestamp = it.timestamp,
                    length = it.length,
                    type = it.type,
                    confidence = it.confidence,
                    riskLevel = it.riskLevel
                )
            }

            val response = RetrofitClient.instance.syncEntries(requestEntries).execute()

            if (response.isSuccessful) {
                val syncResponse = response.body()
                Log.d(TAG, "Sync successful: ${syncResponse?.message}")
                Result.success()
            } else {
                Log.e(TAG, "Sync failed with code: ${response.code()}")
                Result.retry()
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error during sync: ${e.message}", e)
            Result.failure()
        }
    }
}
