# Audiofile handoff

Local work only. Owner retains licensing, publication, remote and tag decisions.
SirenSynth baseline efc73b7 passed 347 Blood and 34 integration tests with
Blood 0.0.26. Exclude the unrelated naming note. Use private synthetic
fixtures, dummy/disk SDL, a private compositor and offline voice peers.

- d3590f1 proved bounded frame seeking with flac.Decoder and a clean Git
  consumer. Midpoint plus 960 frames in a 68 MiB FLAC read 720896 bytes
  in 1.38 ms. SirenSynth first played FLAC from a scoped pool at 4999af8.
- Added signed/float WAV, first-party streaming conversion, MP3 reservoir
  preroll and a capped sparse index, then CRC-checked Ogg. Use Korotkoff
  74a31bd packet APIs, never its whole-file open. Blood deps are 5e39bf1.
- Independent native PCM comparisons and 360 synthetic seek checks passed.
  SILK can differ from uninterrupted playback. A fresh libopus restart
  agreed within 9e-8. Keep 500 ms of Opus preroll.
- SirenSynth migrated scans, preserved unsupported entries, versioned
  analysis and replaced external fixtures. Nix, desktop, Controller and
  offline voice soaks passed. 56f4de4 released fully buffered fades.
  f7c49f9 fixed timeouts behind stalled I/O.
- c34200d tightened MP3 preroll errors, 7bdad66 validates extensible
  WAVE and 72a4576 tests shifted granules. 72bb029 passed the fresh Git
  and standalone archive checks. It is the initial Blood timing baseline.
- Analysis follow-up after 72bb029. A sampled release profile attributed
  90.5% of 44.1 kHz WAV time to MonoResampler.emit_next. A contiguous
  stereo window cut full conversion from ~3.8 s to 1.1 s for 613 s WAV.
  The same 20 files decoded bit-identically. Check, lint and 26 tests
  passed in development, release and ASan.
- 74f38f3 adds output-frame scans that decode every block and evaluate
  only the samples needed for the outer matching span. e950154 adds
  the release probe and verification. All 30 tests passed uncached in
  five modes. Independent PCM, 360 jumps, 110 converted seeks and scan
  spans passed. See BENCHMARKS.md for timings. c8fc89c passed a fresh
  Git consumer and offline Nix checks. SirenSynth 46ef571 uses summaries
  and f07a472 admits one to three files with separate playback capacity.
  Under pressure 150 Scene switches had zero silent frames after onset.
- a079fb4 removes the extra Ogg PCM buffer. a00afdf checks digital
  silence once per window. All 32 tests passed uncached in development,
  release, ASan, UBSan and guard modes. Clean check, lint, release builds,
  20 byte-identical comparisons, 110 converted seeks and scan verification.
- 8fb75f9 passed standalone Nix build and checks, fresh Git consumers,
  512 cancellations under a 24-fd limit, 360 more jumps and the 8.73 h
  sparse VBR test (50 ms initial jump, 0.23 ms repeat, 2372 KiB RSS).
  The installed comparison against 72bb029 reduced analysis from 19.69
  to 3.55 s for 51 minutes of synthetic Tracks, with identical cache
  entries. See BENCHMARKS.md and SirenSynth docs/audiofile-comparison.md.
  Opus cost remains dominated by the pinned packet decoder.

No implementation blocker. Kernel I/O can delay cancellation and joins.
For each new revision run the README checks and scripts/consumer before
refreshing SirenSynth. Its docs/audiofile-dependency.md and docs/native-audio.md
record the packaging procedure and isolated verification. The next gate
is owner review of the API, licensing and distribution. No publication
or tagging without approval.
