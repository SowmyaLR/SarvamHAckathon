
import streamlit as st

from studio.workspace import editorial_workspace


# ------------------------------------------------------
# Application configuration
# ------------------------------------------------------

st.set_page_config(
    page_title="StoryRang · Creator Studio",
    page_icon="✽",
    layout="wide",
    initial_sidebar_state="collapsed",
)


# ------------------------------------------------------
# API key management
# ------------------------------------------------------

def clear_key() -> None:

    st.session_state[
        "sarvam_key"
    ] = ""


def api_sidebar() -> None:

    with st.sidebar:

        st.subheader(
            "Sarvam settings"
        )

        st.text_input(
            "Sarvam API key",
            type="password",
            key="sarvam_key",
            autocomplete="off",
            placeholder="Paste your API key",
            help=(
                "Used for this session only. "
                "Leave blank to use SARVAM_API_KEY "
                "if configured."
            ),
        )

        st.button(
            "Clear key",
            on_click=clear_key,
            disabled=not bool(
                st.session_state.get(
                    "sarvam_key",
                    "",
                )
            ),
            width="stretch",
        )

        st.caption(
            "Your API key is used only for "
            "requested Sarvam operations."
        )

        st.divider()

        with st.expander(
            "About StoryRang",
            expanded=False,
        ):

            st.markdown(
                "**One Link. Many Stories. "
                "Every Language.**"
            )

            st.write(
                "StoryRang helps you transform "
                "something you read, something "
                "you built, or something you "
                "experienced into engaging "
                "multilingual social content."
            )

            st.caption(
                "Social posts · Illustrated carousels "
                "· Narrated short videos"
            )

        st.caption(
            "Powered by Sarvam AI"
        )


# ------------------------------------------------------
# Application entry point
# ------------------------------------------------------

def main() -> None:

    api_sidebar()

    editorial_workspace()


if __name__ == "__main__":

    main()
