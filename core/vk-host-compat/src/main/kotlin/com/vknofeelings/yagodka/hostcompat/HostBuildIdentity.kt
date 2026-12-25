package com.vknofeelings.yagodka.hostcompat

/**
 * Identity of a host build supplied by a trusted build/runtime integration.
 *
 * Certificate fingerprints are SHA-256 hex strings without separators. They are
 * identifiers only: this module does not extract, spoof, or replace certificates.
 */
data class HostBuildIdentity(
    val packageName: String,
    val versionName: String,
    val versionCode: Long,
    val signerSha256: String?,
) {
    init {
        require(packageName.isNotBlank())
        require(versionName.isNotBlank())
        require(versionCode >= 0)
        require(signerSha256 == null || SHA256_PATTERN.matches(signerSha256))
    }

    companion object {
        private val SHA256_PATTERN = Regex("[A-Fa-f0-9]{64}")
    }
}

data class HostBuildConstraint(
    val packageName: String,
    val versionName: String,
    val versionCode: Long,
    val signerSha256: String,
) {
    init {
        require(packageName.isNotBlank())
        require(versionName.isNotBlank())
        require(versionCode >= 0)
        require(Regex("[A-Fa-f0-9]{64}").matches(signerSha256))
    }

    fun evaluate(actual: HostBuildIdentity): CompatibilityResult {
        val mismatches = buildList {
            if (actual.packageName != packageName) add("package")
            if (actual.versionName != versionName) add("versionName")
            if (actual.versionCode != versionCode) add("versionCode")
            if (!actual.signerSha256.equals(signerSha256, ignoreCase = true)) add("signer")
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
