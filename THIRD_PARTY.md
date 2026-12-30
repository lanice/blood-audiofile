# License and dependencies

The [MIT license](LICENSE) covers this project's code, examples and
[synthetic test vectors](vectors/README.md). A copy is included in the
[Git package](audiofile/LICENSE). Dependencies retain their own terms.
When redistributing binaries, include the project license and applicable
upstream notices. Starting with v0.1.1, the Git package includes both
`LICENSE` and the [notices](audiofile/notices/) directory. Run
`blood pkg info audiofile --json` and look for `cache_path` to find them.
The Nix examples install both under `share/doc/audiofile/`.

[The manifest](audiofile/package.blood) and [lock](package.lock) pin the
tested graph. The Nix flake pins the compiler archive, nixpkgs and a
fixed-output hash of the fetched package cache. Checks and release builds
use the cache offline. The only library grant is filesystem access.

- [Blood 0.0.26](https://github.com/anomalyco/blood/tree/5e39bf1df33b6f948a10ad29dc8060682bf0233d)
  supplies the unmodified `flac.Decoder` framed API and
  `audio.PolyphaseResampler` under the [upstream MIT license](audiofile/notices/blood/LICENSE).
  See also Blood's [third-party notices](audiofile/notices/blood/THIRD-PARTY-NOTICES.md),
  including standard-library math credits, and [Unicode license](audiofile/notices/blood/UNICODE-LICENSE.txt).
  The window and stereo evaluator in [convert.blood](audiofile/convert.blood)
  specialize the pinned filter layout for 44.1 to 48 kHz. Tests check
  bit-for-bit agreement with two upstream `audio.MonoResampler` instances.
- [Korotkoff v0.4.0](https://github.com/sithtoast/korotkoff/tree/74a31bdc8fef8cc3ad9e19e5a5a8922b964d40f8)
  supplies unmodified Layer III, Vorbis and Opus packet decoders.
  Whole-file open and packet indexes are avoided. The reader uses
  `mp3.State.decode` to distinguish startup reservoir misses, and checks
  the Vorbis and Opus decoders' `bad` counters. Framing, validation,
  buffering, seeking and conversion orchestration live here. Preserve
  the [MIT license](audiofile/notices/korotkoff/LICENSE), full
  [third-party notices](audiofile/notices/korotkoff/THIRD-PARTY.md) including the
  RFC 6716 terms, and the [Apache text](audiofile/notices/korotkoff/licenses/Apache-2.0.txt).
  Some upstream notices concern formats this library does not expose.
