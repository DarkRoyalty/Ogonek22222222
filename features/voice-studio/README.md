# Yagodka Voice Center

Voice Center owns the in-chat voice-note capture pipeline and its persistent recording controls.

## Capture

- Android platform Ogg/Opus encoding (Android 10+).
- Mono capture at 48 kHz.
- Original, Clean, and Studio capture profiles.
- Configurable Opus bitrate: 48 / 64 / 96 / 128 kbit/s.
- Runtime microphone permission, recording timer, preview, re-record and send.
- VK upload-server request, multipart upload, docs.save mapping and messages.send attachment serialization.

## Device audio processing

- Optional platform NoiseSuppressor.
- Optional AcousticEchoCanceler.
- Optional AutomaticGainControl.
- Effects are attached to the active recorder audio session and released when recording stops or is cancelled.
- Availability and processing quality depend on the Android device and its audio implementation. Unsupported effects are skipped safely.

The app does not claim to reconstruct clipped audio, emulate a studio microphone, or make different microphones sound identical. The controls use only platform processing exposed by the device.
