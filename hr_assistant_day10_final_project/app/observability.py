from __future__ import annotations

import hashlib
import logging
import os

from opentelemetry import trace

logger = logging.getLogger("hr_assistant.otel")


def configure_tracing():
    """Configure a local console exporter once; no hosted observability account is required."""
    if os.getenv("OTEL_CONSOLE_TRACING", "true").lower() != "true":
        return trace.get_tracer("hr_assistant")

    current_provider = trace.get_tracer_provider()
    if type(current_provider).__name__ == "ProxyTracerProvider":
        from opentelemetry.sdk.resources import Resource, SERVICE_NAME
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

        provider = TracerProvider(
            resource=Resource.create({SERVICE_NAME: "adk-hr-assistant"})
        )
        provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
        trace.set_tracer_provider(provider)
        logger.info("OpenTelemetry console exporter configured.")

    return trace.get_tracer("hr_assistant")


def safe_user_ref(user_id: str) -> str:
    """Return a stable pseudonymous identifier for application logs."""
    return hashlib.sha256(user_id.encode("utf-8")).hexdigest()[:12]
