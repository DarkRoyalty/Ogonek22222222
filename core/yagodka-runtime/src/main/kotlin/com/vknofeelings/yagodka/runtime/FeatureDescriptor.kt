package com.vknofeelings.yagodka.runtime

/**
 * Metadata for a first-party YAGODKA feature.
 *
 * A descriptor deliberately contains no VK implementation details. Features own
 * their behavior and expose only stable identity and lifecycle metadata here.
 */
data class FeatureDescriptor(
    val id: String,
    val title: String,
    val category: FeatureCategory,
    val availability: FeatureAvailability = FeatureAvailability.READY,
    val optional: Boolean = true,
) {
    init {
        require(ID_PATTERN.matches(id)) {
            "Feature id must be a stable lowercase identifier: $id"
        }
        require(title.isNotBlank()) { "Feature title must not be blank" }
    }

    companion object {
        private val ID_PATTERN = Regex("[a-z][a-z0-9]*(\\.[a-z][a-z0-9]*)*")
    }
}

enum class FeatureCategory {
    NAVIGATION,
    APPEARANCE,
    PROFILE,
    FEED,
    MESSAGING,
    VOICE,
    PRIVACY,
    BACKUP,
    DIAGNOSTICS,
}

enum class FeatureAvailability {
    READY,
    EXPERIMENTAL,
    DISABLED,
    REQUIRES_HOST_SUPPORT,
    PLANNED,
}
