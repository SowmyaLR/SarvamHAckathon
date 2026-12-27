import hashlib
import os

import streamlit as st

from render import PALETTES

from story import GenerationError

from translation import LANGUAGE_CODES

from video.config import CONFIG

from video.pipeline import (
    VideoJob,
    fingerprint,
    generate_video,
)

from video.source_assets import discover_images


def video_studio():

    st.subheader(
        "StoryRang Video Studio"
    )

    st.caption(
        "One story. Many languages. "
        "Now in motion."
    )

    blueprint = st.session_state.get(
        "blueprint"
    )

    if blueprint is None:

        st.info(
            "Generate a story from a public URL "
            "before creating a video."
        )

        return

    st.caption(
        f"{blueprint.brief.theme} · "
        f"{blueprint.brief.persona} · "
        "40–50 seconds · Vertical MP4"
    )

    languages = [
        "English",
        *LANGUAGE_CODES.keys(),
    ]

    settings_left, settings_right = (
        st.columns(2)
    )

    with settings_left:

        language = st.selectbox(
            "Narration language",
            languages,
            index=languages.index(
                blueprint.brief.language
            ),
            key="video_language",
        )

    with settings_right:

        palette = st.selectbox(
            "Video palette",
            list(PALETTES),
            key="video_palette",
        )

    with st.expander(
        "Narration settings"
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

    source_url = blueprint.evidence.url

    source_id = hashlib.sha256(
        source_url.encode()
    ).hexdigest()[:16]

    if (
        st.session_state.get(
            "video_source_url"
        )
        != source_url
    ):

        st.session_state.video_source_url = (
            source_url
        )

        st.session_state.video_candidates = []

        st.session_state.pop(
            "video_job",
            None,
        )

    with st.expander(
        "Source visuals"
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

                    st.session_state.video_candidates = (
                        discover_images(
                            source_url
                        )
                    )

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

        selected = []

        for asset in candidates:

            approved = st.checkbox(
                (
                    f"Use {asset['id']}: "
                    f"{asset['description']}"
                ),
                key=(
                    f"video_asset_{source_id}_"
                    f"{asset['id']}"
                ),
            )

            st.text(
                asset["url"]
            )

            if approved:

                selected.append(asset)

        if candidates:

            permission = st.checkbox(
                "I have permission to reuse "
                "the selected source images.",
                key=(
                    f"video_permission_{source_id}"
                ),
            )

        else:

            permission = False

            st.caption(
                "Using StoryRang illustrations."
            )

    if not permission:

        selected = []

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
            fingerprint=identity
        )

        st.session_state.video_job = job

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

    if st.button(
        (
            "Generate / resume video"
            if job.storyboard
            else "Create 45-second video"
        ),
        type="primary",
        disabled=not key,
        key="generate_storyrang_video",
    ):

        with st.status(
            "Creating your video...",
            expanded=True,
        ) as status:

            def progress(message):

                status.update(
                    label=message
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
                    "an unexpected error. "
                    "Check the application logs."
                )

    for warning in job.warnings:

        st.warning(warning)

    if job.narration_duration is not None:

        st.caption(
            "Measured narration duration: "
            f"{job.narration_duration:.1f}s"
        )

    if job.storyboard:

        with st.expander(
            "AI-directed storyboard"
        ):

            for index, scene in enumerate(
                job.storyboard.scenes
            ):

                localized = job.localized.get(
                    (language, index),
                    (
                        scene.title,
                        scene.narration,
                    ),
                )

                title, narration = localized

                st.markdown(
                    f"**Scene {index + 1}: "
                    f"{title}**"
                )

                st.text(
                    narration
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

    video = job.videos.get(
        output_key
    )

    if video:

        preview, details = st.columns(
            [1, 1]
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

            st.download_button(
                "Download video",
                data=video,
                file_name=(
                    f"storyrang-"
                    f"{language.lower()}.mp4"
                ),
                mime="video/mp4",
                on_click="ignore",
            )

            st.link_button(
                "Open original source",
                source_url,
            )

    if st.button(
        "Discard video and start again",
        key="reset_storyrang_video",
    ):

        st.session_state.pop(
            "video_job",
            None,
        )

        st.rerun()