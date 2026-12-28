
import io
import wave

from integrations.client import sarvam_post

from story import GenerationError


MAX_AUDIO_BYTES = 5_000_000

MAX_AUDIO_SECONDS = 30.0


def validate_audio(audio: bytes) -> float:

    if not audio:
        raise GenerationError(
            "Record or upload an audio file."
        )

    if len(audio) > MAX_AUDIO_BYTES:
        raise GenerationError(
            "Audio exceeds the 5 MB limit."
        )

    try:
        with wave.open(
            io.BytesIO(audio),
            "rb",
        ) as reader:

            rate = reader.getframerate()

            if rate <= 0:
                raise ValueError

            duration = (
                reader.getnframes() / rate
            )

    except (
        wave.Error,
        EOFError,
        ValueError,
    ):
        raise GenerationError(
            "Upload a valid PCM WAV recording."
        ) from None

    if duration <= 0:
        raise GenerationError(
            "The recording is empty."
        )

    if duration > MAX_AUDIO_SECONDS:
        raise GenerationError(
            f"Recording duration: {duration:.1f}s. "
            "Please keep voice notes within "
            "30 seconds."
        )

    return duration


def transcribe_audio(
    audio: bytes,
    key: str,
    language_code: str = "unknown",
) -> str:

    validate_audio(audio)

    result = sarvam_post(
        "/speech-to-text",
        key,

        data={
            "model": "saaras:v4",
            "mode": "codemix",
            "language_code": language_code,
        },

        files={
            "file": (
                "storyrang-voice.wav",
                audio,
                "audio/wav",
            ),
        },

        read_timeout=45.0,
    )

    transcript = result.get("transcript")

    if (
        not isinstance(transcript, str)
        or not transcript.strip()
    ):
        raise GenerationError(
            "Saaras returned an empty transcript."
        )

    return transcript.strip()
