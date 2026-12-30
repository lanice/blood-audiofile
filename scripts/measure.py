#!/usr/bin/env python3
"""Rebuild release tools, measure independent processes, verify converted seeks."""

import argparse
import re
import statistics
import struct
import subprocess
import tempfile
from array import array
from pathlib import Path


def xing(source, target, copies):
    """Repeat complete VBR packet sequences. Each starts with an empty reservoir."""
    data = bytearray(source.read_bytes())
    marker = data.index(b"Xing")
    start = marker - 36
    rate = [0, 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320]
    kbps = rate[data[start + 2] >> 4]
    size = 144000 * kbps // 44100 + ((data[start + 2] >> 1) & 1)
    body = data[start + size :]
    flags, n = struct.unpack_from(">II", data, marker + 4)
    assert flags == 15 and body[4] == 0 and body[5] < 128
    struct.pack_into(">II", data, marker + 8, copies * n, size + copies * len(body))
    data[marker + 16 : marker + 116] = bytes(i * 256 // 100 for i in range(100))
    with target.open("xb") as output:
        output.write(data[: start + size])
        for _ in range(copies):
            output.write(body)


def entry(value):
    value <<= 24
    for _ in range(8):
        high = value >> 31
        value = (value << 1 & 0xFFFFFFFF) ^ (0x04C11DB7 if high else 0)
    return value


TABLE = [entry(i) for i in range(256)]


def granule(page):
    return int.from_bytes(page[6:14], "little")


def ogg(source, target, copies):
    """Extend the middle of one logical Ogg stream, preserving its final trim."""
    data = source.read_bytes()
    pages = []
    i = 0
    while i < len(data):
        assert data[i : i + 4] == b"OggS"
        head = i + 27 + data[i + 26]
        end = head + sum(data[i + 27 : head])
        pages.append(data[i:end])
        i = end
    # Both ends of this audio page are ordinary packet boundaries.
    assert pages[3][5] == pages[4][5] == 0
    step = granule(pages[3]) - granule(pages[2])
    extra = round(granule(pages[-1]) * (copies - 1) / step)
    with target.open("xb") as output:
        for seq in range(len(pages) + extra):
            repeat = min(max(seq - 3, 0), extra)
            page = bytearray(pages[seq - repeat])
            struct.pack_into("<Q", page, 6, granule(page) + step * repeat)
            struct.pack_into("<II", page, 18, seq, 0)
            crc = 0
            for byte in page:
                crc = (crc << 8 & 0xFFFFFFFF) ^ TABLE[(crc >> 24) ^ byte]
            struct.pack_into("<I", page, 22, crc)
            output.write(page)


def run(*cmd):
    return subprocess.run(cmd, check=True, stderr=subprocess.PIPE, text=True).stderr


def prepare(work, copies):
    for target, namespace in (
        ("fixture", "fixtures."),
        ("probe", "probe."),
        ("inspect", ""),
    ):
        subprocess.run(
            [
                "blood",
                "build",
                f"example.{namespace}main",
                "--release",
                "-o",
                work / target,
            ],
            check=True,
        )
    for label, times in (("short", 1), ("long", copies)):
        run(
            work / "fixture",
            work / f"{label}.wav",
            work / f"{label}.flac",
            str(66 * times),
        )
    for ext in ("mp3", "ogg", "opus"):
        original = Path(f"vectors/t44100-2.{ext}")
        (work / f"short.{ext}").write_bytes(original.read_bytes())
        extend = xing if ext == "mp3" else ogg
        extend(original, work / f"long.{ext}", copies)


def edge(stream, frames, reverse):
    """Find one −60 dBFS boundary in the independently rendered stereo PCM."""
    for offset in range(0, frames, 4096):
        count = min(4096, frames - offset)
        start = frames - offset - count if reverse else offset
        stream.seek(start * 8)
        samples = array("f", stream.read(count * 8))
        indexes = reversed(range(count)) if reverse else range(count)
        for i in indexes:
            if max(abs(samples[2 * i]), abs(samples[2 * i + 1])) >= 0.001:
                return start + i + int(reverse)
    return 0


def verify(work, source, frames, points, span):
    """Read linear output from disk so verification doesn't require a PCM-sized heap."""
    raw = work / "linear"
    snippet = work / "part"
    run(work / "probe", source, "stereo", raw)
    assert raw.stat().st_size == 8 * frames
    peak = 0
    with raw.open("rb") as stream:
        assert span == (edge(stream, frames, False), edge(stream, frames, True))
        for at in points:
            stream.seek(at * 8)
            expected = stream.read(2603 * 8)
            run(work / "probe", source, "stereo", snippet, str(at), "2603")
            actual = snippet.read_bytes()
            snippet.unlink()
            assert len(actual) == len(expected)
            if actual != expected:
                peak = max(
                    peak,
                    max(
                        abs(a - b)
                        for a, b in zip(
                            array("f", actual), array("f", expected), strict=True
                        )
                    ),
                )
    raw.unlink()
    assert peak < (0.00005 if source.suffix == ".opus" else 0.000003), (source, peak)
    return peak


def measure(work, source, repeats, check):
    runs = []
    scans = []
    for _ in range(repeats):
        report = run("time", "-f", "rss_kib=%M", work / "probe", source, "stereo")
        runs.append({k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", report)})
        report = run("time", "-f", "rss_kib=%M", work / "probe", source, "scan")
        scans.append({k: int(v) for k, v in re.findall(r"(\w+)=(\d+)", report)})
    n = runs[0]["frames"]
    assert n and all(r["frames"] == n for r in runs)
    span = (scans[0]["start"], scans[0]["end"])
    for scan in scans:
        assert scan["frames"] == n and (scan["start"], scan["end"]) == span
    rate = n / 48000 * 1e6 / statistics.median(r["total_us"] for r in runs)
    first = statistics.median(r["first_us"] for r in runs)
    worst = max(r["worst_us"] for r in runs)
    rss = max(r["rss_kib"] for r in runs)
    mid = n // 2 + 1
    points = [0, mid, n - 4001, 1, mid, n // 3, n - 5, n, n + 1900, 159, 160]
    log = run(work / "inspect", source, "--stereo", *map(str, points))
    pattern = r"(\d+) (\d+) samples, (\d+) bytes, (\d+) us"
    seeks = [list(map(int, row)) for row in re.findall(pattern, log)]
    for at, (landed, samples, _, _) in zip(points, seeks, strict=True):
        assert landed == min(at, n) and samples == min(960, n - landed) * 2
    peak = verify(work, source, n, points, span) if check else "-"
    print(
        source.name,
        source.stat().st_size,
        n,
        round(first),
        worst,
        round(rate, 1),
        rss,
        max(row[3] for row in seeks),
        *seeks[1][2:],
        *seeks[4][2:],
        peak,
        round(statistics.median(r["total_us"] for r in scans)),
        max(r["worst_us"] for r in scans),
        max(r["rss_kib"] for r in scans),
        flush=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--copies", type=int, default=100)
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    if not (2 <= args.copies <= 1000 and 1 <= args.runs <= 100):
        parser.error("Use 2–1000 copies and 1–100 runs")
    with tempfile.TemporaryDirectory(prefix="audiofile-") as d:
        work = Path(d)
        prepare(work, args.copies)
        print(
            "file bytes frames first_us worst_read_us realtime_x rss_KiB worst_seek_us "
            "mid_bytes mid_us repeat_bytes repeat_us max_error scan_us worst_scan_block_us scan_rss_KiB"
        )
        for ext in ("wav", "flac", "mp3", "ogg", "opus"):
            for label in ("short", "long"):
                measure(work, work / f"{label}.{ext}", args.runs, args.verify)


if __name__ == "__main__":
    main()
