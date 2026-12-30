# Testing blood-audiofile

Run from the repository root. Initial Nix inputs and
package fetches require network access or local caches and Git mirrors.
The development shell uses your Blood package cache, separate from the
flake build's fixed-output cache.

```sh
nix flake check -L
nix develop -c blood pkg fetch
nix develop -c scripts/consumer
```

The [consumer check](../scripts/consumer) loads `HEAD` via local Git into a
new project with an empty package cache. Its lock and fetch steps require
access to the upstream Git repositories even if your usual cache is full.
It checks the library revision and all three transitive content hashes,
then checks, release-builds and runs the inspector and probe offline.

With the dependencies cached, run the full offline suite:

```sh
export BLOOD_OFFLINE=1
nix develop -c blood check
nix develop -c blood lint
nix develop -c blood test
nix develop -c blood test --release
nix develop -c blood test --release --asan
nix develop -c blood test --release --ubsan
nix develop -c blood test --release --guard
nix develop -c python3 scripts/measure.py --verify
```

Tests use only synthetic fixtures. Verification compares seek results and
scan boundaries with linear PCM in a private temporary directory. Allow
about 550 MB of scratch space. See [measurements and tolerances](../BENCHMARKS.md).
