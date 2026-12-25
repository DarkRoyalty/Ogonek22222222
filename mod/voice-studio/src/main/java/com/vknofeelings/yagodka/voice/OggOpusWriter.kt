package com.vknofeelings.yagodka.voice

import io.github.jaredmdobson.concentus.OpusEncoder
import java.io.BufferedOutputStream
import java.io.ByteArrayOutputStream
import java.io.File
import java.io.FileOutputStream
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.util.ArrayDeque
import java.util.concurrent.ThreadLocalRandom

/**
 * Minimal Ogg Opus muxer. Holds the final two packets so the EOS granule
 * position can trim encoder look-ahead and the last padded PCM frame.
 */
internal class OggOpusWriter(
    file: File,
    encoder: OpusEncoder,
) : AutoCloseable {
    private data class PendingPacket(val bytes: ByteArray)

    private val output = BufferedOutputStream(FileOutputStream(file))
    private val serial = ThreadLocalRandom.current().nextInt()
    private var pageSequence = 0
    private var committedPackets = 0L
    private val pending = ArrayDeque<PendingPacket>()
    private val preSkip = encoder.lookahead.coerceIn(0, 65_535)

    init {
        writePage(listOf(createOpusHead(preSkip)), FLAG_BOS, 0L)
        writePage(listOf(createOpusTags()), 0, 0L)
    }

    @Synchronized
    fun writePacket(packet: ByteArray) {
        require(packet.isNotEmpty()) { "Opus encoder returned an empty packet." }
        pending.addLast(PendingPacket(packet.copyOf()))
        if (pending.size > 2) {
            val ready = pending.removeFirst()
            committedPackets += 1
            writePage(listOf(ready.bytes), 0, committedPackets * FRAME_SAMPLES)
        }
    }

    @Synchronized
    fun finish(inputSamples: Long) {
        check(inputSamples > 0) { "Cannot finalize an empty voice message." }
        val finalGranule = preSkip.toLong() + inputSamples
        check(finalGranule >= committedPackets * FRAME_SAMPLES) {
            "Invalid Ogg Opus final granule position."
        }
        writePage(pending.map { it.bytes }, FLAG_EOS, finalGranule)
        pending.clear()
        output.flush()
        output.close()
    }

    override fun close() {
        runCatching { output.close() }
    }

    private fun writePage(packets: List<ByteArray>, flags: Int, granulePosition: Long) {
        val lacing = ArrayList<Int>()
        val body = ByteArrayOutputStream()

        packets.forEach { packet ->
            var offset = 0
            while (packet.size - offset >= 255) {
                lacing += 255
                offset += 255
            }
            lacing += packet.size - offset
            body.write(packet)
        }

        require(lacing.size <= 255) { "Ogg page contains too many segments." }

        val header = ByteArray(27 + lacing.size)
        header[0] = 'O'.code.toByte()
        header[1] = 'g'.code.toByte()
        header[2] = 'g'.code.toByte()
        header[3] = 'S'.code.toByte()
        header[4] = 0
        header[5] = flags.toByte()
        putLongLe(header, 6, granulePosition)
        putIntLe(header, 14, serial)
        putIntLe(header, 18, pageSequence++)
        header[26] = lacing.size.toByte()
        lacing.forEachIndexed { index, value -> header[27 + index] = value.toByte() }

        val payload = body.toByteArray()
        val crcInput = ByteArray(header.size + payload.size)
        System.arraycopy(header, 0, crcInput, 0, header.size)
        System.arraycopy(payload, 0, crcInput, header.size, payload.size)
        putIntLe(header, 22, oggCrc(crcInput))

        output.write(header)
        output.write(payload)
    }

    private fun createOpusHead(preSkip: Int): ByteArray =
        ByteBuffer.allocate(19).order(ByteOrder.LITTLE_ENDIAN).apply {
            put("OpusHead".toByteArray(Charsets.US_ASCII))
            put(1)
            put(1) // mono
            putShort(preSkip.toShort())
            putInt(SAMPLE_RATE)
            putShort(0) // output gain
            put(0) // mapping family: mono/stereo
        }.array()

    private fun createOpusTags(): ByteArray {
        val vendor = "YAGODKA NEXT".toByteArray(Charsets.UTF_8)
        return ByteBuffer.allocate(8 + 4 + vendor.size + 4)
            .order(ByteOrder.LITTLE_ENDIAN)
            .apply {
                put("OpusTags".toByteArray(Charsets.US_ASCII))
                putInt(vendor.size)
                put(vendor)
                putInt(0) // user comments
            }.array()
    }

    private fun oggCrc(data: ByteArray): Int {
        var crc = 0
        data.forEach { value ->
            crc = crc xor ((value.toInt() and 0xFF) shl 24)
            repeat(8) {
                crc = if (crc < 0) (crc shl 1) xor 0x04C11DB7 else crc shl 1
            }
        }
        return crc
    }

    private fun putIntLe(target: ByteArray, offset: Int, value: Int) {
        for (index in 0 until 4) target[offset + index] = (value ushr (index * 8)).toByte()
    }

    private fun putLongLe(target: ByteArray, offset: Int, value: Long) {
        for (index in 0 until 8) target[offset + index] = (value ushr (index * 8)).toByte()
    }

    private companion object {
        const val FLAG_BOS = 0x02
        const val FLAG_EOS = 0x04
        const val SAMPLE_RATE = 48_000
        const val FRAME_SAMPLES = 960L
    }
}
