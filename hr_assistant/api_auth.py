
import os
import secrets

from fastapi import Depends, HTTPException

from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from hr_assistant.security import (
    PRINCIPALS,
    Principal,
)


bearer_scheme = HTTPBearer(
    auto_error=False
)


def authenticate(
    credentials: HTTPAuthorizationCredentials | None = (
        Depends(bearer_scheme)
    ),
) -> Principal:

    if credentials is None:

        raise HTTPException(
            status_code=401,
            detail="Authentication required",
            headers={
                "WWW-Authenticate": "Bearer"
            },
        )

    configured_tokens = {

        "user_101": os.getenv(
            "HR_USER_101_TOKEN"
        ),

        "user_102": os.getenv(
            "HR_USER_102_TOKEN"
        ),
    }

    for user_id, token in configured_tokens.items():

        if token and secrets.compare_digest(

            credentials.credentials,

            token,
        ):

            return PRINCIPALS[user_id]

    raise HTTPException(

        status_code=401,

        detail="Invalid credentials",

        headers={
            "WWW-Authenticate": "Bearer"
        },
    )
