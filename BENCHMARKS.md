# Streaming measurements

These are local observations on an Intel Core i7-12700H, NixOS x86_64,
Blood 0.0.26 release builds at a00afdf. Files were on a warm local
filesystem. Startup excludes process launch and includes opening the
source, initializing the decoder and converter, and the first read. A drive
that needs to wake or a remote mount may take much longer.

## Reproduce

```sh
nix develop -c python3 scripts/measure.py --verify
```

[The harness](scripts/measure.py) builds three tools in a private temporary
directory. It uses [synthetic vectors](vectors/README.md) and a
[streaming Blood writer](example/fixtures.blood). It neither downloads
audio nor invokes an external decoder. Allow about 550 MB of scratch space
at default settings. A quick run uses `--copies 3 --runs 1 --verify`.

- WAV and FLAC hold matching 24-bit stereo signals at 44.1 kHz, with
  66 or 6,600 blocks of 4,096 frames. FLAC has a known frame count but
  unspecified packet sizes. The VBR MP3 repeats complete independent
  packet sequences with updated Xing fields. Only the outer delay and
  padding are removed. The Ogg inputs repeat a complete interior audio
  page with new sequence numbers, granules and checksums. The original
  headers and end trim remain. These inputs exercise the reader, with
  intentional signal discontinuities at some repetitions.
- The probe reads 960 frames (20 ms) at 48 kHz stereo per call, checks
  each sample for finiteness, and measures the peak level. Throughput and
  first-audio time are medians across three fresh processes. Worst read
  and GNU time maximum resident set size (RSS) are maxima across those
  processes. RSS includes the executable and runtime. It excludes the
  fixture writer, Python harness, filesystem page cache and verification
  output. Encoded file bytes increased about 85–103 times on the long
  versions. Application-side buffers and simultaneous workers cost extra.
- The inspector times eleven alternating seeks and up to 960 frames of
  output after each on one newly opened stream. The order includes start,
  midpoint + 1, near end, frame 1, repeated midpoint, one-third, last five
  frames, EOF, past EOF, and frames 159 and 160. It verifies actual frame
  positions and short reads. Verification separately compares up to
  2,603 frames per point with a complete variable-chunk linear decode on
  disk. The linear reference stays outside the measured process.

## Results

Short files run about 6 s, long ones 612–616 s. All latency and throughput
columns below are for long inputs. The last column compares both sizes.

| Source | Long file bytes | First audio ms | Worst 960-frame read ms | Real time × | Worst seek + read ms | Short / long RSS KiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| WAV | 162,201,644 | 0.510 | 0.431 | 521.9 | 0.065 | 2536 / 2536 |
| FLAC | 46,580,666 | 0.395 | 0.500 | 371.8 | 1.290 | 2536 / 2536 |
| MP3 VBR | 5,394,652 | 0.651 | 0.416 | 352.3 | 0.740 | 2376 / 2536 |
| Ogg Vorbis | 2,771,145 | 2.608 | 0.346 | 298.6 | 1.367 | 2856 / 3016 |
| Ogg Opus | 17,145,437 | 0.726 | 0.532 | 208.3 | 6.636 | 2696 / 2696 |

| Midpoint + first 960 frames | First jump fetched bytes | Repeat fetched bytes | First / repeat ms |
| --- | ---: | ---: | ---: |
| WAV | 65,536 | 65,536 | 0.065 / 0.044 |
| FLAC | 720,896 | 720,896 | 1.290 / 1.184 |
| MP3 VBR | 2,686,976 | 65,536 | 0.740 / 0.243 |
| Ogg Vorbis | 783,684 | 783,684 | 1.014 / 0.909 |
| Ogg Opus | 914,298 | 914,298 | 5.379 / 3.196 |

The MP3 first jump walks headers across roughly half the file. Its
repeat uses the sparse index. File size can therefore affect first-jump
latency considerably on slow storage. The 20 ms comparison is useful for
sizing a worker queue. It is no real-time guarantee, particularly for
large metadata, long Ogg pages, contention or blocking I/O.

## Scanning

The release probe's `scan` mode consumes up to 48,000 output frames at
a time, testing either channel against −60 dBFS. The table gives median
total time and maximum block time in three runs. The harness checks frame
counts against full playback and `--verify` compares both boundaries
with a separate search in the linear PCM.

| Source | Long scan seconds | Worst block ms | Real time × | Short / long RSS KiB |
| --- | ---: | ---: | ---: | ---: |
| WAV | 0.077 | 0.582 | 7953 | 2536 / 2536 |
| FLAC | 0.395 | 1.047 | 1553 | 2536 / 2536 |
| MP3 VBR | 0.461 | 1.232 | 1336 | 2376 / 2536 |
| Ogg Vorbis | 0.755 | 2.308 | 811 | 2856 / 3016 |
| Ogg Opus | 2.878 | 9.212 | 213 | 2696 / 2696 |

A profile of 72bb029 on the same long WAV put 90.5% of CPU samples in
`audio.MonoResampler.emit_next`. The sliding window now evaluates both
channels together and scans can skip interior filter work. Decoding and
packet validation always run. These files have frequent matches. Very
quiet, nonzero audio can still require filtering the whole track.

Two additional 600 s stereo WAVs (16-bit at 44.1 kHz) illustrate this
limit. Digital silence took 0.073 s to scan. Low-level noise cycling
through the integer values −8 through 8 took 1.067 s. Both yielded
28,800,000 frames with no matches. Silence detection includes filter
history and lookahead, preserving ringing around an isolated impulse.

Opus already outputs 48 kHz. Its packet decoder accounted for most
of the measured cost, including about 65% in `turn_all` and `read_band`.

## Accuracy

Full stereo PCM matched 72bb029 byte for byte for all 15 checked-in
lossy files and the five short benchmark files. The converter also
matched the first-party mono filters exactly in boundary tests.
All 110 converted checks had the expected positions and lengths. The
largest absolute difference was 1.49e-8 (Opus). The other four matched
exactly. A further 360 jumps on the short mono and stereo inputs matched
linear output exactly in both output modes. The four extensible 24-bit
WAVs also matched independent lossless reference PCM bit for bit.
Independent native PCM checkpoints in the test suite complement
these self-comparisons. Full development comparisons against independent
decodes of mono/stereo signals at 44.1/48 kHz found maxima below 1.2e-6
for MP3, 3.0e-7 for Vorbis and 2.83e-5 for Opus. FLAC matched exactly.
The test allowances of 3e-6, 1e-6 and 5e-5 provide floating-point margin
while detecting a sample slip on the synthetic chirps. Another test checks
a converted 731 Hz sine against its analytic value to 1e-4, away from the
zero-extended edges.

Predictive Opus is a distinct case. With 500 ms minimum preroll on four
additional 10–60 kbit/s test encodings, the peak difference from continuous
libopus 1.6.1 was 0.004761 and the largest window RMS error was 0.002107
on a full scale of 1. With the same restart page, peak difference from
libopus was below 9e-8. The [SILK and hybrid tests](audiofile/ogg_tests.blood)
allow 0.006 against continuous output, require lower error at the requested
frame than at either neighbouring frame, and compare independent restart
checkpoints within 1e-6. These tolerances apply to the named vectors.
Other speech, gains and packet layouts can have different prediction tails.
