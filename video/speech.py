import base64
import binascii
import hashlib
import io
import json
import wave

import httpx

from story import GenerationError

from translation import LANGUAGE_CODES

from video.config import CONFIG


TTS_URL = "https://api.sarvam.ai/text-to-speech"


def audio_duration(data: bytes) -> float:

    try:

        with wave.open(
            io.BytesIO(data),
            "rb",
        ) as audio:

            rate = audio.getframerate()

            if rate <= 0:
                raise ValueError

            duration = (
                audio.getnframes() / rate
            )

            if duration <= 0:
                raise ValueError

            return duration

    except (
        wave.Error,
        EOFError,
        ValueError,
    ):

        raise GenerationError(
            "Bulbul returned invalid or "
            "unsupported WAV audio."
        ) from None


def synthesize(
    client: httpx.Client,
    text: str,
    language: str,
    cache: dict,
    pace: float = 1.0,
) -> bytes:

    if not text.strip():

        raise GenerationError(
            "Narration cannot be empty."
        )

    if len(text) > CONFIG.max_scene_characters:

        raise GenerationError(
            "Scene narration exceeds "
            "the character budget."
        )

    language_code = LANGUAGE_CODES.get(
        language,
        "en-IN",
    )

    payload = {
        "text": text,
        "target_language_code": language_code,
        "model": CONFIG.tts_model,
        "speaker": CONFIG.tts_speaker,
        "pace": pace,
    }

    cache_key = hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
    ).hexdigest()

    if cache_key in cache:

        return cache[cache_key]

    try:

        response = client.post(
            TTS_URL,
            json=payload,
        )

        response.raise_for_status()

        encoded = response.json()[
            "audios"
        ][0]

        if len(encoded) > (
            CONFIG.max_audio_bytes * 2
        ):
            raise ValueError

        audio = base64.b64decode(
            encoded,
            validate=True,
        )

    except httpx.TimeoutException:

        raise GenerationError(
            "Bulbul timed out. Completed "
            "narration is saved. Resume "
            "to retry the unfinished scene."
        ) from None

    except httpx.HTTPStatusError as error:

        status = error.response.status_code

        hint = {
            400: "Check the TTS model and speaker.",
            401: "Check your Sarvam API key.",
            402: "Check your Sarvam balance.",
            403: "Check TTS API access.",
            429: "Wait before resuming.",
        }.get(
            status,
            "Try again later.",
        )

        raise GenerationError(
            f"Bulbul HTTP {status}. {hint}"
        ) from None

    except httpx.HTTPError:

        raise GenerationError(
            "Could not connect to Bulbul."
        ) from None

    except (
        KeyError,
        IndexError,
        TypeError,
        ValueError,
        binascii.Error,
    ):

        raise GenerationError(
            "Unexpected Bulbul audio response."
        ) from None

    if len(audio) > CONFIG.max_audio_bytes:

        raise GenerationError(
            "Generated audio exceeds "
            "the configured size limit."
        )

    audio_duration(audio)

    cache[cache_key] = audio

    return audio