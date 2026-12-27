
import os
from dataclasses import dataclass


@dataclass(frozen=True)
class VideoConfig:

    width: int = 1080
    height: int = 1920
    fps: int = 30

    target_duration: float = 45.0
    min_duration: float = 40.0
    max_duration: float = 50.0

    min_scenes: int = 5
    max_scenes: int = 7

    storyboard_output_tokens: int = 2500

    max_source_characters: int = 4500
    max_draft_characters: int = 1800

    max_source_images: int = 3
    max_image_bytes: int = 2_000_000
    max_image_pixels: int = 12_000_000

    max_scene_characters: int = 300
    max_speech_characters: int = 1500
    max_audio_bytes: int = 8_000_000

    connect_timeout: float = 5.0
    speech_read_timeout: float = 45.0
    translation_timeout: float = 30.0

    render_timeout: int = 240

    ffmpeg: str = os.getenv(
        "FFMPEG_PATH", "ffmpeg"
    )

    ffprobe: str = os.getenv(
        "FFPROBE_PATH", "ffprobe"
    )

    tts_model: str = os.getenv(
        "SARVAM_TTS_MODEL", "bulbul:v3"
    )

    tts_speaker: str = os.getenv(
        "SARVAM_TTS_SPEAKER", "shubh"
    )


CONFIG = VideoConfig()
