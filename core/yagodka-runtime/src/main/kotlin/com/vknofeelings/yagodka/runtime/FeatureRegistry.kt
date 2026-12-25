package com.vknofeelings.yagodka.runtime

/**
 * Thread-safe registry for independently maintained YAGODKA features.
 *
 * Registration is explicit and duplicate identifiers are rejected. The registry
 * does not perform reflection, bytecode modification, or host-app injection.
 */
class FeatureRegistry {
    private val lock = Any()
    private val features = linkedMapOf<String, FeatureDescriptor>()

    fun register(feature: FeatureDescriptor): RegistrationResult = synchronized(lock) {
        if (features.containsKey(feature.id)) {
            RegistrationResult.Duplicate(feature.id)
        } else {
            features[feature.id] = feature
            RegistrationResult.Registered(feature.id)
        }
    }

    fun unregister(featureId: String): Boolean = synchronized(lock) {
        features.remove(featureId) != null
    }

    fun find(featureId: String): FeatureDescriptor? = synchronized(lock) {
        features[featureId]
    }

    fun snapshot(): List<FeatureDescriptor> = synchronized(lock) {
        features.values.toList()
    }

    fun byCategory(category: FeatureCategory): List<FeatureDescriptor> =
        snapshot().filter { it.category == category }

    sealed interface RegistrationResult {
        data class Registered(val featureId: String) : RegistrationResult
        data class Duplicate(val featureId: String) : RegistrationResult
    }
}
