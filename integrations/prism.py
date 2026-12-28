
from integrations.client import sarvam_post

from story import GenerationError


def evaluate_decisions(
    state: dict,
    questions: dict,
    key: str,
) -> dict:

    response = sarvam_post(
        "/v2/systemone",
        key,

        payload={
            "model": "sarvam-prism",
            "state": state,
            "questions": questions,
        },

        read_timeout=65.0,
    )

    answers = response.get("answers")

    if not isinstance(answers, dict):
        raise GenerationError(
            "Prism returned no usable answers."
        )

    if not set(questions).issubset(answers):
        raise GenerationError(
            "Prism returned incomplete "
            "editorial evaluation results."
        )

    return {
        "answers": answers,
        "usage": response.get("usage", {}),
    }
