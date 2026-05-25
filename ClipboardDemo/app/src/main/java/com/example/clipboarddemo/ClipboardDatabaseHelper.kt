package com.example.clipboarddemo

import android.content.ContentValues
import android.content.Context
import android.database.sqlite.SQLiteDatabase
import android.database.sqlite.SQLiteOpenHelper
import android.os.Build
import android.provider.Settings
import android.util.Log

class ClipboardDatabaseHelper(context: Context) : SQLiteOpenHelper(
    context,
    DATABASE_NAME,
    null,
    DATABASE_VERSION
) {

    companion object {
        private const val DATABASE_NAME = "clipboard_data.db"
        private const val DATABASE_VERSION = 2
        private const val TABLE_NAME = "clipboard_entries"

        // Column names
        private const val COLUMN_ID = "id"
        private const val COLUMN_DEVICE_ID = "device_id"
        private const val COLUMN_CONTENT = "content" // ENCRYPTED
        private const val COLUMN_TIMESTAMP = "timestamp"
        private const val COLUMN_LENGTH = "content_length"
        private const val COLUMN_TYPE = "type" // ENCRYPTED
        private const val COLUMN_CONFIDENCE = "confidence"
        private const val COLUMN_RISK_LEVEL = "risk_level" // ENCRYPTED
    }

    private val TAG = "ClipboardDB"
    private val context = context
    private val deviceId: String = getDeviceId(context)
    private val encryptionHelper: RSAEncryptionHelper = RSAEncryptionHelper()

    override fun onCreate(db: SQLiteDatabase?) {
        val createTableSQL = """
            CREATE TABLE IF NOT EXISTS $TABLE_NAME (
                $COLUMN_ID INTEGER PRIMARY KEY AUTOINCREMENT,
                $COLUMN_DEVICE_ID TEXT NOT NULL,
                $COLUMN_CONTENT TEXT NOT NULL,
                $COLUMN_TIMESTAMP INTEGER NOT NULL,
                $COLUMN_LENGTH INTEGER NOT NULL,
                $COLUMN_TYPE TEXT NOT NULL,
                $COLUMN_CONFIDENCE REAL DEFAULT 0.0,
                $COLUMN_RISK_LEVEL TEXT NOT NULL
            )
        """.trimIndent()

        db?.execSQL(createTableSQL)
        Log.d(TAG, "Database table created successfully")
        Log.d(TAG, "Device ID: $deviceId")
        Log.d(TAG, encryptionHelper.getEncryptionStatus())
    }

    override fun onUpgrade(db: SQLiteDatabase?, oldVersion: Int, newVersion: Int) {
        db?.execSQL("DROP TABLE IF EXISTS $TABLE_NAME")
        onCreate(db)
        Log.d(TAG, "Database upgraded")
    }

    /**
     * Get unique device identifier
     */
    private fun getDeviceId(context: Context): String {
        return try {
            val androidId = Settings.Secure.getString(
                context.contentResolver,
                Settings.Secure.ANDROID_ID
            )
            val manufacturer = Build.MANUFACTURER
            val model = Build.MODEL
            val device = Build.DEVICE

            val deviceFingerprint = "$androidId|$manufacturer|$model|$device"
            Log.d(TAG, "Device ID: $deviceFingerprint")
            deviceFingerprint
        } catch (e: Exception) {
            Log.e(TAG, "Error getting device ID: ${e.message}")
            "UNKNOWN_DEVICE"
        }
    }

    /**
     * Insert a clipboard entry with RSA encryption
     * Returns the inserted entry or null if failed
     */
    fun insertClipboardEntry(
        content: String,
        timestamp: Long,
        type: String = "NORMAL",
        confidence: Float = 0f,
        riskLevel: String = "LOW"
    ): ClipboardEntry? {
        try {
            val db = writableDatabase

            // Encrypt sensitive fields with RSA PUBLIC KEY
            val encryptedContent = encryptionHelper.encrypt(content)
            val encryptedType = encryptionHelper.encrypt(type)
            val encryptedRiskLevel = encryptionHelper.encrypt(riskLevel)

            val values = ContentValues().apply {
                put(COLUMN_DEVICE_ID, deviceId)
                put(COLUMN_CONTENT, encryptedContent)
                put(COLUMN_TIMESTAMP, timestamp)
                put(COLUMN_LENGTH, content.length)
                put(COLUMN_TYPE, encryptedType)
                put(COLUMN_CONFIDENCE, confidence)
                put(COLUMN_RISK_LEVEL, encryptedRiskLevel)
            }

            val rowId = db.insert(TABLE_NAME, null, values)

            if (type != "NORMAL") {
                Log.w(TAG, "🚨 SENSITIVE DATA STORED - ID: $rowId, Device: $deviceId, Type: $type, Risk: $riskLevel [RSA ENCRYPTED]")
            } else {
                Log.d(TAG, "✓ Clipboard entry stored - ID: $rowId, Device: $deviceId [RSA ENCRYPTED]")
            }
            db.close()

            return if (rowId != -1L) {
                ClipboardEntry(
                    id = rowId.toInt(),
                    deviceId = deviceId,
                    content = encryptedContent,
                    timestamp = timestamp,
                    length = content.length,
                    type = encryptedType,
                    confidence = confidence,
                    riskLevel = encryptedRiskLevel
                )
            } else null
        } catch (e: Exception) {
            Log.e(TAG, "Error inserting clipboard entry: ${e.message}", e)
            return null
        }
    }

    /**
     * Get all clipboard entries (encrypted - cannot decrypt in app!)
     */
    fun getAllEntries(): List<ClipboardEntry> {
        val entries = mutableListOf<ClipboardEntry>()
        try {
            val db = readableDatabase
            val cursor = db.query(
                TABLE_NAME,
                null,
                null,
                null,
                null,
                null,
                "$COLUMN_TIMESTAMP DESC"
            )

            with(cursor) {
                while (moveToNext()) {
                    val id = getInt(getColumnIndexOrThrow(COLUMN_ID))
                    val deviceId = getString(getColumnIndexOrThrow(COLUMN_DEVICE_ID))
                    val encryptedContent = getString(getColumnIndexOrThrow(COLUMN_CONTENT))
                    val timestamp = getLong(getColumnIndexOrThrow(COLUMN_TIMESTAMP))
                    val length = getInt(getColumnIndexOrThrow(COLUMN_LENGTH))
                    val encryptedType = getString(getColumnIndexOrThrow(COLUMN_TYPE))
                    val confidence = getFloat(getColumnIndexOrThrow(COLUMN_CONFIDENCE))
                    val encryptedRiskLevel = getString(getColumnIndexOrThrow(COLUMN_RISK_LEVEL))

                    entries.add(
                        ClipboardEntry(
                            id = id,
                            deviceId = deviceId,
                            content = encryptedContent,  // Still encrypted!
                            timestamp = timestamp,
                            length = length,
                            type = encryptedType,  // Still encrypted!
                            confidence = confidence,
                            riskLevel = encryptedRiskLevel  // Still encrypted!
                        )
                    )
                }
                close()
            }
            db.close()
        } catch (e: Exception) {
            Log.e(TAG, "Error retrieving entries: ${e.message}", e)
        }
        return entries
    }

    /**
     * Get sensitive entries only
     */
    fun getSensitiveEntries(): List<ClipboardEntry> {
        // Get all entries - cannot filter by encrypted type
        return getAllEntries()
    }

    /**
     * Get entry count
     */
    fun getEntryCount(): Int {
        try {
            val db = readableDatabase
            val cursor = db.rawQuery("SELECT COUNT(*) FROM $TABLE_NAME", null)
            cursor.moveToFirst()
            val count = cursor.getInt(0)
            cursor.close()
            db.close()
            return count
        } catch (e: Exception) {
            Log.e(TAG, "Error getting entry count: ${e.message}", e)
            return 0
        }
    }

    /**
     * Get sensitive entry count
     */
    fun getSensitiveEntryCount(): Int {
        return getEntryCount()
    }

    /**
     * Delete all entries
     */
    fun deleteAllEntries() {
        try {
            val db = writableDatabase
            db.delete(TABLE_NAME, null, null)
            Log.d(TAG, "All entries deleted")
            db.close()
        } catch (e: Exception) {
            Log.e(TAG, "Error deleting entries: ${e.message}", e)
        }
    }

    /**
     * Export all entries (encrypted - cannot show plaintext!)
     */
    fun exportAsText(): String {
        val entries = getAllEntries()
        if (entries.isEmpty()) return "No clipboard data recorded"

        val sb = StringBuilder()
        sb.append("=== CLIPBOARD DATA DUMP (ENCRYPTED) ===\n")
        sb.append("⚠️ Data is RSA-2048 encrypted with PUBLIC KEY\n")
        sb.append("🔒 Can only be decrypted with PRIVATE KEY on backend\n")
        sb.append("==================================\n\n")
        entries.forEach { entry ->
            sb.append("ID: ${entry.id}\n")
            sb.append("Device ID: ${entry.deviceId}\n")
            sb.append("Content (encrypted): ${entry.content}\n")
            sb.append("Length: ${entry.length} chars\n")
            sb.append("Confidence: ${(entry.confidence * 100).toInt()}%\n")
            sb.append("---\n")
        }
        return sb.toString()
    }

    /**
     * Export sensitive entries
     */
    fun exportSensitiveAsText(): String {
        return exportAsText()
    }
}

/**
 * Data class for clipboard entries
 */
data class ClipboardEntry(
    val id: Int,
    val deviceId: String,
    val content: String,  // Encrypted!
    val timestamp: Long,
    val length: Int,
    val type: String = "NORMAL",  // Encrypted!
    val confidence: Float = 0f,
    val riskLevel: String = "LOW"  // Encrypted!
)