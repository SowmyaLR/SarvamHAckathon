
import httpx

from story import GenerationError


BASE_URL = "https://api.sarvam.ai"


def identify_product(endpoint: str) -> str:
    """Identify the Sarvam product from its API endpoint."""

    path = endpoint.lower()

    if "chat/completions" in path:
        return "Sarvam LLM"

    if "text-to-speech" in path:
        return "Bulbul"

    if "speech-to-text" in path:
        return "Saaras"

    if "translate" in path:
        return "Mayura"

    if (
    "systemone" in path
    or "prism" in path
    or "decision" in path
):
        return "Prism"

    return "Sarvam API"


def sarvam_post(
    endpoint: str,
    key: str,
    *,
    payload: dict | None = None,
    data: dict | None = None,
    files: dict | None = None,
    read_timeout: float = 60.0,
) -> dict:

    if (
        not key
        or not key.isascii()
        or not key.isprintable()
        or any(char.isspace() for char in key)
    ):
        raise GenerationError(
            "Enter a valid Sarvam API key."
        )

    product = identify_product(endpoint)

    model = None

    if isinstance(payload, dict):
        model = payload.get("model")

    if model is None and isinstance(data, dict):
        model = data.get("model")

    # Include only non-sensitive diagnostic information.
    diagnostic = (
        f"Product: {product}. "
        f"Endpoint: {endpoint.split('?')[0]}."
    )

    if isinstance(model, str):
        diagnostic += f" Model: {model[:100]}."

    timeout = httpx.Timeout(
        read_timeout,
        connect=5.0,
        write=20.0,
        pool=5.0,
    )

    try:

        with httpx.Client(
            timeout=timeout,
            trust_env=False,
            follow_redirects=False,
            headers={
                "api-subscription-key": key,
            },
        ) as client:

            response = client.post(
                BASE_URL + endpoint,
                json=payload,
                data=data,
                files=files,
            )

            response.raise_for_status()

            result = response.json()

    except httpx.TimeoutException:

        raise GenerationError(
            f"{product} request timed out. "
            f"{diagnostic} "
            "Completed stages remain available. "
            "No automatic retry was attempted."
        ) from None

    except httpx.HTTPStatusError as error:

        status = error.response.status_code

        message = {
            400: "Check the API request settings.",
            401: "Check your API key.",
            402: "Check your Sarvam balance.",
            403: (
                "The request was refused. "
                "Check access to this product, "
                "model and endpoint."
            ),
            404: "Check endpoint availability.",
            413: "The input is too large.",
            422: "The request failed validation.",
            429: "Check your quota or rate limit.",
        }.get(
            status,
            "The service returned an unexpected error.",
        )

        raise GenerationError(
            f"{product} HTTP {status}. "
            f"{message} "
            f"{diagnostic} "
            "No automatic retry was attempted."
        ) from None

    except httpx.HTTPError:

        raise GenerationError(
            f"Could not connect to {product}. "
            f"{diagnostic}"
        ) from None

    except ValueError:

        raise GenerationError(
            f"{product} returned an invalid response. "
            f"{diagnostic}"
        ) from None

    if not isinstance(result, dict):

        raise GenerationError(
            f"Unexpected {product} response structure. "
            f"{diagnostic}"
        )

    return result
