
import json
import logging

from datetime import datetime, timezone


logger = logging.getLogger("hr_assistant")


def log_event(event: str, **fields):

    record = {

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "event": event,

        **fields,
    }

    logger.info(
        json.dumps(
            record,
            default=str,
        )
    )


def log_error(event: str, **fields):

    record = {

        "timestamp": datetime.now(
            timezone.utc
        ).isoformat(),

        "event": event,

        **fields,
    }

    logger.error(
        json.dumps(
            record,
            default=str,
        )
    )
