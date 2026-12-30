# audiofile

A pure Blood reader for seekable local WAV, FLAC, MP3, Ogg Vorbis and
Ogg Opus. Open a regular file once, read interleaved floats in bounded
chunks, and seek the same stream without a full-file decode. The reader
does no playback, mixing, device selection, networking or process spawning.

Package **0.1.0** targets Blood **0.0.26** on x86_64 Linux. The Nix
flake pins the tested toolchain. This project is [MIT licensed](LICENSE).

## Try it from this repository

```sh
nix flake check -L
out=$(nix build --no-link --print-out-paths)
"$out/bin/audiofile-inspect" vectors/t44100-2.mp3 --stereo 0 133333 300000
nix develop -c scripts/consumer
```

The first command checks and tests the library, release-builds the separate
[example member](example/) and exercises both output modes. The inspector
prints metadata, the actual position after each seek, sample count, bytes
fetched and elapsed microseconds. Omit `--stereo` for native output. The
[probe](example/probe.blood) accepts `PATH native|stereo [DEST [OFFSET COUNT]]`.
It measures a full decode or writes headerless little-endian float32 PCM
to a **new** file. Offset and count are output frames. Use `PATH scan`
for a timed search for the first and last samples at or above −60 dBFS
in 48 kHz stereo output.

## Install as a Git dependency

Use the `audiofile` subdirectory of a Git commit. Until owner-approved
publication, the following installs from an accessible local Git repository.
Run in a new consumer directory, with Blood 0.0.26 on PATH.

```sh
library=/absolute/path/to/blood-audiofile
revision=$(git -C "$library" rev-parse --verify HEAD)
cat > package.blood <<END
Package {
    name: "player"
    toolchain: "0.0.26"
    deps: [
        Dep {
            name: "audiofile"
            source: .Git { url: "file://$library", rev: "$revision", path: "audiofile" }
            caps: [.Fs]
        }
    ]
}
END
```

Save this example as `main.blood`. The caller provides `std.sys.Fs`.
The Env and Stdio needs are only for this command line. The dependency
requires no native grants, callbacks, process access or network capability.

```blood
namespace player

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.is_empty() { return 2 }
    try {
        let stream = audiofile.open(args[0], .Stereo48)?
        defer stream.close()
        std.sys.Stdio.eprintln("${stream.info()}")
        let at = stream.seek(48000)?
        let pcm = stream.read(960)?
        std.sys.Stdio.eprintln("At $at, read ${pcm.len() / 2} stereo frames")
        0u8
    } catch { e => { std.sys.Stdio.eprintln("$e"); 1u8 } }
}
```

```sh
blood pkg lock
blood pkg fetch
BLOOD_OFFLINE=1 blood check
BLOOD_OFFLINE=1 blood build player.main --release -o player
./player "$library/vectors/t44100-2.mp3"
```

Commit your `package.lock`. The [clean consumer check](scripts/consumer)
builds a new package in a temporary directory with an empty package
cache. It verifies the library commit and all three transitive content
hashes, then checks, builds and runs offline. After publication use the
approved HTTPS URL and the resolved full commit in the same dependency.

## Stream contract

- `audiofile.open(path)` returns a single-owner linear `Stream` with native
  output. Pass `.Stereo48` for 48 kHz stereo. The file must stay unchanged
  until `close()`. Only the supplied local path is opened. Embedded paths,
  URLs, cover art and playlists are never followed. The reader checks the
  bytes independently of the suffix. Opening validates the header and a
  bounded amount of other data. Read to EOF to check the full payload.
- `info()` describes the **source** format, sample rate, channel count and
  duration. `output_info()` retains the source format identifier and reports
  the **output** rate, channels and duration. `.Exact(n)` comes from the
  container or packet count and assumes a valid complete file.
  `.Estimated(n)` is advisory. `.Unknown` means length is unavailable.
  Durations count frames per channel in the corresponding coordinate system.
- `position()` is the zero-based **output** frame of the next read. It starts
  at zero. `read(n)` accepts 1 through 65,536 frames and returns an owned
  `Vec<f32>`. A frame is one mono sample or a left/right pair. Divide
  `pcm.len()` by the output channel count for the number of frames. All
  samples are finite. The nominal scale is ±1, with possible headroom.
  Nonfinite float WAV values become zero. Layer III output is capped at ±4.
- A successful read fills the request or returns the remaining complete
  frames. An empty vector means EOF, including subsequent reads until seek.
  Invalid request sizes fail with `.Limit` without consuming samples. An
  I/O, format or decode failure during read or seek is terminal and returns
  an error even if some samples had already been decoded for that request.
  Errors are `.Io`, `.Unsupported`, `.Invalid`, `.Limit` or `.Cancelled`.
