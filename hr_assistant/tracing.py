from opentelemetry import trace

from opentelemetry.sdk.resources import Resource

from opentelemetry.sdk.trace import TracerProvider

from opentelemetry.sdk.trace.export import (
    BatchSpanProcessor,
    ConsoleSpanExporter,
)


def configure_tracing():

    provider = TracerProvider(

        resource=Resource.create({
            "service.name": "hr-adk-assistant"
        })
    )

    provider.add_span_processor(

        BatchSpanProcessor(
            ConsoleSpanExporter()
        )
    )

    trace.set_tracer_provider(provider)

    return provider