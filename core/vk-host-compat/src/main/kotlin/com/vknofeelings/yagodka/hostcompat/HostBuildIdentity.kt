package com.vknofeelings.yagodka.hostcompat

/**
 * Provenance of the VK host artifact used as the base for a YAGODKA build.
 *
 * The source APK fingerprint is distinct from the derived YAGODKA package name
 * and signing identity. A modified app must use its own application ID and key;
 * this model never treats the original VK signer as a key to copy or impersonate.
 */
data class HostBuildIdentity(
    val sourcePackageName: String,
    val sourceVersionName: String,
    val sourceVersionCode: Long,
    val sourceApkSha256: String,
    val derivedApplicationId: String,
) {
    init {
        require(sourcePackageName.isNotBlank())
        require(sourceVersionName.isNotBlank())
        require(sourceVersionCode >= 0)
        require(SHA256_PATTERN.matches(sourceApkSha256))
        require(derivedApplicationId.isNotBlank())
    }

    companion object {
        private val SHA256_PATTERN = Regex("[A-Fa-f0-9]{64}")
    }
}

/**
 * Exact-source constraint. Unknown or changed source APKs fail closed.
 */
data class HostBuildConstraint(
    val sourcePackageName: String,
    val sourceVersionName: String,
    val sourceVersionCode: Long,
    val sourceApkSha256: String,
    val derivedApplicationId: String,
) {
    init {
        require(sourcePackageName.isNotBlank())
        require(sourceVersionName.isNotBlank())
        require(sourceVersionCode >= 0)
        require(Regex("[A-Fa-f0-9]{64}").matches(sourceApkSha256))
        require(derivedApplicationId.isNotBlank())
    }

    fun evaluate(actual: HostBuildIdentity): CompatibilityResult {
        val mismatches = buildList {
            if (actual.sourcePackageName != sourcePackageName) add("sourcePackage")
            if (actual.sourceVersionName != sourceVersionName) add("sourceVersionName")
            if (actual.sourceVersionCode != sourceVersionCode) add("sourceVersionCode")
            if (!actual.sourceApkSha256.equals(sourceApkSha256, ignoreCase = true)) {
                add("sourceApkSha256")
            }
            if (actual.derivedApplicationId != derivedApplicationId) add("derivedApplicationId")
        }
        return if (mismatches.isEmpty()) {
            CompatibilityResult.Compatible
        } else {
            CompatibilityResult.Incompatible(mismatches)
        }
    }
}

sealed interface CompatibilityResult {
    data object Compatible : CompatibilityResult
    data class Incompatible(val mismatches: List<String>) : CompatibilityResult
}
