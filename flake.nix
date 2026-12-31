{
  description = "Seekable local audio for Blood";

  inputs.nixpkgs.url = "github:NixOS/nixpkgs/nixos-unstable";

  outputs =
    { self, nixpkgs, ... }:
    let
      # Keep it the same as `toolchain` in workspace.blood. The hashes are those in the release's
      # SHA256SUMS.txt, as `nix hash convert --hash-algo sha256 --to sri` gives them.
      bloodVersion = "0.0.29";
      bloodArchives = {
        x86_64-linux = {
          name = "linux-x86_64";
          hash = "sha256-m3lTfWCWdHl56h1j2SoUqs1KBBq44bTG6OdDKatCEIM=";
        };
        aarch64-linux = {
          name = "linux-arm64";
          hash = "sha256-fYnDc7kyrjGMAiZE5xAfqaLNeS/yk+dgEsGavMW1ECU=";
        };
        aarch64-darwin = {
          name = "macos-arm64";
          hash = "sha256-+dCMZiMuzyCsm1dlPpVW/R8h6VbnLK4rp8+CnjA+foY=";
        };
      };
      # The released compiler, with the standard library beside it, where it looks for it.
      blood =
        pkgs:
        let
          archive = bloodArchives.${pkgs.stdenv.hostPlatform.system};
        in
        pkgs.stdenv.mkDerivation {
          pname = "blood";
          version = bloodVersion;
          src = pkgs.fetchurl {
            url = "https://github.com/anomalyco/blood/releases/download/v${bloodVersion}/blood-${bloodVersion}-${archive.name}.tar.gz";
            inherit (archive) hash;
          };
          nativeBuildInputs = pkgs.lib.optional pkgs.stdenv.hostPlatform.isLinux pkgs.autoPatchelfHook;
          # The archive has no top directory. Unpacked in the build directory, it would mix
          # with stdenv's env-vars, which refers to the whole build environment.
          dontUnpack = true;
          dontBuild = true;
          dontStrip = true;
          installPhase = ''
            runHook preInstall
            mkdir -p $out/bin $out/lib/blood
            tar -xzf $src -C $out/lib/blood
            ln -s $out/lib/blood/blood $out/bin/blood
            runHook postInstall
          '';
        };

      pkgs = nixpkgs.legacyPackages.x86_64-linux;
      compiler = blood pkgs;
      tools = [
        compiler
        pkgs.llvmPackages_21.clang
        pkgs.llvmPackages_21.lld
      ];
      cache = pkgs.stdenvNoCC.mkDerivation {
        name = "audiofile-deps-${builtins.substring 0 12 (builtins.hashFile "sha256" ./package.lock)}";
        src = self;
        nativeBuildInputs = [
          compiler
          pkgs.cacert
          pkgs.gitMinimal
        ];
        dontFixup = true;
        outputHashMode = "recursive";
        outputHash = "sha256-KPHRMQkyGJYZ6roorRAz6Q1NS9IE+SL0W3E/XzoHUQg=";
        buildPhase = ''
          export HOME=$TMPDIR BLOOD_PKG_CACHE=$TMPDIR/packages BLOOD_TOOLCHAIN=local
          blood pkg fetch
        '';
        installPhase = ''
          rm -r "$BLOOD_PKG_CACHE/git"
          cp -r "$BLOOD_PKG_CACHE" "$out"
        '';
      };
      demo = pkgs.stdenv.mkDerivation {
        name = "audiofile-examples";
        src = self;
        nativeBuildInputs = tools;
        BLOOD_TOOLCHAIN = "local";
        BLOOD_CC = "${pkgs.llvmPackages_21.clang}/bin/clang";
        BLOOD_OFFLINE = "1";
        buildPhase = ''
          export HOME=$TMPDIR BLOOD_PKG_CACHE=$TMPDIR/packages
          cp -r --no-preserve=mode ${cache} "$BLOOD_PKG_CACHE"
          blood check
          blood lint
          blood test
          blood build example.main --release -o inspect
          blood build example.probe.main --release -o probe
          blood build example.fixtures.main --release -o fixtures
          ./fixtures check.wav check.flac 2
          ./inspect check.flac --stereo 1 2400
          ./probe check.wav stereo
          ./probe check.flac scan
          ./probe vectors/t44100-2.ogg scan
          ./inspect vectors/t44100-2.mp3 0 123457
          ./probe vectors/t48000-2.opus stereo
        '';
        installPhase = ''
          install -Dm755 inspect $out/bin/audiofile-inspect
          install -Dm755 probe $out/bin/audiofile-probe
          cmp LICENSE audiofile/LICENSE
          mkdir -p $out/share/doc/audiofile
          cp -r audiofile/{LICENSE,notices} $out/share/doc/audiofile/
        '';
      };
    in
    {
      packages.x86_64-linux.default = demo;
      checks.x86_64-linux.audiofile = demo;
      devShells.x86_64-linux.default = pkgs.mkShell {
        packages = tools ++ [
          pkgs.gitMinimal
          pkgs.nixfmt
          pkgs.python3
          pkgs.time
        ];
        BLOOD_TOOLCHAIN = "local";
        BLOOD_CC = "${pkgs.llvmPackages_21.clang}/bin/clang";
      };
    };
}
