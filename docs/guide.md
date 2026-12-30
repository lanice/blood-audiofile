# Reading audio files

## Try it from this repository

With Nix flakes enabled, run from the checkout root:

```sh
out=$(nix build --no-link --print-out-paths)
"$out/bin/audiofile-inspect" vectors/t44100-2.mp3 --stereo 0 133333 300000
"$out/bin/audiofile-probe" vectors/t48000-2.opus scan
```

Nix tests the library, builds the [examples](../example/) and exercises
both output modes. The inspector
prints metadata, the actual position after each seek, sample count, bytes
fetched and elapsed microseconds. Omit `--stereo` for native output. The
[probe](../example/probe.blood) accepts `PATH native|stereo [DEST [OFFSET COUNT]]`.
It measures a full decode or writes headerless little-endian float32 PCM
to a **new** file. Offset and count are output frames. Use `PATH scan`
for a timed search for the first and last samples at or above −60 dBFS
in 48 kHz stereo output.

## Install as a Git dependency

Save this as `package.blood` in a new directory. The Git repository is a workspace:
`path: "audiofile"` selects the library, not the example programs.

```blood
Package {
    name: "player"
    toolchain: "0.0.26"
    deps: [
        Dep {
            name: "audiofile"
            source: .Git {
                url: "https://github.com/lanice/blood-audiofile.git"
                tag: "v0.1.0"
                path: "audiofile"
            }
            caps: [.Fs]
        }
    ]
}
```

To pin a specific commit instead, replace `tag` with `rev` and use the full
40-character commit SHA as its value. For a local checkout, also change
`url` to `file:///absolute/path/to/blood-audiofile` and use the result of
`git rev-parse HEAD` from that checkout.

Save this as `main.blood`. It seeks to one second in the output, then reads
up to 20 ms. The caller supplies `std.sys.Fs`; `.Env` and `.Stdio` are for
this command line only. The library needs no FFI grants, callbacks, process
access or network capability.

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
    } catch {
        e => {
            std.sys.Stdio.eprintln("$e")
            1u8
        }
    }
}
```

With Git, Blood 0.0.26 and Clang on `PATH`, run the following, substituting
a supported local file for `song.mp3`:

```sh
blood pkg lock
blood pkg fetch
BLOOD_OFFLINE=1 blood check
BLOOD_OFFLINE=1 blood build player.main --release -o player
./player song.mp3
```

Commit the resulting `package.lock`. It pins the resolved Git revisions and
content hashes. The consumer resolves its own dependencies: `audio` and
`flac` follow the Blood toolchain version, so keep the `toolchain` pin.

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
  Nonfinite float WAV values become zero. Layer III samples are capped at
  ±4 before output conversion.
- A successful read fills the request or returns the remaining complete
  frames. An empty vector means EOF, including subsequent reads until seek.
  Invalid request sizes fail with `.Limit` without consuming samples. An
  I/O, format or decode failure during read, scan or seek is terminal and returns
  an error even if some samples had already been decoded for that request.
  Errors are `.Io`, `.Unsupported`, `.Invalid`, `.Limit` or `.Cancelled`.
- `scan(n, matches)` takes the same 1–65,536 frame range as `read(n)` and returns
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
| Ogg Opus | Single logical stream, separate header and audio pages, mapping family 0. Header pre-skip and gain, granule origin and final-packet trim. Exact decoded length. | Page search with at least 500 ms of history when available. Speech prediction can differ slightly from continuous decode after a restart. See [measurements](../BENCHMARKS.md). |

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
