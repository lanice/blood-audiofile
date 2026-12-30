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
- c34200d tightened MP3 preroll error reporting. scripts/measure.py
  --verify passed 110 converted seeks, 155–228x real time on the long
  inputs and peak RSS below 3 MiB. See BENCHMARKS.md.
- df5eced passed standalone nix flake check -L, nix build --no-link,
  both fresh Git installation examples, blood check and lint (0 findings),
  release builds and all 23 uncached tests in development, release,
  ASan, UBSan and guard modes. This handoff update changes no source.
- SirenSynth migrated scans, preserved unsupported entries, versioned
  analysis and changed installed checks to synthetic fixtures. Nix,
  desktop, Controller and five-minute local/voice soaks passed. A rapid
  switch stall was fixed by releasing fully buffered fades at 56f4de4.
  Concurrent workers passed 10 repeats, single-CPU release and ASan.
- c334e5d passed both Git consumer and packaged archive checks. The app
  then gained a regression test and fix for timeouts behind stalled I/O.
- 7bdad66 validates the full extensible WAVE declaration. 72a4576 tests
  shifted Ogg granules. All 25 tests passed uncached in all five modes,
  with clean check, lint and release builds. Independent PCM, 360 jumps
  and all 110 measured seeks passed again. See BENCHMARKS.md for results
  under concurrent load.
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
  See BENCHMARKS.md. Next verify this documentation revision with Nix and
  the fresh consumer, refresh the snapshot and run the installed comparison.

No implementation blocker. Kernel I/O can delay cancellation and joins.
For each new revision run the README checks and scripts/consumer before
refreshing SirenSynth. Its docs/audiofile-dependency.md and docs/native-audio.md
record the packaging procedure and isolated verification. The next gate
is owner review of the API, licensing and distribution. No publication
or tagging without approval.
