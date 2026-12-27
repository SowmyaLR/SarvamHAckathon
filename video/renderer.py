import json
import math
import shutil
import subprocess
import tempfile
import time

from pathlib import Path

from story import GenerationError

from video.config import CONFIG


def check_dependencies():

    for binary in (
        CONFIG.ffmpeg,
        CONFIG.ffprobe,
    ):

        if shutil.which(binary) is None:

            raise GenerationError(
                f"{binary} was not found. "
                "Install FFmpeg and restart "
                "the application."
            )


def run_command(args, timeout):

    if timeout <= 0:

        raise GenerationError(
            "Video rendering deadline exceeded."
        )

    try:

        result = subprocess.run(
            args,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=timeout,
            check=False,
        )

    except subprocess.TimeoutExpired:

        raise GenerationError(
            "Video rendering timed out. "
            "Storyboard and narration are saved."
        ) from None

    except OSError:

        raise GenerationError(
            "Could not start FFmpeg."
        ) from None

    if result.returncode != 0:

        raise GenerationError(
            "FFmpeg could not render the video. "
            "Check FFmpeg installation, supported "
            "encoders and available disk space."
        )

    return result.stdout


def probe_duration(path, timeout=15):

    output = run_command(
        [
            CONFIG.ffprobe,
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "json",
            str(path),
        ],
        timeout=timeout,
    )

    try:

        duration = float(
            json.loads(output)[
                "format"
            ]["duration"]
        )

        if not math.isfinite(duration):

            raise ValueError

        return duration

    except (
        ValueError,
        KeyError,
        TypeError,
    ):

        raise GenerationError(
            "Could not verify video duration."
        ) from None


def motion_filter(motion, frames):

    denominator = max(
        frames - 1,
        1,
    )

    expressions = {
        "zoom_in": (
            f"1.0+0.04*on/{denominator}"
        ),
        "zoom_out": (
            f"1.04-0.04*on/{denominator}"
        ),
        "pan_left": "1.04",
        "pan_right": "1.04",
        "static": "1.0",
    }

    zoom = expressions.get(
        motion,
        "1.0",
    )

    x = "iw/2-iw/zoom/2"

    if motion == "pan_left":

        x = (
            f"(iw-iw/zoom)"
            f"*(1-on/{denominator})"
        )

    elif motion == "pan_right":

        x = (
            f"(iw-iw/zoom)"
            f"*on/{denominator}"
        )

    return (
        "scale=2160:3840,"
        f"zoompan=z='{zoom}':"
        f"x='{x}':"
        "y='ih/2-ih/zoom/2':"
        f"d={frames}:"
        f"s={CONFIG.width}x{CONFIG.height}:"
        f"fps={CONFIG.fps},"
        "format=yuv420p"
    )


def render_video(
    images: list[bytes],
    audios: list[bytes],
    durations: list[float],
    motions: list[str],
    progress=None,
) -> bytes:

    check_dependencies()

    if not (
        len(images)
        == len(audios)
        == len(durations)
        == len(motions)
    ) or not images:

        raise GenerationError(
            "Video timeline is inconsistent."
        )

    deadline = (
        time.monotonic()
        + CONFIG.render_timeout
    )

    def remaining():

        return max(
            0,
            deadline - time.monotonic(),
        )

    with tempfile.TemporaryDirectory(
        prefix="storyrang-video-"
    ) as directory:

        root = Path(directory)

        segments = []

        for index, (
            image,
            audio,
            duration,
            motion,
        ) in enumerate(
            zip(
                images,
                audios,
                durations,
                motions,
            )
        ):

            if progress:

                progress(
                    f"Rendering scene "
                    f"{index + 1}/{len(images)}"
                )

            image_path = root / f"{index}.png"
            audio_path = root / f"{index}.wav"
            segment = root / f"{index}.mp4"

            image_path.write_bytes(image)

            audio_path.write_bytes(audio)

            frames = math.ceil(
                duration * CONFIG.fps
            )

            duration = (
                frames / CONFIG.fps
            )

            run_command(
                [
                    CONFIG.ffmpeg,
                    "-hide_banner",
                    "-loglevel", "error",
                    "-y",
                    "-i", str(image_path),
                    "-i", str(audio_path),
                    "-vf", motion_filter(
                        motion,
                        frames,
                    ),
                    "-af", "apad",
                    "-t", str(duration),
                    "-c:v", "libx264",
                    "-preset", "veryfast",
                    "-crf", "23",
                    "-threads", "2",
                    "-filter_threads", "1",
                    "-c:a", "aac",
                    "-ar", "48000",
                    "-ac", "1",
                    "-b:a", "128k",
                    "-pix_fmt", "yuv420p",
                    str(segment),
                ],
                timeout=remaining(),
            )

            segments.append(segment)

        manifest = root / "segments.txt"

        manifest.write_text(
            "\n".join(
                f"file '{path.name}'"
                for path in segments
            ),
            encoding="utf-8",
        )

        output = root / "storyrang.mp4"

        run_command(
            [
                CONFIG.ffmpeg,
                "-hide_banner",
                "-loglevel", "error",
                "-y",
                "-f", "concat",
                "-safe", "1",
                "-i", str(manifest),
                "-c", "copy",
                "-movflags", "+faststart",
                str(output),
            ],
            timeout=remaining(),
        )

        actual = probe_duration(
            output,
            timeout=min(
                remaining(),
                15,
            ),
        )

        if not (
            CONFIG.min_duration
            <= actual
            <= CONFIG.max_duration
        ):

            raise GenerationError(
                f"Rendered video is {actual:.1f}s. "
                "Expected 40–50 seconds."
            )

        if output.stat().st_size > 80_000_000:

            raise GenerationError(
                "Video exceeds the "
                "download size limit."
            )

        return output.read_bytes()