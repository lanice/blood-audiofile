# Audiofile handoff

Local only. Owner retains licensing, remote, publication and tag decisions.
SirenSynth baseline efc73b7, untracked naming note excluded. On Blood 0.0.26
nix develop -c make check passed 347 Blood and 34 integration tests.
Use isolated synthetic audio and private desktop/voice peers only.

Pinned packet codecs at Korotkoff 74a31bd, first-party flac and audio
at 5e39bf1. Avoid whole-file APIs. First milestone is bounded FLAC seeking,
then the application worker path and remaining codecs. Temporary synthetic
references and logs live in /tmp/ssaf. No blockers so far.

Framed FLAC milestone passed check, lint, two tests and release example.
Synthetic 68 MiB 24-bit stereo FLAC, 27,002,400 frames. Midpoint seek
plus 960 frames read 720,896 bytes in 1.38 ms. No packet index.
Next verify clean Git use, add WAV and streaming conversion.

Clean temporary file:// Git consumer fetched, locked, checked, release-built
and sought in long FLAC at d3590f1. WAV and malformed input tests pass (4/4).

Stereo48 conversion uses the pinned audio.MonoResampler, ceil tail and
phase-aligned history. Five tests, check and lint pass. Next integrate
the first path in SirenSynth, then add compressed packet readers.

SirenSynth snapshot e29a4fe integrated in a bounded, scoped worker pool.
Release headless FLAC, all 34 integration cases and six decoder/Preview
cases passed. Next add MPEG-1 Layer III and Ogg, then refresh the snapshot.

MP3 uses public State.decode to reject hidden failures. Seek walks headers
once, caches up to 4096 sparse points, prerolls 14 packets. 7 tests pass.
Four independent VBR comparisons matched lengths and peaked below 1.2e-6
absolute difference. Four FLAC decodes were identical to reference PCM.
Next implement Ogg page validation, granules, Vorbis overlap and Opus skip.

Ogg Vorbis and Opus page streaming pass 9 tests, check, lint and release
build. 360 development seek comparisons across all five formats, both
layouts and output modes matched linear samples exactly on synthetic input.
Independent Ogg PCM differences peaked at 2.99e-7 Vorbis and 2.82e-5 Opus.
Next add durable independent checks, Nix and finish the consumer migration.

Independent native checkpoints pass for 12 lossy vectors (10 tests total).
Standalone Nix flake check passed after selecting the wrapped Clang via
BLOOD_CC. Both release examples ran in the sandbox. Next verify fixtures,
hardening, long-file cost, fresh Git consumer and final integration.

First packaged five-format playback, cache upgrade, desktop session, Nix
checks and five-minute audio and private voice soaks passed in SirenSynth.
Ogg seeks now finish in a page window and reconstruct continued primers.
Unknown-size FLAC uses growing lookahead. Check, lint and 13 tests pass.
Next harden cancellation and malformed input, stress the worker pool,
measure the final build and refresh the application snapshot.
