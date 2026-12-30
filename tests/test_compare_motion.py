"""Run with python3 -B tests/test_compare_motion.py. Requires FFmpeg, ffprobe and libx264."""

import errno
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "plugins/engineering-harness/skills/create-3d-assets/scripts"
sys.path.insert(0, str(SCRIPTS))

from compare_motion import Clip, cadence, geometry, match, publish


def ffmpeg(*args):
    return subprocess.check_output(
        ["ffmpeg", "-v", "error", "-nostdin", "-n", *args]
    )


class ComparisonTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)
        self.output = self.cwd / "compare.mp4"

    def source(self, name, rate="60", count=90, filters="null", encoder_clock="0"):
        path = self.cwd / name
        ffmpeg("-f", "lavfi", "-i", f"testsrc2=size=96x64:rate={rate}",
               "-vf", filters, "-frames:v", str(count), "-fps_mode", "passthrough",
               "-enc_time_base", encoder_clock, "-c:v", "libx264", path)
        return path

    def compare(self, *paths, expect_success=True):
        tool = SCRIPTS / "compare_motion.py"
        result = subprocess.run(
            [sys.executable, "-B", tool, "-o", self.output.name, *paths],
            cwd=self.cwd, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode == 0, expect_success, (paths, result.stderr))
        return result.stderr

    def check_remux(self, rate, reverse):
        marker = ("drawbox=w=32:h=32:color=white:t=fill,"
                  "drawbox=w=32:h=32:color=black:t=fill:enable='mod(n,2)'")
        original = self.source("original 1.mp4", rate, filters=marker)
        remux = self.cwd / "candidate.mkv"
        ffmpeg("-i", original, "-c", "copy", remux)
        self.compare(*([remux, original] if reverse else [original, remux]))
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries",
            "stream=width,height,time_base:frame=best_effort_timestamp",
            "-of", "json", self.output,
        ]))
        stream, = info["streams"]
        self.assertEqual((stream["width"], stream["height"]), (192, 64))
        timestamps = [int(f["best_effort_timestamp"]) * Fraction(stream["time_base"])
                      for f in info["frames"]]
        self.assertEqual(timestamps, [i / Fraction(rate) for i in range(90)])
        # A count alone misses a panel lagging its neighbor on alternating frames.
        frames = ffmpeg("-i", self.output, "-f", "rawvideo", "-pix_fmt", "gray", "-")
        self.assertEqual(len(frames), 90 * 192 * 64)
        for i in range(90):
            for panel in (0, 96):
                sample = frames[(i * 64 + 16) * 192 + panel + 16]
                self.assertAlmostEqual(sample, 0 if i % 2 else 255, delta=10)

    def test_remux(self):
        self.check_remux("60", False)

    def test_fractional_rate_reversed(self):
        self.check_remux("30000/1001", True)

    def test_matroska_rate_estimate(self):
        self.check_remux("60000/1001", True)

    def test_two_fractional_matroska_inputs(self):
        source = self.source("source.mp4", "60000/1001")
        clips = [self.cwd / name for name in ("one.mkv", "two.mkv")]
        for clip in clips:
            ffmpeg("-i", source, "-c", "copy", clip)
        self.compare(*clips)
        info = json.loads(subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "stream=avg_frame_rate,nb_frames",
            "-of", "json", self.output,
        ]))
        stream, = info["streams"]
        # Both remuxes may report 19001/317 instead of the original
        # 60000/1001. Without the source, preserve their reported cadence.
        reported = Fraction(subprocess.check_output([
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", clips[0],
        ], text=True).strip())
        self.assertEqual(Fraction(stream["avg_frame_rate"]), reported)
        self.assertLess(abs(90 / reported - 90 * Fraction(1001, 60000)), Fraction(1, 1000))
        self.assertEqual(int(stream["nb_frames"]), 90)

    def test_exact_clock_beats_finer_rounded_clock(self):
        def clip(clock, rate, timestamps):
            stream = dict(time_base=clock, r_frame_rate=rate, color_range="tv",
                          color_space="bt709", color_transfer="bt709", color_primaries="bt709")
            return Clip(stream, [dict(best_effort_timestamp=t) for t in timestamps], (96, 64))

        exact = clip("1/60", "60/1", range(6))
        rounded = clip("1/1000", "59999/1000", [0, 17, 33, 50, 67, 83])
        for order in ([exact, rounded], [rounded, exact]):
            self.assertEqual(match(order), (60, 6))
        distinct = clip("1/59999", "59999/1000", range(0, 6000, 1000))
        with self.assertRaisesRegex(ValueError, "frame rate"):
            match([exact, distinct])

    def test_ambiguous_clock(self):
        meta = dict(time_base="1/1000", r_frame_rate="60/1", avg_frame_rate="60000/1001")
        frames = [dict(best_effort_timestamp=p, duration="N/A") for p in [0, 17, 33, 50]]
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            cadence(meta, frames)

    def test_aspect_and_color(self):
        base = dict(width=96, height=64, time_base="1/60", r_frame_rate="60/1")
        size = geometry(base)
        for sar in ("0:1", "N/A", "1:1"):
            self.assertEqual(size, geometry(dict(base, sample_aspect_ratio=sar)))
        self.assertNotEqual(size, geometry(dict(base, sample_aspect_ratio="4:3")))
        frames = [dict(best_effort_timestamp=i) for i in range(3)]
        clips = [Clip(dict(base, color_transfer=value), frames, size)
                 for value in ("bt709", "smpte2084")]
        with self.assertRaisesRegex(ValueError, "color_transfer"):
            match(clips)

    def test_rounded_average_and_bad_timestamps(self):
        meta = dict(time_base="1/1000", r_frame_rate="60/1", avg_frame_rate="59999/1000")
        frames = [dict(best_effort_timestamp=p) for p in [8, 25, 41, 58, 75, 91]]
        self.assertEqual(cadence(meta, frames), 60)
        for value in (25, 44, 58):
            frames[2]["best_effort_timestamp"] = value
            with self.assertRaises(ValueError):
                cadence(meta, frames)

    def test_mismatch_and_overwrite(self):
        a = self.source("source.mp4")
        for other in (self.source("short.mp4", count=89),
                      self.source("slower.mp4", "60000/1001"),
                      self.source("gap.mp4", filters="select='not(eq(n,38))'"),
                      self.source("offset.mp4", encoder_clock="1/6000",
                                  filters="settb=1/6000,setpts='PTS+if(eq(N,40),40,0)'"),
                      self.source("tall.mp4", filters="transpose=1")):
            self.compare(a, other, expect_success=False)
            self.assertFalse(self.output.exists())
        self.output.write_bytes(b"keep")
        self.compare(a, a, expect_success=False)
        self.assertEqual(self.output.read_bytes(), b"keep")

    def test_no_hardlinks(self):
        movie = self.cwd / "verified.mp4"
        movie.write_bytes(b"completed")
        with patch("os.link", side_effect=OSError(errno.ENOTSUP, "no links")):
            with patch("shutil.copyfileobj", side_effect=OSError("short write")):
                with self.assertRaisesRegex(OSError, "short write"):
                    publish(movie, self.output)
            self.assertFalse(self.output.exists())
            publish(movie, self.output)
            movie.write_bytes(b"replacement")
            with self.assertRaises(FileExistsError):
                publish(movie, self.output)
            self.assertEqual(self.output.read_bytes(), b"completed")


if __name__ == "__main__":
    unittest.main()
