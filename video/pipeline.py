import hashlib
import json
import math

from dataclasses import dataclass, field

import httpx

from story import GenerationError

from translation import Blueprint

from video.config import CONFIG
from video.director import build_storyboard
from video.models import Storyboard

from video.source_assets import download_image

from video.speech import (
    synthesize,
    audio_duration,
)

from video.composer import compose_scene

from video.renderer import (
    check_dependencies,
    render_video,
)


@dataclass
class VideoJob:

    fingerprint: str

    storyboard: Storyboard | None = None

    source_images: dict = field(
        default_factory=dict
    )

    audio_cache: dict = field(
        default_factory=dict
    )

    localized: dict = field(
        default_factory=dict
    )

    warnings: list = field(
        default_factory=list
    )

    videos: dict = field(
        default_factory=dict
    )

    narration_duration: float | None = None


def fingerprint(
    blueprint,
    selected_assets,
):

    data = {
        "brief": blueprint.brief.model_dump(
            exclude={"language"}
        ),
        "evidence": (
            blueprint.evidence.model_dump()
        ),
        "story": (
            blueprint.english.model_dump()
        ),
        "assets": selected_assets,
        "version": 2,
    }

    return hashlib.sha256(
        json.dumps(
            data,
            sort_keys=True,
            ensure_ascii=False,
        ).encode()
    ).hexdigest()


def localize_scenes(
    job: VideoJob,
    blueprint: Blueprint,
    language: str,
    key: str,
):

    localized = []

    with httpx.Client(
        headers={
            "api-subscription-key": key
        },
        timeout=httpx.Timeout(
            CONFIG.translation_timeout,
            connect=CONFIG.connect_timeout,
        ),
        trust_env=False,
    ) as client:

        for index, scene in enumerate(
            job.storyboard.scenes
        ):

            cache_key = (
                language,
                index,
            )

            if cache_key not in job.localized:

                if language == "English":

                    title = scene.title
                    narration = scene.narration

                else:

                    title = (
                        blueprint.translate_field(
                            client,
                            scene.title,
                            language,
                        )
                    )

                    narration = (
                        blueprint.translate_field(
                            client,
                            scene.narration,
                            language,
                        )
                    )

                job.localized[cache_key] = (
                    title,
                    narration,
                )

            localized.append(
                job.localized[cache_key]
            )

    return localized


def create_timeline(audio_lengths):

    durations = [
        length + 0.25
        for length in audio_lengths
    ]

    total = sum(durations)

    if total > 49.0:

        raise GenerationError(
            f"Narration requires {total:.1f}s. "
            "Increase narration pace slightly "
            "and resume generation."
        )

    if total < CONFIG.target_duration:

        extra = (
            CONFIG.target_duration - total
        ) / len(durations)

        durations = [
            duration + extra
            for duration in durations
        ]

    return [
        math.ceil(duration * CONFIG.fps)
        / CONFIG.fps
        for duration in durations
    ]


def generate_video(
    job: VideoJob,
    blueprint: Blueprint,
    language: str,
    selected_assets: list[dict],
    palette: str,
    key: str,
    pace: float = 1.0,
    progress=lambda message: None,
) -> bytes:

    output_key = (
        language,
        palette,
        pace,
        CONFIG.tts_model,
        CONFIG.tts_speaker,
    )

    if output_key in job.videos:

        return job.videos[output_key]

    check_dependencies()

    if (
        not key
        or not key.isascii()
        or not key.isprintable()
        or any(
            char.isspace()
            for char in key
        )
    ):

        raise GenerationError(
            "Enter a valid Sarvam API key."
        )

    progress(
        "Preparing source visuals"
    )

    for asset in selected_assets:

        asset_id = asset["id"]

        if asset_id in job.source_images:

            continue

        try:

            job.source_images[asset_id] = (
                download_image(
                    asset["url"]
                )
            )

        except Exception:

            job.source_images[asset_id] = None

            job.warnings.append(
                f"{asset_id} unavailable. "
                "Using reusable illustrations."
            )

    available_assets = [
        {
            "id": asset["id"],
            "description": asset["description"],
        }
        for asset in selected_assets
        if job.source_images.get(
            asset["id"]
        )
    ]

    if job.storyboard is None:

        progress(
            "Creating AI video storyboard"
        )

        job.storyboard = build_storyboard(
            blueprint,
            available_assets,
            key,
        )

    progress(
        "Preparing narration language"
    )

    localized = localize_scenes(
        job,
        blueprint,
        language,
        key,
    )

    total_characters = sum(
        len(narration)
        for _, narration in localized
    )

    if (
        total_characters
        > CONFIG.max_speech_characters
    ):

        raise GenerationError(
            "Localized narration exceeds "
            "the speech budget."
        )

    if any(
        len(narration)
        > CONFIG.max_scene_characters
        for _, narration in localized
    ):

        raise GenerationError(
            "A localized scene exceeds "
            "the speech character limit."
        )

    audios = []

    with httpx.Client(
        headers={
            "api-subscription-key": key
        },
        timeout=httpx.Timeout(
            CONFIG.speech_read_timeout,
            connect=CONFIG.connect_timeout,
        ),
        trust_env=False,
    ) as client:

        for index, (_, narration) in enumerate(
            localized
        ):

            progress(
                f"Generating narration "
                f"{index + 1}/{len(localized)}"
            )

            audios.append(
                synthesize(
                    client=client,
                    text=narration,
                    language=language,
                    cache=job.audio_cache,
                    pace=pace,
                )
            )

    audio_lengths = [
        audio_duration(audio)
        for audio in audios
    ]

    job.narration_duration = sum(
        audio_lengths
    )

    durations = create_timeline(
        audio_lengths
    )

    images = []

    for index, scene in enumerate(
        job.storyboard.scenes
    ):

        progress(
            f"Composing scene "
            f"{index + 1}/{len(localized)}"
        )

        title, narration = localized[index]

        try:

            image = compose_scene(
                scene=scene,
                position=index,
                total=len(localized),
                title=title,
                narration=narration,
                source_title=(
                    blueprint.evidence.title
                ),
                source_image=(
                    job.source_images.get(
                        scene.source_asset
                    )
                ),
                palette=palette,
            )

        except ValueError as error:

            raise GenerationError(
                str(error)
            ) from None

        images.append(image)

    progress(
        "Assembling final video"
    )

    result = render_video(
        images=images,
        audios=audios,
        durations=durations,
        motions=[
            scene.motion
            for scene in job.storyboard.scenes
        ],
        progress=progress,
    )

    # Keep only the most recent rendered MP4
    # to limit Streamlit session memory.

    job.videos.clear()

    job.videos[output_key] = result

    return result