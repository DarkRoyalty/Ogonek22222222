# Yagodka Voice Studio

This module owns voice-note capture and audio-processing policy. It is kept in the
top-level repository and staged into the pinned Fast Messenger checkout as
`feature:voice-studio` during the build.

## Current foundation

- Android platform Ogg/Opus capture (Android 10+).
- Mono capture at 48 kHz with profile-based bitrate.
- Original, Clean, and Studio capture profiles.
- Optional platform NoiseSuppressor when the device exposes it.
- Pause/resume, stop/finalize, and cancel operations.
- No equalizer, artificial reverb, or fake studio effects.

## Next integration steps

- Runtime microphone permission and recording controls in the conversation composer.
- Recording timer, waveform/level meter, preview, and re-record flow.
- VK upload-server request, multipart upload, docs.save response mapping, and
  messages.send attachment serialization.
- Device testing across different microphones and Android versions.

Platform noise suppression is hardware/OS dependent. This module does not claim
to reconstruct clipped audio or make every microphone sound identical.
