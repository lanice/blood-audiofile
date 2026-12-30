# Synthetic vectors

All 15 files are original, locally generated test signals under the
[project's MIT license](../LICENSE). They contain no input recordings.
The encoders and reference decoders are not distributed with the vectors.

The twelve `t{44100,48000}-{1,2}.{mp3,ogg,opus}` files were made with
FFmpeg 9.0.1 (libmp3lame quality 3 for MP3). Each uses 6.123 seconds of a
synthetic chirp at the input rate and channel count in its name. The input was
rounded to 24-bit PCM. At time t in seconds the left or only signal is
0.31 sin(2π(401t + 13t²)) + 0.07 sin(2π7901t). The right channel is
0.2 cos(2π(907t + 17t²)). No encoder is needed for verification.

Vorbis uses libvorbis quality 4. Opus uses libopus at 128 kbit/s,
including conversion from 44.1 kHz for the corresponding input vectors.
PCM checkpoints in the tests are independent native-rate f32 decodes
of the same vectors from the development reference. Tests never invoke it.

`silk.opus` and `hybrid.opus` are synthetic 48 kHz signals encoded
locally with libopus 1.6.1, VOIP application and voice signal hint,
20 ms packets at 10 kbit/s mono and 28 kbit/s stereo respectively.
There are 281123 frames, 312 frames of pre-skip and 25 packets per
full page. Channel k (0 or 1) uses time t in seconds and the signal

    (0.25 sin(2π((203 + 58k)t + 17t²)) + 0.04 cos(2π3801t)) (0.7 + 0.3 sin(21t))

Independent libopus float checkpoints cover continuous decode and a
fresh decoder starting at granule 96000 before output frame 140561.

`cbr.mp3` holds 157 complete MPEG-1 Layer III frames at 128 kbit/s
from the same 44.1 kHz stereo chirp (libmp3lame). The metadata frame
and tags were deliberately omitted to exercise uncertain duration.
