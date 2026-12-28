import streamlit as st

from translation import LANGUAGE_CODES


LANGUAGES = [
    "English",
    "Tamil",
    "Hindi",
    "Telugu",
    "Kannada",
    "Malayalam",
    "Bengali",
    "Gujarati",
    "Punjabi",
    "Marathi",
    "Odia",
]


NATIVE_NAMES = {
    "English": "English",
    "Tamil": "தமிழ்",
    "Hindi": "हिन्दी",
    "Telugu": "తెలుగు",
    "Kannada": "ಕನ್ನಡ",
    "Malayalam": "മലയാളം",
    "Bengali": "বাংলা",
    "Gujarati": "ગુજરાતી",
    "Punjabi": "ਪੰਜਾਬੀ",
    "Marathi": "मराठी",
    "Odia": "ଓଡ଼ିଆ",
}


def language_selector(
    key: str = "storyrang_language",
    default: str = "English",
    label: str = "Output language",
) -> str:

    return st.selectbox(
        label,
        LANGUAGES,
        index=LANGUAGES.index(default),
        format_func=lambda language: (
            f"{language} · {NATIVE_NAMES[language]}"
            if language != "English"
            else "English"
        ),
        key=key,
    )


def input_language_selector() -> str:

    language = st.selectbox(
        "Spoken language",
        ["Auto-detect"] + LANGUAGES,
        key="editorial_spoken_language",
    )

    if language == "Auto-detect":
        return "unknown"

    if language == "English":
        return "en-IN"

    return LANGUAGE_CODES[language]