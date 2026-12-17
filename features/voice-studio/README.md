# Yagodka Voice Center

Voice Center owns the in-chat voice-note capture pipeline and its persistent recording controls.

## Audio pipeline

`AudioRecord → capture effects → PCM speech DSP → Concentus Opus → Ogg Opus → VK`

- Real-time mono PCM capture at 48 kHz.
- Pure-Java Concentus Opus encoder with configurable 48–128 kbit/s bitrate.
- Ogg Opus container writer with OpusHead, OpusTags, page checksums and end-of-stream granule trimming.
- Original, Clean and Studio processing profiles.
- High-pass/DC removal, profile-based compression and peak limiting before encoding.
- Optional Android NoiseSuppressor, AcousticEchoCanceler and AutomaticGainControl attached to the AudioRecord audio session.
- Dedicated capture thread; microphone reads and Opus encoding do not block the Compose UI.
- Runtime microphone permission, recording timer, preview, cancel and VK upload.

## Compatibility

- AudioRecord capture is supported on the app's Android API range.
- Opus is encoded in software through Concentus, so the app does not depend on a device-specific Opus hardware encoder.
- System audio effects are optional and may be unavailable or behave differently across devices.
- The original profile avoids the software speech-processing stage; Clean and Studio apply progressively stronger dynamics processing.
- Voice capture does not promise to make different microphones identical or reconstruct clipped audio.

## VK delivery

The final file is Ogg Opus and is uploaded through VK's audio-message upload flow before sending the resulting `audio_message` attachment.
