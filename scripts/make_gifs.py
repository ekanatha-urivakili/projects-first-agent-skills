#!/usr/bin/env python3
"""Turn the videos of the last Playwright run into GIFs, kept on this computer.

Run it from the project folder. Needs ffmpeg.
"""
import argparse
import pathlib
import shutil
import subprocess
import sys

FILTER = (
    "fps=8,scale='min(800,iw)':-2:flags=lanczos,"
    "split[a][b];[a]palettegen[p];[b][p]paletteuse"
)


def gif_name(video, source):
    """Name a GIF after its test folder, so two tests never share a file."""
    return "-".join(video.relative_to(source).with_suffix("").parts) + ".gif"


def convert(video, gif):
    """Return an error message, or None when the GIF was written."""
    command = [
        "ffmpeg",
        "-nostdin",
        "-y",
        "-loglevel",
        "error",
        "-protocol_whitelist",
        "file",
        "-i",
        str(video.resolve()),
        "-vf",
        FILTER,
        "-loop",
        "0",
        str(gif.resolve()),
    ]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=300)
    except subprocess.TimeoutExpired:
        return "took longer than 5 minutes"
    if result.returncode:
        return result.stderr.strip() or f"ffmpeg stopped with code {result.returncode}"
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=pathlib.Path, default="test-results")
    parser.add_argument("--target", type=pathlib.Path, default="e2e-evidence/gifs")
    args = parser.parse_args(argv)
    if not shutil.which("ffmpeg"):
        print("ffmpeg is not installed, so no GIFs were made", file=sys.stderr)
        return 1
    videos = sorted(args.source.rglob("*.webm"))
    if not videos:
        print(f"no videos in {args.source}: run the tests with video on", file=sys.stderr)
        return 1
    args.target.mkdir(parents=True, exist_ok=True)
    failed = 0
    for video in videos:
        gif = args.target / gif_name(video, args.source)
        error = convert(video, gif)
        if error:
            failed += 1
            gif.unlink(missing_ok=True)  # Never leave a partial or older GIF.
            print(f"{video}: {error}", file=sys.stderr)
        else:
            print(gif)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
