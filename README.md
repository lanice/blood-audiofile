# blood-audiofile

Read and seek through local audio files in pure [Blood](https://github.com/anomalyco/blood).
You can preview a clip or scan a long recording without loading the whole file into memory.

- Decode **WAV, FLAC, MP3, Ogg Vorbis and Ogg Opus** in bounded chunks.
- Read interleaved `f32` samples at the source rate or convert to 48 kHz stereo.
- Seek by output frame and read from the new position on the same stream.
- Scan for samples above a threshold without allocating a sample buffer for each block.

## Install

From a Blood 0.0.26 project on x86_64 Linux:

```sh
blood pkg add https://github.com/lanice/blood-audiofile.git --tag v0.1.0 \
  --name audiofile --path audiofile --caps Fs
blood pkg lock
```

The library only needs filesystem access. It has no native bindings and starts no external processes.

## Read a clip

This program seeks to the one-second mark and reads up to 20 ms of audio.
Save it as `main.blood` in a package named `player`.

```blood
namespace player

pub fn main() -> u8 needs { std.sys.Env, std.sys.Fs, std.sys.Stdio } {
    let args = std.os.args()
    if args.is_empty() { return 2 }
    try {
        let stream = audiofile.open(args[0], .Stereo48)?
        defer stream.close()
        let at = stream.seek(48000)?
        let pcm = stream.read(960)?
        std.sys.Stdio.eprintln("At frame $at, read ${pcm.len() / 2} stereo frames")
        0u8
    } catch {
        e => {
            std.sys.Stdio.eprintln("$e")
            1u8
        }
    }
}
```

```sh
blood build player.main --release -o player
./player song.mp3
```

Both `seek` and `read` count **output frames**. At 48 kHz, 960 frames span
20 ms. Each stereo frame has two samples, so a full read returns 1,920 floats.
An empty read means end of file. Omit `.Stereo48` to keep the source rate and channel count.

## Limits

- Input must be a regular file with one or two channels at 44.1 or 48 kHz.
- The first long MP3 seek may walk most of the file. Opus samples after a seek can differ slightly from continuous decoding.
- Calls are synchronous. For interactive playback, decode on a worker and pass the samples to your own audio output.

## Documentation

[Getting started](docs/guide.md#install-as-a-git-dependency) · [Stream API](docs/guide.md#stream-contract) · [Format limits](docs/guide.md#supported-input-and-seek-work) · [Benchmarks](BENCHMARKS.md) · [Tests](docs/testing.md)

[Changelog](CHANGELOG.md) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY.md)
