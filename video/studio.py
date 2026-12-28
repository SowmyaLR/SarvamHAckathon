
import hashlib
import os

import streamlit as st

from render import PALETTES
from story import GenerationError
from translation import Blueprint

from video.config import CONFIG

from video.pipeline import (
    VideoJob,
    fingerprint,
    generate_video,
)

from video.source_assets import discover_images


def video_studio(
    blueprint: Blueprint | None = None,
    language: str | None = None,
) -> None:

    st.subheader("Your short video")

    st.caption(
        "Bring your story to life with "
        "illustrations and narration."
    )

    # Preserve compatibility with the classic workspace.
    # The unified workspace passes the blueprint directly.
    if blueprint is None:

        blueprint = st.session_state.get(
            "blueprint"
        )

    if blueprint is None:

        st.info(
            "Create a story before generating a video."
        )

        return

    # Use the language selected in the main workspace.
    # Do not introduce another language selector.
    if language is None:

        language = blueprint.brief.language

    st.caption(
        f"{blueprint.brief.theme} · "
        f"{blueprint.brief.persona} · "
        "40–50 seconds · Vertical MP4"
    )

    st.caption(
        f"Narration language: {language}"
    )

    # --------------------------------------------------
    # Video settings
    # --------------------------------------------------

    palette = st.selectbox(
        "Video palette",
        list(PALETTES),
        key="video_palette",
    )

    with st.expander(
        "Narration settings",
        expanded=False,
    ):

        pace = st.slider(
            "Speaking pace",
            min_value=0.9,
            max_value=1.3,
            value=1.0,
            step=0.1,
            key="video_pace",
        )

        st.caption(
            "Changing pace regenerates audio "
            "but reuses the storyboard and "
            "translations."
        )

    # --------------------------------------------------
    # Source identity
    # --------------------------------------------------

    source_url = blueprint.evidence.url

    has_public_source = (
        source_url.startswith("https://")
    )

    source_id = hashlib.sha256(
        source_url.encode("utf-8")
    ).hexdigest()[:16]

    # Reset source-specific state when the source changes.
    if (
        st.session_state.get(
            "video_source_url"
        )
        != source_url
    ):

        st.session_state[
            "video_source_url"
        ] = source_url

        st.session_state[
            "video_candidates"
        ] = []

        st.session_state.pop(
            "video_job",
            None,
        )

    # --------------------------------------------------
    # Optional source visuals
    # --------------------------------------------------

    selected = []

    if has_public_source:

        with st.expander(
            "Source visuals",
            expanded=False,
        ):

            st.caption(
                "StoryRang uses reusable illustrations "
                "by default. Include original source "
                "images only if you have permission "
                "to republish them."
            )

            if st.button(
                "Discover source images",
                key="discover_video_images",
            ):

                try:

                    with st.spinner(
                        "Discovering source images..."
                    ):

                        candidates = discover_images(
                            source_url
                        )

                    st.session_state[
                        "video_candidates"
                    ] = candidates

                except Exception:

                    st.warning(
                        "Source images could not "
                        "be discovered. Reusable "
                        "illustrations remain available."
                    )

            candidates = st.session_state.get(
                "video_candidates",
                [],
            )

            for asset in candidates:

                # Use the actual asset URL rather than
                # only its generated identifier.
                asset_identity = hashlib.sha256(
                    asset["url"].encode("utf-8")
                ).hexdigest()[:16]

                approved = st.checkbox(
                    (
                        f"Use {asset['id']}: "
                        f"{asset['description']}"
                    ),
                    key=(
                        f"video_asset_{source_id}_"
                        f"{asset_identity}"
                    ),
                )

                st.text(
                    asset["url"]
                )

                if approved:

                    selected.append(asset)

            if selected:

                # Permission is specific to the selected
                # set of images, not the entire source.
                selection_identity = hashlib.sha256(
                    "|".join(
                        sorted(
                            asset["url"]
                            for asset in selected
                        )
                    ).encode("utf-8")
                ).hexdigest()[:16]

                permission = st.checkbox(
                    "I have permission to reuse "
                    "the selected source images.",
                    key=(
                        f"video_permission_{source_id}_"
                        f"{selection_identity}"
                    ),
                )

                if not permission:

                    selected = []

                    st.caption(
                        "Source images will not be used "
                        "without your permission."
                    )

            else:

                st.caption(
                    "Using StoryRang illustrations."
                )

    else:

        # Personal and voice-based stories have no
        # external source URL to fetch images from.
        st.caption(
            "Your personal story will use "
            "StoryRang's reusable illustrations."
        )

    # --------------------------------------------------
    # API configuration
    # --------------------------------------------------

    key = (
        st.session_state.get(
            "sarvam_key",
            "",
        ).strip()
        or os.getenv(
            "SARVAM_API_KEY",
            "",
        ).strip()
    )

    # --------------------------------------------------
    # Video job identity and caching
    # --------------------------------------------------

    identity = fingerprint(
        blueprint,
        selected,
    )

    job = st.session_state.get(
        "video_job"
    )

    if (
        job is None
        or job.fingerprint != identity
    ):

        job = VideoJob(
            fingerprint=identity,
        )

        st.session_state[
            "video_job"
        ] = job

    output_key = (
        language,
        palette,
        pace,
        CONFIG.tts_model,
        CONFIG.tts_speaker,
    )

    if job.storyboard is not None:

        st.caption(
            "Storyboard saved. Completed "
            "translations and narration "
            "will be reused."
        )

    if not key:

        st.info(
            "Enter your Sarvam API key "
            "in the sidebar."
        )

    # --------------------------------------------------
    # Explicit video generation
    # --------------------------------------------------

    if st.button(
        (
            "Generate / resume video"
            if job.storyboard
            else "Create 45-second video"
        ),
        type="primary",
        disabled=not bool(key),
        key="generate_storyrang_video",
        width="stretch",
    ):

        with st.status(
            "Creating your video...",
            expanded=True,
        ) as status:

            def progress(message):

                status.update(
                    label=message,
                )

            try:

                generate_video(
                    job=job,
                    blueprint=blueprint,
                    language=language,
                    selected_assets=selected,
                    palette=palette,
                    key=key,
                    pace=pace,
                    progress=progress,
                )

                status.update(
                    label="Your story is ready!",
                    state="complete",
                    expanded=False,
                )

            except GenerationError as error:

                status.update(
                    label="Generation paused",
                    state="error",
                )

                st.error(
                    str(error)
                )

                st.info(
                    "Completed stages are saved. "
                    "Resume after resolving "
                    "the issue."
                )

            except Exception:

                status.update(
                    label="Unexpected rendering error",
                    state="error",
                )

                st.error(
                    "Video generation encountered "
                    "an unexpected error."
                )

    # --------------------------------------------------
    # Generation warnings
    # --------------------------------------------------

    for warning in job.warnings:

        st.warning(warning)

    if job.narration_duration is not None:

        st.caption(
            "Measured narration duration: "
            f"{job.narration_duration:.1f}s"
        )

    # --------------------------------------------------
    # Video preview and download
    # --------------------------------------------------

    video = job.videos.get(
        output_key
    )

    if video:

        preview, details = st.columns(
            [1, 1],
            gap="large",
        )

        with preview:

            st.video(
                video,
                format="video/mp4",
            )

        with details:

            st.markdown(
                "**Your StoryRang video**"
            )

            st.caption(
                f"{language} · "
                "1080 × 1920 · MP4"
            )

            st.caption(
                f"{blueprint.brief.theme} · "
                f"{blueprint.brief.platform}"
            )

            st.download_button(
                "Download video",
                data=video,
                file_name=(
                    f"storyrang-"
                    f"{language.lower()}.mp4"
                ),
                mime="video/mp4",
                on_click="ignore",
                width="stretch",
            )

            # Do not expose internal personal-story
            # identifiers as public source links.
            if has_public_source:

                st.link_button(
                    "Open original source",
                    source_url,
                    width="stretch",
                )

            st.caption(
                "Video narration is generated from "
                "the original creative blueprint, "
                "independently of manual post "
                "or carousel edits."
            )

    # --------------------------------------------------
    # Optional storyboard inspection
    # --------------------------------------------------

    if job.storyboard:

        with st.expander(
            "AI-directed storyboard",
            expanded=False,
        ):

            for index, scene in enumerate(
                job.storyboard.scenes
            ):

                localized = job.localized.get(
                    (language, index)
                )

                if localized is not None:

                    title, narration = localized

                else:

                    title = scene.title
                    narration = scene.narration

                st.markdown(
                    f"**Scene {index + 1}: "
                    f"{title}**"
                )

                st.text(
                    narration
                )

                if (
                    localized is None
                    and language != "English"
                ):

                    st.caption(
                        "Original English storyboard. "
                        "Localization occurs during "
                        "video generation."
                    )

                st.caption(
                    f"{scene.character} · "
                    f"{scene.expression} · "
                    f"{scene.action} · "
                    f"{scene.motion}"
                )

                st.caption(
                    "Evidence: "
                    + ", ".join(
                        map(
                            str,
                            scene.references,
                        )
                    )
                )

                if (
                    index
                    < len(job.storyboard.scenes) - 1
                ):

                    st.divider()

    # --------------------------------------------------
    # Reset video job
    # --------------------------------------------------

    if (
        job.storyboard is not None
        or job.audio_cache
        or job.videos
        or job.source_images
    ):

        if st.button(
            "Discard video and start again",
            key="reset_storyrang_video",
        ):

            st.session_state.pop(
                "video_job",
                None,
            )

            st.rerun()
