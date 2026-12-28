
from pathlib import Path

import streamlit as st


ASSETS_DIR = Path(__file__).resolve().parents[1] / "assets"
LOGO_PATH = ASSETS_DIR / "storyrang-logo.png"


def render_header(compact: bool = False) -> None:
    """Render the StoryRang header in creation or preview mode."""

    if LOGO_PATH.is_file():
        st.image(
            str(LOGO_PATH),
            width=220 if compact else 360,
        )
    else:
        st.title("StoryRang")
        st.caption(
            "One Link. Many Stories. Every Language."
        )

    if not compact:
        st.subheader(
            "Your ideas deserve to be heard in every language."
        )

        st.write(
            "Turn something you read, something you built, "
            "or something you experienced into engaging "
            "social media posts, illustrated carousels "
            "and narrated short videos."
        )

        st.caption(
            "Share a link, write your thoughts or simply "
            "speak. Express your story across 11 languages."
        )

    st.caption("Powered by Sarvam AI")

    st.divider()
