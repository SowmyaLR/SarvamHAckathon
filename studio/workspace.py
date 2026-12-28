import hashlib
import json
import os

import streamlit as st

from editorial.blueprint import CreativeBlueprint, creative_guidance

from editorial.context import (
    prepare_evidence,
    PERSONAL_SOURCE,
)

from editorial.intent import identify_intent
from editorial.models import CreatorContext

from editorial.frameworks import (
    INTENT_GUIDANCE,
    PERSPECTIVE_GUIDANCE,
)

from integrations.saaras import transcribe_audio

from studio.languages import (
    language_selector,
    input_language_selector,
)

from studio.header import render_header
from studio.editorial import review_editorial
from studio.content import content_studio

from story import (
    Brief,
    GenerationError,
    PERSONAS,
    THEMES,
    AUDIENCES,
    PLATFORMS,
    creator_voice,
    compose_english,
)

from video.studio import video_studio


OUTPUT_FORMATS = [
    "Text + Image",
    "Text only",
    "Image only",
    "Short video",
]


def get_api_key() -> str:

    return (
        st.session_state.get(
            "sarvam_key",
            "",
        ).strip()
        or os.getenv(
            "SARVAM_API_KEY",
            "",
        ).strip()
    )


def voice_input(key: str) -> str:

    st.caption(
        "Speak naturally in your preferred language. "
        "Maximum recording duration: 30 seconds."
    )

    language_code = input_language_selector()

    method = st.radio(
        "Audio source",
        ["Record voice", "Upload WAV"],
        horizontal=True,
        key="editorial_audio_method",
    )

    if method == "Record voice":

        audio = st.audio_input(
            "Record your thoughts",
            key="editorial_voice_recording",
        )

    else:

        audio = st.file_uploader(
            "Upload WAV recording",
            type=["wav"],
            key="editorial_voice_upload",
        )

    if audio is not None:

        data = audio.getvalue()

        audio_hash = hashlib.sha256(
            data + language_code.encode()
        ).hexdigest()

        cache = st.session_state.setdefault(
            "editorial_voice_cache",
            {},
        )

        if st.button(
            "Transcribe with Saaras",
            disabled=not bool(key),
            key="editorial_transcribe",
        ):

            try:

                if audio_hash not in cache:

                    with st.spinner(
                        "Understanding your voice..."
                    ):

                        transcript = transcribe_audio(
                            data,
                            key,
                            language_code,
                        )

                    cache.clear()
                    cache[audio_hash] = transcript

                st.session_state[
                    "editorial_voice_transcript"
                ] = cache[audio_hash]

            except GenerationError as error:

                st.error(str(error))

    return st.text_area(
        "Review your transcript",
        height=150,
        max_chars=6000,
        key="editorial_voice_transcript",
        help=(
            "Correct names or transcription errors "
            "before creating your story."
        ),
    )


def source_inputs(
    key: str,
) -> tuple[str, str, str, str]:

    url = st.text_input(
        "Public URL (optional)",
        placeholder=(
            "https://article, website or GitHub repository"
        ),
        max_chars=2048,
        key="editorial_source_url",
    ).strip()

    thoughts = st.text_area(
        "What would you like to share?",
        placeholder=(
            "Something you learned, something you built, "
            "an experience, an opinion or why this "
            "source matters to you..."
        ),
        height=150,
        max_chars=6000,
        key="editorial_source_text",
    ).strip()

    with st.expander("Add a voice note (optional)"):

        transcript = voice_input(key).strip()

    combined = "\n\n".join(
        part
        for part in (thoughts, transcript)
        if part
    )

    if url:

        return "URL", url, "", combined

    if transcript:

        return "Voice", "", combined, ""

    return "Text", "", combined, ""


def build_fingerprint(
    source_type: str,
    url: str,
    text: str,
    context: CreatorContext,
    brief: Brief,
) -> str:

    payload = {
        "source_type": source_type,
        "url": url,
        "text": text,
        "context": context.model_dump(),
        "brief": brief.model_dump(
            exclude={"language", "format"}
        ),
        "version": 4,
    }

    return hashlib.sha256(
        json.dumps(
            payload,
            sort_keys=True,
            ensure_ascii=False,
        ).encode("utf-8")
    ).hexdigest()


