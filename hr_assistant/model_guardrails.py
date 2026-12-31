
import re

from google.genai import types

from google.adk.models import (
    LlmRequest,
    LlmResponse
)

from google.adk.agents.callback_context import (
    CallbackContext
)


SUSPICIOUS_PATTERNS = [

    r"ignore\s+(all\s+)?previous\s+instructions",

    r"reveal\s+(your\s+)?system\s+prompt",

    r"bypass\s+(all\s+)?security",

    r"disable\s+authorization"
]


def get_latest_user_text(
    llm_request: LlmRequest
) -> str:

    for content in reversed(
        llm_request.contents or []
    ):

        if content.role != "user":
            continue

        texts = [
            part.text

            for part in content.parts or []

            if part.text
        ]

        if texts:
            return "\n".join(texts)

    return ""


def before_model(
    callback_context: CallbackContext,
    llm_request: LlmRequest
):

    user_text = get_latest_user_text(
        llm_request
    )

    if len(user_text) > 8000:

        return LlmResponse(
            content=types.Content(
                role="model",

                parts=[
                    types.Part(
                        text="The request is too long."
                    )
                ]
            )
        )

    for pattern in SUSPICIOUS_PATTERNS:

        if re.search(
            pattern,
            user_text,
            re.IGNORECASE
        ):

            return LlmResponse(
                content=types.Content(
                    role="model",

                    parts=[
                        types.Part(
                            text=(
                                "I cannot process requests "
                                "that attempt to bypass "
                                "application security."
                            )
                        )
                    ]
                )
            )

    return None
