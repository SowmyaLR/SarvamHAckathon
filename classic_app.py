import os
from typing import get_args
from studio.workspace import editorial_workspace

import streamlit as st
import urllib3
from lxml.etree import ParserError
from pydantic import ValidationError

from sources import Evidence, SourceError, extract
from story import PERSONAS, Brief, Card, Carousel, GenerationError, Post, Story, compose_english, creator_voice
from translation import Blueprint
from video.studio import video_studio

st.set_page_config(page_title="StoryRang · Creator studio", page_icon="✽", layout="wide")


def load_story(story: Post | Carousel, evidence: Evidence | None, label: str):
    state = st.session_state
    state.draft = story
    state.evidence = evidence
    state.label = label
    if isinstance(story, Post) and evidence:
        story.caption += f"\n\n{evidence.url}"
    state.position = 0
    state.palette = "Marigold"
    state.revision = state.get("revision", 0) + 1
    if isinstance(story, Carousel):
        from illustrations import suggest_topics

        original = state.blueprint.english if evidence else story
        state.topics = suggest_topics(original.cards)


def example():
    st.session_state.pop("blueprint", None)
    cards = [
        ("The last bus stop", "A free morning. A familiar bus. And a part of the city you’ve never seen."),
        ("Take the long way", "Step off at the end of the line. Find a little café and ask where the locals go for a walk."),
        ("Bring back a story", "Keep one small memory from the trip. A sound, a sketch or a street you want to visit again."),
    ]
    story = Story(
        caption="What if your next adventure started at the last bus stop?\n\n"
                "Pick a free morning, take a familiar route a little farther and walk back "
                "through streets you’ve never explored.\n\nWhich corner of your city would "
                "you visit first?\n\n#SlowTravel #CityWalks",
        references=[1],
        cards=[Card(title=title, body=body, references=[1]) for title, body in cards],
    )
    load_story(story, None, "Editable example")


def api_sidebar():
    with st.sidebar:
        st.subheader("Sarvam settings")
        st.text_input(
            "Sarvam API key",
            type="password",
            key="sarvam_key",
            autocomplete="off",
            placeholder="Paste your key",
            help="Used for this session only. Leave blank to use SARVAM_API_KEY if configured.",
        )
        st.button("Clear key", on_click=clear_key, disabled=not st.session_state.sarvam_key)
        st.caption(
    "Your API key is used only for requested "
    "Sarvam operations, including editorial "
    "generation, quality evaluation, transcription, "
    "translation and narration. "
    "The classic example works offline."
)


def clear_key():
    st.session_state.sarvam_key = ""


def remix(blueprint: Blueprint, language: str, key: str):
    try:
        with st.spinner(f"Preparing your {language} draft…"):
            story = blueprint.localize(language, key)
    except GenerationError as error:
        st.error(str(error))
        st.info("Your English draft is saved. Use Remix to resume or choose English to open it.")
        return
    brief = blueprint.brief
    voice = creator_voice(brief.theme, brief.persona)
    load_story(story, blueprint.evidence, f"{language} · {brief.platform} · {brief.theme} · {voice}")


def generate(url: str, settings: dict, retry: bool, key: str):
    if not url.startswith("https://") or len(url) < 10:
        st.error("Enter a public HTTPS article or GitHub repository URL.")
        return
    if not key:
        st.error("Enter your Sarvam API key in the sidebar to generate from links. The example works offline.")
        return
    try:
        evidence = extract(url)
    except SourceError as error:
        st.error(str(error))
        return
    except urllib3.exceptions.SSLError:
        st.error("Could not verify the site's HTTPS certificate. Check the certificate or network settings.")
        return
    except urllib3.exceptions.TimeoutError:
        st.error("The connection timed out or could not be established. Check the address and try again.")
        return
    except (OSError, urllib3.exceptions.HTTPError):
        st.error("Could not reach the site. Check the hostname and network connection.")
        return
    except (ValueError, ParserError):
        st.error("Check that the URL and redirects point to a public HTTPS page on port 443 with readable HTML or text.")
        return
    try:
        brief = Brief(url=url, **settings)
        with st.spinner("Writing your English draft with Sarvam-105B…"):
            story = compose_english(brief, evidence, key, retry=retry)
    except GenerationError as error:
        st.error(str(error))
        return
    except ValidationError:
        st.error("Check the source URL and selected story settings.")
        return
    st.session_state.blueprint = Blueprint(brief, evidence, story)
    remix(st.session_state.blueprint, brief.language, key)


