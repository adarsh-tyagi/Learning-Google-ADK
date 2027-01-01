import time

from opentelemetry import trace

from hr_assistant.tracing import configure_tracing


provider = configure_tracing()

tracer = trace.get_tracer("hr.demo")


try:

    with tracer.start_as_current_span(
        "hr.request"
    ) as request_span:

        request_span.set_attribute(
            "hr.operation",
            "policy_lookup"
        )

        with tracer.start_as_current_span(
            "hr.policy.read"
        ):

            time.sleep(0.05)

        print("Annual leave: 20 days")

finally:

    provider.shutdown()