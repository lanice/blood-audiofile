# Changelog

## 0.1.6

Build and test with Blood 0.0.30. Its `audio` and `flac` packages are unchanged.
No decoder or API changes.

## 0.1.5

Build and test with Blood 0.0.29, including its `audio` and `flac` packages.
No API changes. Blood's FLAC decoder now rejects a file that switches between
fixed and variable block sizes partway through, which RFC 9639 forbids. Such a
file fails with `Error.Invalid` at the switch.

## 0.1.4

Build and test with Blood 0.0.28, including its `audio` and `flac` packages.
No decoder or API changes.

## 0.1.3

The Nix development shell no longer pulls in the compiler's whole build
environment. No decoder or API changes.

## 0.1.2

Build and test with Blood 0.0.27, including its `audio` and `flac` packages
and updated third-party notices. No decoder or API changes.

## 0.1.1

The `audiofile` Git package now includes the upstream notices alongside its
MIT license. Applications can redistribute the [notices](audiofile/notices/)
without fetching the rest of the repository. No decoder or API changes.

## 0.1.0

Initial release of `audiofile`, a pure Blood library for reading and
seeking in local audio files without decoding the entire file first.

- Read WAV, native FLAC, MPEG-1 Layer III (MP3), Ogg Vorbis and Ogg Opus.
- Get source and output metadata, including exact, estimated or unknown
  durations. Read interleaved `f32` samples at the native rate or convert
  to 48 kHz stereo.
- Seek by output frame, scan for the first and last matching frames in a
  block, and cancel reads, scans and seeks cooperatively.
- Try the `audiofile-inspect` and `audiofile-probe` examples with the
  included synthetic test vectors.

**Compatibility:** Blood 0.0.26 on x86_64 Linux, with only the `.Fs`
capability granted to `audiofile`. Use the `audiofile` Git subdirectory
at `v0.1.0`. The project is MIT licensed; dependencies retain their own
licenses.

**Limits:** Regular files up to 1 TiB, mono or stereo at 44.1 or 48 kHz
(Opus decodes at 48 kHz), and 1–65,536 output frames per read or scan.
The first long MP3 seek may walk most of the file. Predictive Opus samples
after a seek can differ from continuous decoding. Calls are synchronous;
cancellation cannot interrupt blocking I/O. There is no playback backend.
