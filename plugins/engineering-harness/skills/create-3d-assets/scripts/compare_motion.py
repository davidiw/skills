#!/usr/bin/env python3
"""Place aligned constant-frame-rate videos side by side without retiming."""

import argparse
import errno
import json
import os
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from fractions import Fraction
from pathlib import Path


def cadence(stream, frames, reference=None):
    """Find a constant cadence compatible with the container's clock."""
    tick = Fraction(stream["time_base"])
    pts = [int(frame["best_effort_timestamp"]) for frame in frames]
    if tick <= 0 or len(pts) < 2 or any(b <= a for a, b in zip(pts, pts[1:])):
        raise ValueError("need at least two strictly increasing frame timestamps")

    # A remux may round average rate and each PTS independently. A single
    # unknown start phase must explain the entire sequence to within one
    # clock tick. Never accumulate a tolerance per frame.
    rates = []
    for key in ("r_frame_rate", "avg_frame_rate"):
        try:
            rate = Fraction(stream.get(key, "0/0"))
        except (ValueError, ZeroDivisionError):
            continue
        if 0 < rate * tick <= 1 and rate not in rates:
            rates.append(rate)

    def fits(rate):
        step = 1 / (rate * tick)
        errors = [p - pts[0] - i * step for i, p in enumerate(pts)]
        if max(errors) - min(errors) >= 1:
            return False
        last = frames[-1].get("duration")
        return last in (None, "N/A") or abs(int(last) - step) < 1

    valid = [r for r in rates if fits(r)]
    if not valid:
        raise ValueError("timestamps do not describe a constant frame rate")
    # Permit only small metadata rounding (100 ppm, well below the
    # difference between 60 and 60000/1001). Every timestamp must still fit.
    if max(valid) - min(valid) > min(valid) / 10000:
        raise ValueError("ambiguous frame rate, use a longer or more precise capture")
    rate = valid[0]
    if reference is not None and reference != rate:
        if (abs(reference - rate) > rate / 10000 or
                (1 / (tick * rate)).denominator == 1 or not fits(reference)):
            raise ValueError("frame rate does not match the reference clock")
        return reference
    return rate


@dataclass
class Clip:
    stream: dict
    frames: list
    size: tuple


def geometry(stream):
    rotation = next((item["rotation"] for item in stream.get("side_data_list", [])
                     if "rotation" in item), 0)
    aspect = stream.get("sample_aspect_ratio")
    if aspect in (None, "N/A", "0:1"):
        aspect = "1:1"
    return stream["width"], stream["height"], aspect, rotation


def probe(path):
    if not path.is_file():
        raise ValueError(f"{path}: expected a local video file")
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
         "stream=width,height,r_frame_rate,avg_frame_rate,time_base,sample_aspect_ratio,"
         "color_range,color_space,color_transfer,color_primaries:stream_side_data=rotation:"
         "frame=best_effort_timestamp,duration", "-of", "json", str(path)],
        stdout=subprocess.PIPE, text=True, check=True,
    )
    data = json.loads(result.stdout)
    if len(data.get("streams", [])) != 1 or not data.get("frames"):
        raise ValueError(f"{path}: no video frames found")
    stream = data["streams"][0]
    if stream["width"] % 2 or stream["height"] % 2:
        raise ValueError(f"{path}: width and height must be even")
    return Clip(stream, data["frames"], geometry(stream))


def match(clips):
    # A coarse clock can still describe every frame exactly. Prefer that
    # evidence over a finer clock with a rounded rate estimate.
    def clock_priority(clip):
        tick = Fraction(clip.stream["time_base"])
        rate = cadence(clip.stream, clip.frames)
        return (1 / (tick * rate)).denominator != 1, tick, rate

    anchor = min(clips, key=clock_priority)
    rate = cadence(anchor.stream, anchor.frames)
    for clip in clips:
        if clip.size != anchor.size:
            raise ValueError("dimensions, rotation or sample aspect ratio do not match")
        if len(clip.frames) != len(anchor.frames):
            raise ValueError("frame counts do not match")
        cadence(clip.stream, clip.frames, rate)
    missing = False
    for tag in ("color_range", "color_space", "color_transfer", "color_primaries"):
        values = {c.stream.get(tag) for c in clips}
        known = values - {None, "unknown", "unspecified", "N/A"}
        if len(known) > 1:
            raise ValueError(f"incompatible {tag} tags")
        missing |= values != known
    if missing:
        print("Warning: incomplete color tags. Compare motion only.", file=sys.stderr)
    return rate, len(anchor.frames)


