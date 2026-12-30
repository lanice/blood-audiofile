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
- Analysis follow-up after 72bb029. MonoResampler.emit_next accounted
  for 90.5% of sampled CPU time on a 44.1 kHz WAV. 3d5b78d shares a
  contiguous stereo window and 74f38f3 scans output spans without
  filtering every interior sample. All packets still decode. a079fb4
  removed the extra Ogg buffer and a00afdf detects silent windows.
- All 32 tests passed uncached in development, release, ASan, UBSan and
  guard modes. Clean check, lint and release builds. Full PCM matched
  72bb029 byte for byte on 20 files. 110 converted seeks and scan spans
  passed. See BENCHMARKS.md.
- c0b93b7 passed Nix build and checks, fresh Git consumers, 512 seek
  cancellations under a 24-fd limit, 360 more jumps and an 8.73 h VBR
  test (42.7 ms first jump, 0.18 ms repeat, 2372 KiB RSS).
- SirenSynth 46ef571 uses scan summaries. f07a472 schedules up to three
  background files separately from playback. 7fbc0f6 fixed a race in
  the concurrency test. d4ead71 batches cache writes. Against the initial
  Blood build, paired analysis medians dropped from 17.77 to 3.21 s
  for 51 minutes and 3.66 to 0.36 s for 100 short Tracks. All cache
  entries matched. Opus still spends most of its time decoding packets.
  See SirenSynth docs/audiofile-comparison.md.
- An independent archive produced the same installed package. All 356
  Blood and 37 integration tests passed offline, plus Nix checks, 100
  single-CPU worker trials and five-minute audio, Controller and private
  voice soaks. No silent frames in 150 switches under analysis load.

No implementation blocker. Kernel I/O can delay cancellation and joins.
For each new revision run the README checks and scripts/consumer before
refreshing SirenSynth. Its docs/audiofile-dependency.md and docs/native-audio.md
record the packaging procedure and isolated verification. The next gate
is owner review of the API, licensing and distribution. No publication
or tagging without approval.