- `scan(n, matches)` consumes the same frames as `read(n)` and returns
  `Scan { frames, span }` without allocating a PCM result. The span
  `.Some((start, end))` runs from the first matching frame through the
  last, with an **exclusive** end. Both offsets are relative to the
  start of this request. Either channel can match. A nonempty block
  with no matches has `.None` and still advances. Only zero frames
  means EOF. Scans, reads and seeks share one cursor.
- The predicate, for example `{ x => x.to_f64().abs() >= 0.001 }`, must
  depend only on the sample value. The scan decodes all intervening
  packets, checking errors as usual. It searches block edges in either
  direction and skips unnecessary filter evaluations. Near-threshold
  material with few matches may still require rendering every sample.
- `seek(frame)` is absolute in output frames. It returns the actual position,
  clamping at the end even if metadata is approximate or absent. Reads after
  a successful seek start on that frame. For a time in seconds, supply
  `round(seconds * output_rate)` for nearest-frame playback. There is no
  fractional frame or implicit time conversion in the API.
- `cancel()` stops future reads, scans and seeks. `read_until(n, cancelled)`,
  `scan_until(n, matches, cancelled)` and `seek_until(frame, cancelled)`
  accept a zero-argument cancellation predicate. A true
  result at a checkpoint permanently cancels the stream. Checkpoints
  occur before work and between blocks or seek steps. Calls are synchronous.
  Run on a worker for interactive playback. Neither cancellation nor a
  caller-side deadline can interrupt a blocking filesystem call or a
  packet already being decoded. Always `defer stream.close()`, including
  after errors or cancellation. Closing consumes the stream.
- `bytes_read()` counts encoded bytes fetched by the reader, including
  read-ahead and repeated requests. A seek within an existing window can
  fetch zero bytes. It does not measure physical disk traffic.

### Output conversion

Native output retains source order, count and rate after codec delay and
padding adjustments. Stereo output splits mono at 1/√2 per channel. For
44.1 kHz, a sliding stereo window uses the first-party polyphase
Blackman-windowed sinc filter bank. It retains 31 frames of history and
32 of lookahead. The 1,764-frame input step is exactly 1,920 output
frames, with fractional phase preserved across arbitrary reads.
The output length is `ceil(source_frames × 160 / 147)`. The filter
uses zero extension at both ends. A seek resets the window one
147-input-frame cycle before the containing phase boundary, clamped
at the start. The reader reconstructs history and skips output up to
the requested coordinate.

## Supported input and seek work

All inputs are regular files up to 1 TiB. Sources have one or two channels
at 44,100 or 48,000 Hz. Opus uses its 48,000 Hz decoding clock regardless
of the encoder's input-rate field. No arbitrary output rates or channel
layouts are exposed.

| Content | Limits and timing | How a jump works |
| --- | --- | --- |
| RIFF WAVE | Little-endian signed PCM 16/24/32 or IEEE float32. Matching extensible subtypes with valid bits equal to the container width or zero. First frame-aligned data chunk after fmt. Exact length. | Direct byte offset. |
| Native FLAC | 16/24 bits. STREAMINFO sample count is exact when nonzero, otherwise unknown. Frames up to 512 KiB. | Bisect byte offsets, find a sync word, validate the header CRC and decode a complete CRC-checked frame. Use its frame or sample number. |
| MP3 | MPEG-1 Layer III, constant and variable bitrate. Leading ID3v2 and trailing ID3v1. Xing/Info frame counts give exact length. Recognized LAME, Lavc and Lavf fields compensate encoder padding and 529 synthesis samples. Otherwise the packet samples remain intact. Without counts, duration is estimated from the first bitrate. | Lazily walk headers from the nearest sparse checkpoint. Preroll up to 14 packets to rebuild the bit reservoir, overlap and synthesis state. |
| Ogg Vorbis | Single logical stream, separate header and audio pages. Exact granule length, first-page offset and final-packet trim. | Bisect CRC-checked pages, recover any continued packet, prime the preceding block for overlap, then decode to the target. |
| Ogg Opus | Mapping family 0. Header pre-skip and gain, granule origin and final-packet trim. Exact decoded length. | Page search with at least 500 ms of history when available. Speech prediction can differ slightly from continuous decode after a restart. See [measurements](BENCHMARKS.md). |

