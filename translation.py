import re
import textwrap
from dataclasses import dataclass, field

import httpx

from sources import Evidence
from story import Brief, Carousel, GenerationError, Post, check_script

LANGUAGE_CODES = {
    "Hindi": "hi-IN", "Tamil": "ta-IN", "Telugu": "te-IN", "Kannada": "kn-IN",
    "Malayalam": "ml-IN", "Bengali": "bn-IN", "Gujarati": "gu-IN",
    "Marathi": "mr-IN", "Punjabi": "pa-IN", "Odia": "od-IN",
}


def translate_chunk(client: httpx.Client, text: str, language: str, theme: str) -> str:
    mode = "formal" if theme in ("Educational", "Professional") else "modern-colloquial"
    try:
        response = client.post("https://api.sarvam.ai/translate", json={
            "model": "mayura:v1",
            "input": text,
            "source_language_code": "en-IN",
            "target_language_code": LANGUAGE_CODES[language],
            "mode": mode,
            "output_script": "fully-native",
        })
        response.raise_for_status()
        translated = response.json()["translated_text"]
    except httpx.HTTPStatusError as error:
        status = error.response.status_code
        hint = {
            401: "Check your API key.",
            402: "Check your Sarvam balance.",
            403: "Check translation access.",
            429: "Check your quota or wait before retrying.",
        }.get(status, "Check translation availability.")
        raise GenerationError(f"Mayura translation failed (HTTP {status}). {hint}") from None
    except httpx.HTTPError:
        raise GenerationError("Could not reach Mayura. Check your connection.") from None
    except (ValueError, TypeError, KeyError):
        raise GenerationError("Mayura returned an unexpected translation response.") from None
    if not isinstance(translated, str) or not translated.strip():
        raise GenerationError("Mayura returned an empty translation.")
    translated = translated.strip()
    if any(char.isalpha() for char in text):
        check_script(translated, language, "Mayura translation")
    return translated


@dataclass
class Blueprint:
    brief: Brief
    evidence: Evidence
    english: Post | Carousel
    translations: dict[tuple[str, str], str] = field(default_factory=dict)

    def matches(self, url: str, settings: dict) -> bool:
        return self.brief.model_dump(exclude={"language"}) == {
            "url": url, **{name: value for name, value in settings.items() if name != "language"}
        }

    def translate_field(self, client: httpx.Client, text: str, language: str) -> str:
        lines = []
        for line in text.split("\n"):
            parts = []
            for chunk in textwrap.wrap(line, width=1000, break_on_hyphens=False):
                if not any(char.isalpha() for char in chunk) or re.fullmatch(r"(?:#\S+\s*)+", chunk):
                    parts.append(chunk)
                    continue
                cache_key = (language, chunk)
                if cache_key not in self.translations:
                    self.translations[cache_key] = translate_chunk(client, chunk, language, self.brief.theme)
                parts.append(self.translations[cache_key])
            lines.append(" ".join(parts))
        return "\n".join(lines)

    def localize(self, language: str, key: str) -> Post | Carousel:
        draft = self.english.model_copy(deep=True)
        if language == "English":
            return draft
        if not key or not key.isascii() or not key.isprintable() or " " in key:
            raise GenerationError("Enter a valid Sarvam API key for translation.")
        with httpx.Client(headers={"api-subscription-key": key}, timeout=30, trust_env=False) as client:
            if isinstance(draft, Post):
                draft.caption = self.translate_field(client, draft.caption, language)
            if isinstance(draft, Carousel):
                for card in draft.cards:
                    card.title = self.translate_field(client, card.title, language)
                    card.body = self.translate_field(client, card.body, language)
        return draft
