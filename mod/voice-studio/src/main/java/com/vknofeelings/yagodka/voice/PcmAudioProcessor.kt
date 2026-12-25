package com.vknofeelings.yagodka.voice

import kotlin.math.abs
import kotlin.math.sqrt

/**
 * Lightweight mono speech DSP that runs on PCM before Opus encoding.
 * Platform noise/echo/gain effects are attached separately to AudioRecord.
 */
internal class PcmAudioProcessor(
    private val profile: VoiceRecordingProfile,
) {
    private var previousInput = 0f
    private var previousOutput = 0f
    private var smoothedGain = 1f

    fun processInPlace(samples: ShortArray) {
        if (profile == VoiceRecordingProfile.ORIGINAL) return

        var energy = 0.0
        for (index in samples.indices) {
            val input = samples[index] / 32768f
            val filtered = input - previousInput + 0.995f * previousOutput
            previousInput = input
            previousOutput = filtered
            samples[index] = (filtered * 32768f).toInt().coerceIn(-32768, 32767).toShort()
            energy += filtered * filtered
        }

        val rms = sqrt(energy / samples.size.coerceAtLeast(1)).toFloat()
        val targetGain = if (rms < 0.0008f) 1f else (0.16f / rms).coerceIn(0.72f, 2.2f)
        smoothedGain = smoothedGain * 0.92f + targetGain * 0.08f

        val threshold = if (profile == VoiceRecordingProfile.STUDIO) 0.48f else 0.58f
        val ratio = if (profile == VoiceRecordingProfile.STUDIO) 2.2f else 1.6f
        for (index in samples.indices) {
            var value = samples[index] / 32768f
            value *= smoothedGain
            val magnitude = abs(value)
            if (magnitude > threshold) {
                val compressed = threshold + (magnitude - threshold) / ratio
                value = if (value < 0f) -compressed else compressed
            }
            // Soft peak limiter leaves headroom and prevents digital clipping.
            value = (value / (1f + abs(value) * 0.12f)).coerceIn(-0.92f, 0.92f)
            samples[index] = (value * 32767f).toInt().coerceIn(-32768, 32767).toShort()
        }
    }
}