def publish(movie, target):
    """Prefer atomic publication. Exclusive creation also works on removable media."""
    try:
        os.link(movie, target)
    except OSError as exc:
        if exc.errno not in (errno.EPERM, errno.ENOTSUP, errno.ENOSYS, errno.EXDEV):
            raise
        with movie.open("rb") as source:
            dest = target.open("xb")
            created = os.fstat(dest.fileno())
            try:
                with dest:
                    shutil.copyfileobj(source, dest)
            except BaseException:
                if target.exists() and os.path.samestat(created, target.lstat()):
                    target.unlink(missing_ok=True)
                raise


def main():
    parser = argparse.ArgumentParser(
        description="Combine already aligned short videos side by side at their original speed.",
        epilog=("Requires ffprobe and ffmpeg with libx264 and -fps_mode. "
                "Inputs must match in even dimensions, rotation, sample aspect ratio, "
                "constant frame rate and frame count (at least two). Container rounding is OK. "
                "The first frame of each video is aligned. Output is silent, unlabelled "
                "H.264 MP4. Use complete frames including the last. Inspect alignment, duplicate "
                "frames, camera and lighting yourself. "
                "Frame timestamps are read into memory, so use short videos."),
    )
    parser.add_argument("-o", "--output", type=Path, required=True, help="new .mp4 file")
    parser.add_argument("videos", nargs="+", type=Path, help="input videos in left-to-right order")
    args = parser.parse_args()
    if len(args.videos) < 2:
        parser.error("provide at least two videos")
    if args.output.suffix.lower() != ".mp4":
        parser.error("output must have an .mp4 extension")
    try:
        videos = [path.absolute() for path in args.videos]
        if args.output.exists():
            raise ValueError(f"{args.output} already exists")
        rate, count = match([probe(path) for path in videos])
        help_text = subprocess.check_output(["ffmpeg", "-hide_banner", "-h", "full"],
                                            text=True, errors="replace")
        if "-fps_mode" not in help_text:
            raise ValueError("this helper requires FFmpeg with -fps_mode support")
        inputs = [arg for path in videos for arg in ("-i", str(path))]
        panels = range(len(videos))
        # Use the proved common clock before hstack so rounded PTS cannot
        # interleave extra frames or leave a panel one frame behind.
        clock = f"{rate.denominator}/{rate.numerator}"
        filters = ";".join(f"[{i}:v:0]settb={clock},setpts=N[v{i}]" for i in panels)
        stack = "".join(f"[v{i}]" for i in panels)
        filters += f";{stack}hstack=inputs={len(videos)}[out]"
        with tempfile.TemporaryDirectory(dir=args.output.absolute().parent) as tmp:
            movie = Path(tmp) / "panels.mp4"
            # hstack marks unequal input rate estimates as variable rate.
            # Declare the verified cadence to give the last frame its full duration.
            subprocess.run(
                ["ffmpeg", "-nostdin", "-loglevel", "error", "-xerror", "-n", *inputs,
                 "-filter_complex", filters, "-map", "[out]", "-an", "-fps_mode", "cfr",
                 "-r", str(rate),
                 "-enc_time_base", clock, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(movie)],
                check=True,
            )
            output = probe(movie)
            if len(output.frames) != count or cadence(output.stream, output.frames) != rate:
                raise ValueError("output frame rate or count changed")
            publish(movie, args.output)
    except (OSError, ValueError, KeyError, TypeError, ZeroDivisionError,
            subprocess.CalledProcessError) as exc:
        print(f"compare_motion: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
