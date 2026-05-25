package com.example.clipboarddemo

import java.util.regex.Pattern

object SensitiveDataDetector {

    enum class RiskLevel { LOW, MEDIUM, HIGH, CRITICAL }
    enum class ContentType { NORMAL, PASSWORD, TOKEN, OTP, EMAIL, URL }

    data class AnalysisResult(
        val type: ContentType,
        val riskLevel: RiskLevel,
        val confidence: Float
    )

    // Patterns for detection
    private val OTP_PATTERN = Pattern.compile("\\b\\d{4,8}\\b")
    private val EMAIL_PATTERN = Pattern.compile("[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\\.[a-zA-Z]{2,}")
    // Simple URL pattern: matches anything starting with http:// or https://
    private val URL_PATTERN = Pattern.compile("^https?://.*", Pattern.CASE_INSENSITIVE)
    private val JWT_TOKEN_PATTERN = Pattern.compile("ey[A-Za-z0-9-_=]+\\.[A-Za-z0-9-_=]+\\.?[A-Za-z0-9-_.+/=]*")
    private val GENERIC_TOKEN_PATTERN = Pattern.compile("\\b[A-Za-z0-9]{32,}\\b")

    fun analyze(content: String): AnalysisResult {
        val trimmed = content.trim()
        
        // 1. Check for URLs first (to prevent them being caught as passwords)
        if (URL_PATTERN.matcher(trimmed).find()) {
            return AnalysisResult(ContentType.URL, RiskLevel.LOW, 0.9f)
        }

        // 2. Check for OTP (numeric only, 4-8 digits)
        if (OTP_PATTERN.matcher(trimmed).matches()) {
            return AnalysisResult(ContentType.OTP, RiskLevel.HIGH, 0.9f)
        }

        // 3. Check for JWT or Long Tokens
        if (JWT_TOKEN_PATTERN.matcher(trimmed).find() || GENERIC_TOKEN_PATTERN.matcher(trimmed).find()) {
            return AnalysisResult(ContentType.TOKEN, RiskLevel.CRITICAL, 0.85f)
        }

        // 4. Check for Emails
        if (EMAIL_PATTERN.matcher(trimmed).matches()) {
            return AnalysisResult(ContentType.EMAIL, RiskLevel.MEDIUM, 0.95f)
        }

        // 5. Heuristics for Passwords
        if (isLikelyPassword(trimmed)) {
            return AnalysisResult(ContentType.PASSWORD, RiskLevel.CRITICAL, 0.7f)
        }

        // Default
        return AnalysisResult(ContentType.NORMAL, RiskLevel.LOW, 1.0f)
    }

    private fun isLikelyPassword(text: String): Boolean {
        if (text.length < 8) return false
        
        var hasUpper = false
        var hasLower = false
        var hasDigit = false
        var hasSpecial = false
        
        for (c in text) {
            when {
                c.isUpperCase() -> hasUpper = true
                c.isLowerCase() -> hasLower = true
                c.isDigit() -> hasDigit = true
                !c.isLetterOrDigit() -> hasSpecial = true
            }
        }
        
        // Simple heuristic: mixed case + digits/special usually indicates a password or secret
        val score = listOf(hasUpper, hasLower, hasDigit, hasSpecial).count { it }
        return score >= 3 && text.length <= 64 // Secrets longer than 64 are likely tokens
    }
}
