
import re
from urllib.parse import urlsplit, unquote

from dataclasses import dataclass, field

import httpx

from translation import Blueprint

from story import GenerationError, Story, compose_english
from editorial.frameworks import INTENT_GUIDANCE, PERSPECTIVE_GUIDANCE

from editorial.models import CreatorContext


def creative_guidance(context: CreatorContext) -> str:
    """Add editorial direction without requesting editorial metadata."""
    return "\n".join((
        f"Communication goal: {context.intent}. {INTENT_GUIDANCE[context.intent]}",
        f"Author perspective: {context.perspective}. {PERSPECTIVE_GUIDANCE[context.perspective]}",
        "Keep the Classic theme, persona, platform and narrative structure. "
        "For named products or projects, name the evidenced subject naturally in the post "
        "and at least one card. Explain the actual problem, motivation if supported, "
        "and why the solution matters; avoid generic feature summaries.",
        "Choose a narrative progression appropriate to the goal: problem to solution, "
        "experience to reflection, observation to insight, or question to discovery. "
        "Use it as writing guidance only; never output strategy or analysis fields.",
        "Creator-provided passages are attributed personal context, not independent verification. "
        "For an explicitly selected personal or creator perspective, first-person wording "
        "is permitted only for experiences and ownership actually supplied by the creator. "
        "Never infer authorship from a URL or invent motivations, outcomes or usage. "
        "When telling an illustrative scene, clearly distinguish it from real experience.",
    ))


@dataclass
class CreativeBlueprint(Blueprint):
    creator_context: CreatorContext | None = None
    revision_count: int = 0
    localized_drafts: dict = field(default_factory=dict)

    def protected_terms(self) -> list[str]:
        # No model-generated metadata or extra API call. Protect an exact
        # GitHub repository name when it actually appears in the draft.
        url = urlsplit(self.evidence.url)
        if url.hostname != "github.com":
            return []
        parts = url.path.strip("/").split("/")
        if len(parts) < 2:
            return []
        name = unquote(parts[1]).removesuffix(".git")
        if not re.fullmatch(r"[A-Za-z0-9_.-]{2,100}", name):
            return []
        pattern = r"(?<![\w])" + re.escape(name) + r"(?![\w])"
        return sorted(set(re.findall(pattern, self.english.model_dump_json(), re.I)))

    def translate_field(
        self,
        client: httpx.Client,
        text: str,
        language: str,
    ) -> str:

        if language == "English":
            return text

        # Keep brand names outside translation requests.
        # Translate the surrounding natural-language
        # fragments using the existing Mayura cache.
        terms = self.protected_terms()

        if not terms:
            return super().translate_field(
                client,
                text,
                language,
            )

        pattern = re.compile(
            r"(?<!\w)(" + "|".join(re.escape(term) for term in terms) + r")(?!\w)"
        )

        parts = pattern.split(text)

        translated_parts = []

        for part in parts:

            if not part:
                continue

            if part in terms:
                translated_parts.append(part)
                continue

            if not any(
                char.isalpha()
                for char in part
            ):
                translated_parts.append(part)
                continue

            leading = part[
                :len(part) - len(part.lstrip())
            ]

            trailing = part[
                len(part.rstrip()):
            ]

            translated = (
                super().translate_field(
                    client,
                    part.strip(),
                    language,
                )
            )

            translated_parts.append(
                leading
                + translated
                + trailing
            )

        return "".join(
            translated_parts
        )

    def localize(
        self,
        language: str,
        key: str,
    ):

        if language not in self.localized_drafts:

            draft = super().localize(
                language,
                key,
            )

            self.localized_drafts[
                language
            ] = draft.model_copy(
                deep=True
            )

        return self.localized_drafts[
            language
        ].model_copy(
            deep=True
        )

    def refine(self, feedback: str, key: str) -> None:
        if self.revision_count >= 1:
            raise GenerationError("The revision limit has been reached.")
        if self.creator_context is None:
            raise GenerationError("Create a new story before refining.")
        if not feedback.strip():
            raise GenerationError("Enter refinement feedback.")
        revised = compose_english(
            self.brief, self.evidence, key,
            creative_guidance=creative_guidance(self.creator_context),
            previous=self.english, revision_feedback=feedback.strip(),
        )
        if not isinstance(revised, Story):
            raise GenerationError("The refined story must contain a post and carousel.")
        # Commit only after successful generation and validation.
        self.english = revised
        self.translations.clear()
        self.localized_drafts.clear()
        self.revision_count += 1