Read windows normally fetch 64 KiB. RIFF and FLAC metadata traversals
are bounded by 16 MiB and 1,024 entries. RIFF fmt is at most 4 KiB.
Leading ID3v2 tags are limited to seven and 16 MiB combined. The MP3
index starts at every 128th packet, doubles spacing at capacity and
stores up to 4,096 offsets (32 KiB of entries). A first long jump can
read most of an MP3 to find exact frame boundaries. It skips payload
decoding until preroll. FLAC and Ogg use no per-file packet index.
FLAC search lookahead is at most two maximum packets plus 16 bytes.
Ogg pages are at most 65,307 bytes. Packets including headers are limited
to 256 KiB, with at most 1,024 pages in a continuation search. One page
of completed packets and a partial packet can be buffered. Ogg streams
require valid lacing, sequence, checksums and an end page. Final trimming
must fit the last packet.

This reader excludes RF64, big-endian WAV, free-format
and VBRI MP3, APE tags, chained or multiplexed Ogg, multichannel surround,
AAC, MP4 and video. It exposes technical metadata only. It rejects reported
decoder errors, including concealed packet failures, and does not attempt
damaged-stream recovery. Unchecked payload bits or the loss of complete
packets in a stream with no declared count can be indistinguishable from
valid audio. Seek validates the frames it needs and can bypass damage
elsewhere. FLAC frame CRCs are checked without a full-stream MD5 pass.

## License and dependencies

The [MIT license](LICENSE) covers this project's code, examples and
[synthetic test vectors](vectors/README.md). A copy is included in the
[Git package](audiofile/LICENSE). Dependencies retain their own terms.
When redistributing binaries, include the project license and applicable
upstream notices. The Nix examples install `LICENSE` and the complete
[notices](notices/) under `share/doc/audiofile/`. If you fetch only the
`audiofile` package, get the notices from the same repository revision.

[The manifest](audiofile/package.blood) and [lock](package.lock) pin the
tested graph. The Nix flake pins the compiler archive, nixpkgs and a
fixed-output hash of the fetched package cache. Checks and release builds
use the cache offline. The only library grant is filesystem access.

- [Blood 0.0.26](https://github.com/anomalyco/blood/tree/5e39bf1df33b6f948a10ad29dc8060682bf0233d)
  supplies the unmodified `flac.Decoder` framed API and
  `audio.PolyphaseResampler` under the [upstream MIT license](notices/blood/LICENSE).
  See also Blood's [third-party notices](notices/blood/THIRD-PARTY-NOTICES.md),
  including standard-library math credits, and [Unicode license](notices/blood/UNICODE-LICENSE.txt).
  The window and stereo evaluator in [convert.blood](audiofile/convert.blood)
  specialize the pinned filter layout for 44.1 to 48 kHz. Tests check
  bit-for-bit agreement with two upstream `audio.MonoResampler` instances.
- [Korotkoff v0.4.0](https://github.com/sithtoast/korotkoff/tree/74a31bdc8fef8cc3ad9e19e5a5a8922b964d40f8)
  supplies unmodified Layer III, Vorbis and Opus packet decoders.
  Whole-file open and packet indexes are avoided. The reader uses
  `mp3.State.decode` to distinguish startup reservoir misses, and checks
  the Vorbis and Opus decoders' `bad` counters. Framing, validation,
  buffering, seeking and conversion orchestration live here. Preserve
  the [MIT license](notices/korotkoff/LICENSE), full
  [third-party notices](notices/korotkoff/THIRD-PARTY.md) including the
  RFC 6716 terms, and the [Apache text](notices/korotkoff/licenses/Apache-2.0.txt).
  Some upstream notices concern formats this library does not expose.

```sh
nix develop -c blood check
nix develop -c blood lint
nix develop -c blood test
nix develop -c blood test --release --asan
nix develop -c blood test --release --ubsan
nix develop -c blood test --release --guard
nix develop -c python3 scripts/measure.py --verify
```

See the [fixture origins](vectors/README.md), [measurements and
tolerances](BENCHMARKS.md) and [handoff](RESUME.md). Standard checks use
only synthetic fixtures and offline test vectors.

## Owner-only release steps

1. Review third-party notices and vector provenance.
2. Review the API, limitations and measurements. Verify the manifest
   version, clean Git status, lock file and Nix hashes. Run the commands
   above, `nix flake check -L` and `nix develop -c scripts/consumer` on
   the exact candidate. Recheck the packaged SirenSynth snapshot.
3. Only with owner approval, select the public repository and publish
   the reviewed commit. Verify a clean external HTTPS consumer, confirm
   the intended commit for `v0.1.0`, then handle tagging and release.
   Change downstream pins only after those checks.
