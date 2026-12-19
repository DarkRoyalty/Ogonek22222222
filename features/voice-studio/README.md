# Yagodka Voice Studio

Voice Studio is an original, device-local recording workspace plus the in-chat voice-message capture pipeline.

## Studio workspace

- Dedicated Voice Studio panel in the Yagodka Tools hub.
- Microphone permission flow, recording timer and live input-level meter.
- Original, Clean and Studio capture profiles.
- Adjustable Opus bitrate (48–128 kbit/s).
- Optional system NoiseSuppressor, AcousticEchoCanceler and AutomaticGainControl.
- Private on-device library for recordings.
- Import audio through Android's document picker.
- Preview, rename, export through Storage Access Framework and delete recordings.
- Voice capture settings are shared with the app's main Settings screen.
- Leaving the screen cancels an unfinished capture; saved recordings remain in the private app directory.

## Audio pipeline

`AudioRecord → optional capture effects → PCM speech DSP → Concentus Opus → Ogg Opus`

- Real-time mono PCM capture at 48 kHz.
- Pure-Java Concentus Opus encoder.
- Ogg Opus container writer with OpusHead, OpusTags, page checksums and end-of-stream granule trimming.
- Original profile preserves the capture signal; Clean and Studio apply progressively stronger dynamics processing.
- Dedicated capture thread; microphone reads and encoding do not run on the Compose UI thread.

## In-chat delivery

The composer can record, stop, cancel, preview and send a voice message through the documented VK audio-message upload flow. The account token is not attached to the external upload host.

## Compatibility and limitations

- Android system audio effects are optional and may be unavailable or behave differently by device.
- Imported files are stored with an OGG filename; the import picker should be used for OGG/Opus audio until transcoding is added.
- The panel does not claim to provide studio-grade restoration or remove clipping from an already distorted recording.
- Files remain local unless the user explicitly exports or sends them.
