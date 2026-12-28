
import re

import urllib3

from lxml.etree import ParserError

from sources import Evidence, SourceError, extract
from story import GenerationError

from editorial.models import CreatorContext


MAX_INPUT_CHARACTERS = 6000

MAX_EVIDENCE_CHARACTERS = 8000

MAX_PASSAGES = 18

PASSAGE_SIZE = 850

# Internal identifier, not an actual website.
PERSONAL_SOURCE = "storyrang://creator-input"


def split_passages(text: str) -> list[str]:
    text = text.strip()

    paragraphs = re.split(
        r"\n\s*\n",
        text,
    )

    passages = []

    for paragraph in paragraphs:
        paragraph = " ".join(
            paragraph.split()
        )

        while paragraph:
            chunk = paragraph[:PASSAGE_SIZE]

            if len(paragraph) > PASSAGE_SIZE:
                boundary = chunk.rfind(" ")

                if boundary > 0:
                    chunk = chunk[:boundary]

            passages.append(chunk)

            paragraph = paragraph[
                len(chunk):
            ].strip()

            if len(passages) >= MAX_PASSAGES:
                return passages

    return passages


def bounded_passages(
    passages: list[str],
) -> list[str]:

    result = []
    remaining = MAX_EVIDENCE_CHARACTERS

    for passage in passages[:MAX_PASSAGES]:

        if remaining <= 0:
            break

        text = passage[:remaining].strip()

        if text:
            result.append(text)
            remaining -= len(text)

    return result


def prepare_evidence(
    source_type: str,
    url: str,
    text: str,
    context: CreatorContext,
) -> Evidence:

    if source_type == "URL":

        if not url.startswith("https://"):
            raise GenerationError(
                "Enter a public HTTPS URL."
            )

        try:
            evidence = extract(url)

        except SourceError as error:
            raise GenerationError(
                str(error)
            ) from None

        except (
            urllib3.exceptions.HTTPError,
            OSError,
            ValueError,
            ParserError,
        ):
            raise GenerationError(
                "Could not retrieve the public source. "
                "Check the URL and network connection."
            ) from None

        passages = bounded_passages(
            evidence.passages
        )

        # Personal context remains separately identified
        # from independently retrieved source evidence.
        if context.thoughts.strip():
            passages.append(
                "[Creator-provided context] "
                + context.thoughts.strip()
            )

        return Evidence(
            url=evidence.url,
            title=evidence.title,
            passages=passages,
        )

    if source_type not in ("Text", "Voice"):
        raise GenerationError(
            "Unsupported source type."
        )

    text = text.strip()

    if len(text) < 20:
        raise GenerationError(
            "Share at least 20 characters of "
            "your thoughts or experience."
        )

    if len(text) > MAX_INPUT_CHARACTERS:
        raise GenerationError(
            "Please keep your input within "
            "6,000 characters."
        )

    passages = [
        "[Creator-provided account] " + passage
        for passage in split_passages(text)
    ]

    if context.thoughts.strip():
        passages.append(
            "[Additional creator context] "
            + context.thoughts.strip()
        )

    return Evidence(
        url=PERSONAL_SOURCE,
        title="Creator-provided story",
        passages=passages,
    )
