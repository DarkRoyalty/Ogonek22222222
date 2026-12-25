package com.vknofeelings.yagodka.hostcompat

/**
 * Narrow integration boundary for a documented and explicitly supported host API.
 *
 * Implementations must not depend on private VK internals, hidden APIs, copied
 * proprietary code, authentication bypasses, or signature/package spoofing.
 */
interface HostFeatureAdapter {
    val featureId: String
    val requiredHostBuild: HostBuildConstraint

    fun checkCompatibility(actualHost: HostBuildIdentity): CompatibilityResult =
        requiredHostBuild.evaluate(actualHost)

    suspend fun initialize(actualHost: HostBuildIdentity): AdapterInitializationResult {
        val compatibility = checkCompatibility(actualHost)
        if (compatibility != CompatibilityResult.Compatible) {
            return AdapterInitializationResult.Skipped(compatibility)
        }
        return initializeSupportedHost(actualHost)
    }

    suspend fun initializeSupportedHost(
        actualHost: HostBuildIdentity,
    ): AdapterInitializationResult
}

sealed interface AdapterInitializationResult {
    data object Initialized : AdapterInitializationResult
    data class Skipped(val reason: CompatibilityResult) : AdapterInitializationResult
    data class Failed(val cause: Throwable) : AdapterInitializationResult
}
