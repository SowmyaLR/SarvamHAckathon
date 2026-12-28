import streamlit as st

from editorial.blueprint import CreativeBlueprint
from story import GenerationError, creator_voice


def review_editorial(blueprint: CreativeBlueprint, key: str) -> None:
    context = blueprint.creator_context
    if context is None:
        return

    with st.expander("Story direction and refinement", expanded=False):
        st.caption("Source")
        st.write(blueprint.evidence.title)
        left, right = st.columns(2)
        with left:
            st.caption("Communication intent")
            st.write(context.intent)
            st.caption("Theme")
            st.write(blueprint.brief.theme)
        with right:
            st.caption("Author perspective")
            st.write(context.perspective)
            st.caption("Creator voice")
            st.write(creator_voice(blueprint.brief.theme, blueprint.brief.persona))
        st.caption("The creative direction guides the Classic story engine; no separate editorial draft is generated.")

        if blueprint.revision_count >= 1:
            st.caption("The one-revision limit has been reached. You can still edit the preview manually.")
            return

        feedback = st.text_area(
            "Refine your story",
            placeholder="Strengthen the opening, explain the problem, make it more personal...",
            max_chars=1000,
            key="editorial_revision_feedback",
        )
        st.caption("Refinement replaces generated outputs and manual edits only after a successful response.")
        confirmed = st.checkbox(
            "Replace existing outputs with the refined story",
            key="confirm_editorial_revision",
        )
        if st.button(
            "Refine story",
            disabled=not (key and feedback.strip() and confirmed),
            key="revise_editorial",
        ):
            try:
                with st.spinner("Refining your narrative..."):
                    blueprint.refine(feedback, key)
            except GenerationError as error:
                st.error(str(error))
                return
            for name in (
                "editorial_display", "storyrang_card_settings",
                "storyrang_latest_card_render", "video_job",
            ):
                st.session_state.pop(name, None)
            st.rerun()
