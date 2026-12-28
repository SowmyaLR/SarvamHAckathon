import hashlib

import streamlit as st

from editorial.blueprint import CreativeBlueprint

from illustrations import (
    TOPICS,
    suggest_topics,
)

from render import (
    PALETTES,
    render_png,
)

from story import GenerationError


def blueprint_id(
    blueprint: CreativeBlueprint,
) -> str:

    raw = (
        blueprint.english.model_dump_json()
        + blueprint.evidence.model_dump_json()
        + blueprint.brief.model_dump_json()
        + str(blueprint.revision_count)
    )

    return hashlib.sha256(
        raw.encode("utf-8")
    ).hexdigest()[:16]


def public_source(
    blueprint: CreativeBlueprint,
) -> str | None:

    url = blueprint.evidence.url

    if url.startswith("https://"):
        return url

    return None


def append_source(
    caption: str,
    blueprint: CreativeBlueprint,
) -> str:

    source_url = public_source(blueprint)

    if not source_url:
        return caption.strip()

    if source_url in caption:
        return caption.strip()

    return (
        caption.rstrip()
        + "\n\n"
        + source_url
    )


def display_draft(
    blueprint: CreativeBlueprint,
    language: str,
    key: str,
):

    prefix = (
        f"editorial_{blueprint_id(blueprint)}"
        f"_{language}"
    )

    cache = st.session_state.setdefault(
        "editorial_display",
        {},
    )

    if prefix not in cache:

        draft = blueprint.localize(
            language,
            key,
        )

        draft.caption = append_source(
            draft.caption,
            blueprint,
        )

        cache[prefix] = draft

    return cache[prefix], prefix


def show_references(
    blueprint: CreativeBlueprint,
    draft,
) -> None:

    with st.expander("Source and evidence"):

        st.write(blueprint.evidence.title)

        source_url = public_source(blueprint)

        if source_url:
            st.link_button(
                "Open original source",
                source_url,
            )

        st.caption(
            "Post references: "
            + ", ".join(map(str, draft.references))
        )

        for index, card in enumerate(
            draft.cards,
            start=1,
        ):

            st.caption(
                f"Card {index}: "
                + ", ".join(map(str, card.references))
            )

        for index, passage in enumerate(
            blueprint.evidence.passages,
            start=1,
        ):

            st.text(f"{index}. {passage}")

        st.caption(
            "References describe the original AI-generated "
            "draft. Review facts and subsequent manual edits."
        )


def render_post(
    draft,
    blueprint: CreativeBlueprint,
    prefix: str,
    language: str,
) -> None:

    st.subheader("Your social post")

    caption = st.text_area(
        "Edit your post",
        value=draft.caption,
        height=420,
        key=f"{prefix}_caption",
        label_visibility="collapsed",
    )

    draft.caption = caption

    final_text = append_source(
        caption,
        blueprint,
    )

    st.download_button(
        "Download post",
        data=final_text.encode("utf-8"),
        file_name=f"storyrang-{language.lower()}.txt",
        mime="text/plain",
        key=f"{prefix}_download_post",
        on_click="ignore",
        width="stretch",
    )

    with st.expander("Copy ready-to-publish post"):

        st.code(
            final_text,
            language=None,
            wrap_lines=True,
        )

    st.caption(
        "Manual edits apply only to this language "
        "and this post."
    )


def render_cards(
    draft,
    blueprint: CreativeBlueprint,
    prefix: str,
    language: str,
) -> None:

    st.subheader("Your illustrated carousel")

    position = st.radio(
        "Choose card",
        list(range(len(draft.cards))),
        format_func=lambda index: f"Card {index + 1}",
        horizontal=True,
        key=f"{prefix}_position",
    )

    card = draft.cards[position]
    card_prefix = f"{prefix}_card_{position}"

    settings = st.session_state.setdefault(
        "storyrang_card_settings",
        {},
    )

    preferences = settings.setdefault(
        prefix,
        {
            "palette": "Marigold",
            "style": "Cartoon",
            "topics": list(
                suggest_topics(blueprint.english.cards)
            ),
        },
    )

    with st.expander("Customize illustration"):

        style = st.radio(
            "Illustration style",
            ["Cartoon", "Infographic"],
            index=["Cartoon", "Infographic"].index(
                preferences["style"]
            ),
            horizontal=True,
            key=f"{prefix}_style",
        )

        palette = st.selectbox(
            "Colour palette",
            list(PALETTES),
            index=list(PALETTES).index(
                preferences["palette"]
            ),
            key=f"{prefix}_palette",
        )

        topic = st.selectbox(
            "Visual illustration",
            list(TOPICS),
            index=list(TOPICS).index(
                preferences["topics"][position]
            ),
            key=f"{card_prefix}_topic",
        )

        preferences["style"] = style
        preferences["palette"] = palette
        preferences["topics"][position] = topic

    with st.expander("Edit card text"):

        card.title = st.text_input(
            "Title",
            value=card.title,
            max_chars=max(70, len(card.title)),
            key=f"{card_prefix}_title",
        )

        card.body = st.text_area(
            "Description",
            value=card.body,
            max_chars=max(155, len(card.body)),
            key=f"{card_prefix}_body",
        )

    args = (
        card.title,
        card.body,
        position,
        palette,
        public_source(blueprint),
        style,
        tuple(preferences["topics"]),
    )

    cache_key = "storyrang_latest_card_render"

    cached = st.session_state.get(cache_key)

    if cached is None or cached["args"] != args:

        png = render_png(*args)

        st.session_state[cache_key] = {
            "args": args,
            "png": png,
        }

    else:

        png = cached["png"]

    st.image(
        png,
        width=480,
    )

    st.download_button(
        "Download image",
        data=png,
        file_name=(
            f"storyrang-{language.lower()}"
            f"-{position + 1}.png"
        ),
        mime="image/png",
        key=f"{card_prefix}_download",
        on_click="ignore",
        width="stretch",
    )


def content_studio(
    blueprint: CreativeBlueprint,
    language: str,
    output: str,
    key: str,
) -> None:

    prefix = (
        f"editorial_{blueprint_id(blueprint)}"
        f"_{language}"
    )

    cache = st.session_state.setdefault(
        "editorial_display",
        {},
    )

    if (
        prefix not in cache
        and language != "English"
        and language not in blueprint.localized_drafts
    ):

        if not st.button(
            f"Generate {language} content",
            type="primary",
            key=f"{prefix}_localize",
            disabled=not bool(key),
        ):

            st.caption(
                "Your original narrative is preserved. "
                "Localization will not include manual edits "
                "from other languages."
            )

            return

    try:

        with st.spinner(
            f"Preparing your {language} story..."
        ):

            draft, prefix = display_draft(
                blueprint,
                language,
                key,
            )

    except GenerationError as error:

        st.error(str(error))
        return

    if output == "Text + Image":

        post, cards = st.columns(
            [1, 1],
            gap="large",
        )

        with post:

            render_post(
                draft,
                blueprint,
                prefix,
                language,
            )

        with cards:

            render_cards(
                draft,
                blueprint,
                prefix,
                language,
            )

    elif output == "Text only":

        render_post(
            draft,
            blueprint,
            prefix,
            language,
        )

    elif output == "Image only":

        render_cards(
            draft,
            blueprint,
            prefix,
            language,
        )

    show_references(
        blueprint,
        draft,
    )