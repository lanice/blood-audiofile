# blood-audiofile

Stream and seek through local audio files in pure [Blood](https://github.com/anomalyco/blood). Read only the frames you need, without decoding the whole file first.

- **Input:** WAV, FLAC, MP3, Ogg Vorbis and Ogg Opus. Mono or stereo, 44.1 or 48 kHz.
- **Output:** interleaved `f32` samples at the source rate or converted to 48 kHz stereo.

## Install

From a Blood 0.0.26 project on x86_64 Linux:

```sh
blood pkg add https://github.com/lanice/blood-audiofile.git --tag v0.1.0 \
  --name audiofile --path audiofile --caps Fs
blood pkg lock
```

## Read 20 ms at the one-second mark

```blood
let stream = audiofile.open(path, .Stereo48)?
defer stream.close()
let at = stream.seek(48000)?
let pcm = stream.read(960)?
```

Positions and read sizes count **output frames**. A stereo frame contains two samples. An empty read means end of file.

[Complete example](docs/guide.md#install-as-a-git-dependency) · [Stream API](docs/guide.md#stream-contract) · [Format limits](docs/guide.md#supported-input-and-seek-work) · [Benchmarks](BENCHMARKS.md) · [Tests](docs/testing.md)

[Changelog](CHANGELOG.md) · [MIT license](LICENSE) · [Third-party notices](THIRD_PARTY.md)
