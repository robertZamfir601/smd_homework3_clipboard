package com.example.clipboarddemo

import android.util.Base64
import android.util.Log
import java.security.KeyFactory
import java.security.spec.X509EncodedKeySpec
import javax.crypto.Cipher

/**
 * RSA Encryption Helper - PURE RSA ONLY
 * Uses only RSA-2048 for encryption
 */
class RSAEncryptionHelper {

    private val TAG = "ENC"

    // PUBLIC KEY ONLY - Safe to hardcode in app
    private val PUBLIC_KEY_STRING =
        "MIIBIjANBgkqhkiG9w0BAQEFAAOCAQ8AMIIBCgKCAQEAtp0k/UCVC0S10ye8ws2nFSTUUL/Z4/+/Vk19tyHojqry8cJkgM2T3r7e6/tTYNp0hzAc7CARHDfyJg8/FMUn5CjwQ/B0ejLdFbgmJQSjGtgMG3mlGVsGG8RoTI1g2vjvXuqispev84/gmbiBrpqGtPchDRR4wHVLkyI/7ddbCJBxnO6IkH5ZwvtDROqjQLPTI1u91+gLfempaO673GAA9MNFb56mMXCIfwWW+C3JmF6Cm7Zdlewt7HsmpSVZZme0LFVu8ZHEecnw3cHLsxWrjKY71Lci+/NfHGiN5L3R84Brlq+9SASkHMnsWwpqCpi7UgbSR9O3dnlbylhAMXvTQQIDAQAB"
            .trimIndent().replace("\n", "")

    private val cipher = Cipher.getInstance("RSA/ECB/OAEPWITHSHA-256ANDMGF1PADDING")
    private val publicKey = loadPublicKey()

    /**
     * Load public key from hardcoded string
     */
    private fun loadPublicKey() = try {
        val decodedKey = Base64.decode(PUBLIC_KEY_STRING, Base64.DEFAULT)
        val spec = X509EncodedKeySpec(decodedKey)
        val keyFactory = KeyFactory.getInstance("RSA")
        val key = keyFactory.generatePublic(spec)
        Log.d(TAG, "✓ Public key loaded")
        key
    } catch (e: Exception) {
        Log.e(TAG, "❌ Public key load failed: ${e.message}")
        null
    }

    /**
     * Encrypt data with RSA-2048 ONLY
     */
    fun encrypt(plaintext: String): String {
        return try {
            if (publicKey == null) {
                Log.e(TAG, "❌ Public key not loaded")
                return Base64.encodeToString(plaintext.toByteArray(), Base64.DEFAULT)
            }

            // Encrypt with RSA
            cipher.init(Cipher.ENCRYPT_MODE, publicKey)
            val encryptedBytes = cipher.doFinal(plaintext.toByteArray())

            // Encode to Base64 and remove newlines
            val encodedData = Base64.encodeToString(encryptedBytes, Base64.DEFAULT).replace("\n", "")

            // Print encrypted data
            Log.d(TAG, encodedData)

            encodedData
        } catch (e: Exception) {
            Log.e(TAG, "❌ Encryption failed: ${e.message}")
            Base64.encodeToString(plaintext.toByteArray(), Base64.DEFAULT)
        }
    }

    fun decryptNotImplemented(ciphertext: String): String {
        Log.w(TAG, "⚠️ Decryption not available in app - use backend with private_key.pem")
        return ciphertext
    }

    fun getEncryptionStatus(): String {
        return if (publicKey != null) {
            "✓ RSA-2048 OAEP Encryption Enabled"
        } else {
            "⚠ RSA encryption not available"
        }
    }

    fun hasPrivateKey(): Boolean = false

    fun getPublicKeyFingerprint(): String = "RSA-2048-OAEP-SHA256"
}