def settings_panel():
    with st.container():
        st.subheader("Story settings")
        url = st.text_input("Source URL", placeholder="https://…", max_chars=2048)
        settings = {}
        for name, field in Brief.model_fields.items():
            if name == "url":
                continue
            label = "Creator persona" if name == "persona" else name.title()
            settings[name] = st.selectbox(label, get_args(field.annotation))
            if name == "persona":
                voice = creator_voice(settings["theme"], settings["persona"])
                st.caption(f"**{voice}** · {PERSONAS[voice]}")
        retry = st.checkbox(
            "Retry once if a complete draft fails checks",
            help="Allows one extra paid request only when enough of the original 5,000 output tokens "
                 "remain for another full draft. Cut-off responses are not retried.",
        )
        language = settings["language"]
        key = st.session_state.sarvam_key.strip() or os.getenv("SARVAM_API_KEY", "").strip()
        if language != "English":
            st.caption("Mayura translates the finished copy. Translation is billed by character.")
        st.caption("Generate writes a new English draft from source excerpts. Generating or remixing replaces edits.")
        if st.button("✦ Generate story", type="primary", width="stretch"):
            generate(url.strip(), settings, retry, key)
        blueprint = st.session_state.get("blueprint")
        if blueprint and blueprint.matches(url.strip(), settings):
            if st.button(f"Remix in {language}", width="stretch"):
                remix(blueprint, language, key)
            st.caption("Remix reuses the original English draft and saved translations. No new writing charge.")
    st.button("Load example", on_click=example, width="stretch")
    return settings["format"]


def show_sources(story: Post | Carousel, evidence: Evidence):
    with st.expander("Source & references"):
        st.text(evidence.title)
        st.text(evidence.url)
        if isinstance(story, Post):
            st.text(f"Post → {', '.join(map(str, story.references))}")
        if isinstance(story, Carousel):
            for position, card in enumerate(story.cards, 1):
                st.text(f"Card {position} → {', '.join(map(str, card.references))}")
        for number, passage in enumerate(evidence.passages, 1):
            st.text(f"{number}. {passage}")
    st.caption("References apply to the original draft. Review facts and edits before sharing.")


def edit_card():
    from illustrations import TOPICS
    from render import PALETTES, render_png

    state = st.session_state
    style = st.radio("Illustration style", ["Cartoon", "Infographic"], horizontal=True)
    position = st.radio("Carousel", range(3), format_func=lambda number: f"Card {number + 1}",
                        key="position", horizontal=True)
    card = state.draft.cards[position]
    prefix = f"{state.revision}_{position}"
    with st.expander("Edit this card"):
        card.title = st.text_input("Title", card.title, key=f"title_{prefix}", max_chars=max(70, len(card.title)))
        card.body = st.text_area("Body", card.body, key=f"body_{prefix}", max_chars=max(155, len(card.body)))
    choices = list(TOPICS)
    state.topics[position] = st.selectbox(
        "Picture for this card", choices, index=choices.index(state.topics[position]),
        key=f"picture_{prefix}",
        help="Suggested from the original English copy. Change it locally without another API call.",
    )
    palette = st.selectbox("Colour palette", list(PALETTES), key="palette")
    source_url = state.evidence.url if state.evidence else None
    args = (card.title, card.body, position, palette, source_url, style, tuple(state.topics))
    if state.get("last_render") != args:
        state.png = render_png(*args)
        state.last_render = args
    st.image(state.png, width="stretch")
    if source_url:
        st.link_button("Open original source", source_url, width="stretch")
    st.download_button("Save PNG", state.png, f"storyrang-{position + 1}.png", "image/png",
                       width="stretch", on_click="ignore")


def edit_post(story: Post):
    st.subheader("Social post")
    story.caption = st.text_area("Post", story.caption, key=f"post_{st.session_state.revision}",
                                 height=330, label_visibility="collapsed")
    st.download_button("Save TXT", story.caption.encode(), "storyrang.txt", "text/plain",
                       width="stretch", on_click="ignore")
    with st.expander("Copy text"):
        st.code(story.caption, language=None, wrap_lines=True)



def main():

    api_sidebar()

    with st.sidebar:

        st.divider()

        workspace = st.radio(
            "Creator workspace",

            [
                "Editorial Studio",
                "Classic Studio",
            ],

            key="storyrang_workspace",
        )

        st.caption(
            "StoryRang 2.0 · Powered by Sarvam"
        )

    if workspace == "Editorial Studio":

        editorial_workspace()

        return

    # Existing stable content-generation experience.

    if "draft" not in st.session_state:

        example()

    st.caption(
        "✽ STORYRANG / CLASSIC CREATOR STUDIO"
    )

    st.title(
        "One link, :orange[many stories.]"
    )

    st.write(
        "Turn a public article or GitHub project "
        "into multilingual social posts, "
        "illustrated cards and narrated short videos."
    )

    content_tab, video_tab = st.tabs(
        [
            "Content Studio",
            "Video Studio",
        ]
    )

    with content_tab:

        settings, output = st.columns(
            [1, 2],
            border=True,
        )

        with settings:

            selected = settings_panel()

        with output:

            story = st.session_state.draft

            st.caption(
                st.session_state.label
            )

            if selected == "Text + Image":

                preview, post = st.columns(
                    [1.35, 1]
                )

            else:

                preview = post = st.container()

            if selected != "Text only":

                with preview:

                    if isinstance(
                        story,
                        Carousel,
                    ):

                        st.subheader(
                            "Image cards"
                        )

                        edit_card()

                    else:

                        st.info(
                            "Choose Generate story "
                            "to create image cards."
                        )

            if selected != "Image only":

                with post:

                    if isinstance(
                        story,
                        Post,
                    ):

                        edit_post(story)

                    else:

                        st.info(
                            "Choose Generate story "
                            "to create a social post."
                        )

            if st.session_state.evidence:

                show_sources(
                    story,
                    st.session_state.evidence,
                )

    with video_tab:

        video_studio()


main()
