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
- Library check, lint and 22 release tests pass. Nix check passed on the
  initial five-format revision. scripts/measure.py --verify passed all
  long converted seeks, 155–225x real time, peak RSS below 3 MiB.
- SirenSynth migrated scans, preserved unsupported entries, versioned
  analysis and changed installed checks to synthetic fixtures. Nix,
  desktop, Controller and five-minute local/voice soaks passed. A rapid
  switch stall was fixed by releasing fully buffered fades at 56f4de4.
  Concurrent workers passed 10 repeats, single-CPU release and ASan.

Next finish docs, repeat final clean Git consumer and standalone checks,
refresh the application snapshot and repeat packaged checks and soaks.
No open blocker. OS calls can delay cancellation. Temporary development
logs and original independent reference data are in /tmp/ssaf.
