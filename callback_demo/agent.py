
import logging
import time

from google.adk.agents import Agent

from google.adk.agents.callback_context import (
    CallbackContext
)

from hr_assistant.config import MODEL


logging.basicConfig(level=logging.INFO)

logger = logging.getLogger("adk_learning")


def before_agent(
    callback_context: CallbackContext
):

    key = (
        f"temp:start:"
        f"{callback_context.agent_name}"
    )

    callback_context.state[key] = (
        time.perf_counter()
    )

    logger.info(
        "Agent started: %s",
        callback_context.agent_name
    )

    return None


def after_agent(
    callback_context: CallbackContext
):

    key = (
        f"temp:start:"
        f"{callback_context.agent_name}"
    )

    started_at = callback_context.state.get(key)

    if started_at is not None:

        elapsed = (
            time.perf_counter() - started_at
        )

        logger.info(
            "Agent completed: %s, duration=%.2fs",
            callback_context.agent_name,
            elapsed
        )

    return None


root_agent = Agent(
    name="callback_demo",

    model=MODEL,

    instruction="You are a helpful HR assistant.",

    before_agent_callback=before_agent,

    after_agent_callback=after_agent
)
