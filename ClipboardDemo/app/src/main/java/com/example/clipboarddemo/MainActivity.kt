package com.example.clipboarddemo

import android.content.ClipboardManager
import android.content.Context
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.util.Log
import android.widget.Button
import android.widget.ScrollView
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity

class MainActivity : AppCompatActivity() {

    private lateinit var clipboardManager: ClipboardManager
    private lateinit var dbHelper: ClipboardDatabaseHelper
    private val TAG = "ClipboardDemo"
    private var monitoringThread: Thread? = null
    private var isMonitoring = false
    private var lastClipboardContent: String = ""
    private val handler = Handler(Looper.getMainLooper())

    private lateinit var statusTextView: TextView
    private lateinit var logTextView: TextView
    private lateinit var scrollView: ScrollView
    private lateinit var startMonitoringBtn: Button
    private lateinit var stopMonitoringBtn: Button
    private lateinit var readClipboardBtn: Button
    private lateinit var exportDbBtn: Button
    private lateinit var clearDbBtn: Button

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        // Initialize database helper
        dbHelper = ClipboardDatabaseHelper(this)

        // Initialize views
        statusTextView = findViewById(R.id.statusTextView)
        logTextView = findViewById(R.id.logTextView)
        scrollView = findViewById(R.id.scrollView)
        startMonitoringBtn = findViewById(R.id.startMonitoringBtn)
        stopMonitoringBtn = findViewById(R.id.stopMonitoringBtn)
        readClipboardBtn = findViewById(R.id.readClipboardBtn)
        exportDbBtn = findViewById(R.id.exportDbBtn)
        clearDbBtn = findViewById(R.id.clearDbBtn)

        clipboardManager = getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager

        // Set up button listeners
        startMonitoringBtn.setOnClickListener {
            startClipboardMonitoring()
        }

        stopMonitoringBtn.setOnClickListener {
            stopClipboardMonitoring()
        }

        readClipboardBtn.setOnClickListener {
            readClipboardNow()
        }

        exportDbBtn.setOnClickListener {
            exportDatabase()
        }

        clearDbBtn.setOnClickListener {
            clearDatabase()
        }

        // Log app start
        Log.d(TAG, "=== Clipboard Demo App Started ===")
        Log.d(TAG, "Android API Level: ${android.os.Build.VERSION.SDK_INT}")
        Log.d(TAG, "Device: ${android.os.Build.MANUFACTURER} ${android.os.Build.MODEL}")

        logToUI("=== Clipboard Demo App Started ===")
        logToUI("Android API Level: ${android.os.Build.VERSION.SDK_INT}")
        logToUI("Device: ${android.os.Build.MANUFACTURER} ${android.os.Build.MODEL}")
        logToUI("")
        logToUI("Database Path: ${this.getDatabasePath("clipboard_data.db").absolutePath}")
        logToUI("")
    }

    private fun readClipboardNow() {
        try {
            val clipData = clipboardManager.primaryClip
            if (clipData != null && clipData.itemCount > 0) {
                val text = clipData.getItemAt(0).text.toString()
                val timestamp = System.currentTimeMillis()

                val logMsg = "CLIPBOARD CONTENT: $text"
                Log.w(TAG, logMsg)
                logToUI(logMsg)
                logToUI("Timestamp: $timestamp")
                logToUI("")

                // Save to database
                dbHelper.insertClipboardEntry(text, timestamp)
                updateDatabaseStats()
            } else {
                Log.d(TAG, "Clipboard is empty")
                logToUI("Clipboard is empty")
            }
        } catch (e: Exception) {
            Log.e(TAG, "Error reading clipboard: ${e.message}", e)
            logToUI("Error: ${e.message}")
        }
    }

    private fun startClipboardMonitoring() {
        if (isMonitoring) {
            Log.i(TAG, "Already monitoring")
            return
        }

        isMonitoring = true
        Log.i(TAG, "Starting clipboard monitoring...")
        logToUI("Starting clipboard monitoring...")
        logToUI("")

        statusTextView.text = "Status: Monitoring Active"

        // Start monitoring thread
        monitoringThread = Thread {
            while (isMonitoring) {
                try {
                    val clipData = clipboardManager.primaryClip

                    if (clipData != null && clipData.itemCount > 0) {
                        val currentContent = clipData.getItemAt(0).text.toString()

                        // Only log if content changed
                        if (currentContent != lastClipboardContent && currentContent.isNotEmpty()) {
                            lastClipboardContent = currentContent
                            val timestamp = System.currentTimeMillis()

                            // VULNERABILITY: Reading clipboard without CLIPBOARD_READ permission on Android 8
                            val logMsg = "=== CLIPBOARD CHANGE DETECTED ==="
                            Log.w(TAG, logMsg)
                            Log.w(TAG, "Content: $currentContent")
                            Log.w(TAG, "Length: ${currentContent.length}")
                            Log.w(TAG, "Timestamp: $timestamp")
                            Log.w(TAG, "====================================")

                            handler.post {
                                logToUI(logMsg)
                                logToUI("Content: $currentContent")
                                logToUI("Length: ${currentContent.length}")
                                logToUI("Timestamp: $timestamp")
                                logToUI("====================================")
                                logToUI("")

                                // Save to database
                                dbHelper.insertClipboardEntry(currentContent, timestamp)
                                updateDatabaseStats()
                            }
                        }
                    }

                    // Check every 500ms
                    Thread.sleep(500)
                } catch (e: Exception) {
                    Log.e(TAG, "Error in clipboard monitoring: ${e.message}", e)
                    handler.post {
                        logToUI("Error: ${e.message}")
                    }
                    Thread.sleep(500)
                }
            }
        }
        monitoringThread?.start()
    }

    private fun stopClipboardMonitoring() {
        if (!isMonitoring) {
            return
        }

        isMonitoring = false
        Log.i(TAG, "Stopping clipboard monitoring...")
        logToUI("Stopping clipboard monitoring...")
        logToUI("")

        statusTextView.text = "Status: Monitoring Stopped"

        monitoringThread?.join(2000)
        monitoringThread = null
    }

    private fun updateDatabaseStats() {
        val count = dbHelper.getEntryCount()
        logToUI("[DB] Total entries stored: $count")
    }

    private fun exportDatabase() {
        logToUI("")
        logToUI("=== EXPORTING DATABASE ===")
        val data = dbHelper.exportAsText()
        logToUI(data)
        Log.w(TAG, data)
    }

    private fun clearDatabase() {
        dbHelper.deleteAllEntries()
        logToUI("")
        logToUI("[DB] All entries deleted from database")
        updateDatabaseStats()
    }

    private fun logToUI(message: String) {
        handler.post {
            logTextView.append("$message\n")
            // Scroll to bottom
            scrollView.post {
                scrollView.fullScroll(android.view.View.FOCUS_DOWN)
            }
        }
    }

    override fun onDestroy() {
        super.onDestroy()
        stopClipboardMonitoring()
    }
}