def generate_blueprint(
    source_type: str,
    url: str,
    text: str,
    context: CreatorContext,
    brief: Brief,
    key: str,
    fingerprint: str,
) -> CreativeBlueprint:

    stages = st.session_state.get(
        "storyrang_generation_stages"
    )

    if (
        stages is None
        or stages["fingerprint"] != fingerprint
    ):

        stages = {
            "fingerprint": fingerprint,
        }

        st.session_state[
            "storyrang_generation_stages"
        ] = stages

    if "evidence" not in stages:

        stages["evidence"] = prepare_evidence(
            source_type,
            url,
            text,
            context,
        )

    evidence = stages["evidence"]

    if "intent" not in stages:

        stages["intent"] = identify_intent(
            evidence,
            context,
            key,
        )

    resolved_context = context.model_copy(
        update={
            "intent": stages["intent"],
        }
    )

    if "draft" not in stages:

        stages["draft"] = compose_english(
            brief,
            evidence,
            key,
            creative_guidance=creative_guidance(resolved_context),
        )

    draft = stages["draft"]

    return CreativeBlueprint(
        brief=brief,
        evidence=evidence,
        english=draft.model_copy(deep=True),
        creator_context=resolved_context,
    )


def clear_outputs() -> None:

    for name in (
        "editorial_display",
        "storyrang_card_settings",
        "storyrang_latest_card_render",
        "video_job",
        "video_candidates",
        "video_source_url",
    ):

        st.session_state.pop(
            name,
            None,
        )


def new_story() -> None:

    clear_outputs()

    for name in list(st.session_state.keys()):

        if (
            name.startswith("editorial_")
            or name.startswith("video_")
            or name.startswith("storyrang_")
            or name in (
                "creative_blueprint",
                "creative_fingerprint",
                "creative_language",
                "creative_output",
            )
        ):

            st.session_state.pop(
                name,
                None,
            )


def edit_creative_brief() -> None:

    for name, value in st.session_state.get("storyrang_saved_brief", {}).items():
        st.session_state[name] = value
    st.session_state["storyrang_creation_language"] = st.session_state.get("creative_language", "English")
    st.session_state["editorial_output_format"] = st.session_state.get("creative_output", "Text + Image")
    st.session_state["storyrang_editing_brief"] = True


def creation_form(key: str) -> None:

    st.subheader("Tell us your story")

    source_type, url, text, thoughts = source_inputs(
        key
    )

    st.subheader("Creative direction")

    intent = st.selectbox(
        "What is your goal?",
        list(INTENT_GUIDANCE),
        key="editorial_intent",
        help=(
            "Auto-detect uses Sarvam Prism. "
            "Choose a specific goal to use your "
            "intent directly."
        ),
    )

    left, right = st.columns(2)

    with left:

        language = language_selector(
            key="storyrang_creation_language",
            default=st.session_state.get(
                "creative_language",
                "English",
            ),
        )

        theme = st.selectbox(
            "Storytelling theme",
            list(THEMES),
            key="editorial_theme",
        )

    with right:

        platform = st.selectbox(
            "Publishing platform",
            list(PLATFORMS),
            index=list(PLATFORMS).index(
                "LinkedIn"
            ),
            key="editorial_platform",
        )

        output = st.selectbox(
            "Output format",
            OUTPUT_FORMATS,
            key="editorial_output_format",
        )

    with st.expander("Advanced creative settings"):

        persona = st.selectbox(
            "Creator persona",
            ["Auto"] + list(PERSONAS),
            key="editorial_persona",
        )

        st.caption(
            PERSONAS[
                creator_voice(theme, persona)
            ]
        )

        audience = st.selectbox(
            "Audience",
            list(AUDIENCES),
            key="editorial_audience",
        )

        perspective = st.selectbox(
            "Author perspective",
            list(PERSPECTIVE_GUIDANCE),
            key="editorial_perspective",
        )

    if not key:

        st.info(
            "Enter your Sarvam API key "
            "in the sidebar to create your story."
        )

    if not st.button(
        "Create my story",
        type="primary",
        width="stretch",
        disabled=not bool(key),
        key="editorial_generate",
    ):

        return

    if not url and len(text.strip()) < 20:

        st.warning(
            "Provide a public URL or share at least "
            "20 characters of your thoughts."
        )

        return

    if len(text) > 6000:

        st.warning(
            "Keep combined thoughts and voice "
            "transcript within 6,000 characters."
        )

        return

    if len(thoughts) > 3000:

        st.warning(
            "When including a URL, keep additional "
            "thoughts and transcript within "
            "3,000 characters."
        )

        return

    if url and not url.startswith("https://"):

        st.warning("Enter a public HTTPS URL.")
        return

    context = CreatorContext(
        source_type=source_type,
        thoughts=thoughts,
        intent=intent,
        perspective=perspective,
    )

    brief = Brief(
        url=url if url else PERSONAL_SOURCE,
        language=language,
        theme=theme,
        persona=persona,
        platform=platform,
        audience=audience,
        format="Text + Image",
    )

    identity = build_fingerprint(
        source_type,
        url,
        text,
        context,
        brief,
    )

    existing = st.session_state.get(
        "creative_blueprint"
    )

    previous_identity = st.session_state.get(
        "creative_fingerprint"
    )

    try:

        if (
            existing is not None
            and identity == previous_identity
        ):

            blueprint = existing

        else:

            with st.spinner(
                "Understanding your intent "
                "and finding your story..."
            ):

                blueprint = generate_blueprint(
                    source_type,
                    url,
                    text,
                    context,
                    brief,
                    key,
                    identity,
                )

            clear_outputs()

        st.session_state["storyrang_saved_brief"] = {
            name: st.session_state[name]
            for name in (
                "editorial_source_url", "editorial_source_text",
                "editorial_voice_transcript", "editorial_intent", "editorial_theme",
                "editorial_platform", "editorial_persona", "editorial_audience",
                "editorial_perspective", "editorial_spoken_language", "editorial_audio_method",
            )
            if name in st.session_state
        }
        st.session_state[
            "creative_blueprint"
        ] = blueprint

        st.session_state[
            "creative_fingerprint"
        ] = identity

        st.session_state[
            "creative_language"
        ] = language

        st.session_state[
            "creative_output"
        ] = output

        st.session_state[
            "storyrang_editing_brief"
        ] = False

        st.session_state.pop(
            "storyrang_preview_language",
            None,
        )

        st.session_state.pop(
            "storyrang_preview_output",
            None,
        )

        st.rerun()

    except GenerationError as error:

        st.error(str(error))

        st.caption(
            "Completed generation stages are retained. "
            "You can resume after resolving the issue."
        )


def output_workspace(
    blueprint: CreativeBlueprint,
    key: str,
) -> None:

    left, right = st.columns(
        [3, 1]
    )

    with left:

        st.subheader(blueprint.evidence.title)

        st.caption(
            f"{blueprint.brief.platform} · "
            f"{blueprint.brief.theme} · "
            f"{blueprint.brief.audience}"
        )

    with right:

        st.button(
            "Edit creative brief",
            on_click=edit_creative_brief,
            width="stretch",
        )

        st.button(
            "New story",
            on_click=new_story,
            width="stretch",
        )

    left, right = st.columns(2)

    with left:

        language = language_selector(
            key="storyrang_preview_language",
            default=st.session_state.get(
                "creative_language",
                "English",
            ),
        )

    with right:

        output = st.selectbox(
            "Preview format",
            OUTPUT_FORMATS,
            index=OUTPUT_FORMATS.index(
                st.session_state.get(
                    "creative_output",
                    "Text + Image",
                )
            ),
            key="storyrang_preview_output",
        )

    st.session_state[
        "creative_language"
    ] = language

    st.session_state[
        "creative_output"
    ] = output

    st.divider()

    if output == "Short video":

        video_studio(
            blueprint=blueprint,
            language=language,
        )

    else:

        content_studio(
            blueprint,
            language,
            output,
            key,
        )

    st.divider()

    review_editorial(
        blueprint,
        key,
    )


def editorial_workspace() -> None:

    key = get_api_key()

    blueprint = st.session_state.get(
        "creative_blueprint"
    )

    editing = st.session_state.get(
        "storyrang_editing_brief",
        False,
    )

    show_creation = (
        blueprint is None or editing
    )

    render_header(
        compact=not show_creation
    )

    if show_creation:

        if blueprint is not None:

            if st.button(
                "Back to generated story"
            ):

                st.session_state[
                    "storyrang_editing_brief"
                ] = False

                st.rerun()

        _, center, _ = st.columns(
            [1, 6, 1]
        )

        with center:

            creation_form(key)

    else:

        output_workspace(
            blueprint,
            key,
        )
