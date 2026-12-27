import inspect

from importlib.metadata import version

from google.adk.runners import (
    Runner,
    InMemoryRunner
)

from google.adk.events import (
    Event,
    EventActions
)

from google.adk.agents.run_config import RunConfig


print("ADK version:")
print(version("google-adk"))

print("\nRunner source:")
print(inspect.getfile(Runner))

print("\nRunner.run_async signature:")
print(inspect.signature(Runner.run_async))

print("\nIs run_async an async generator?")
print(
    inspect.isasyncgenfunction(Runner.run_async)
)

print("\nInMemoryRunner inheritance:")
print(InMemoryRunner.__mro__)

print("\nEvent fields:")
print(list(Event.model_fields.keys()))

print("\nEventActions fields:")
print(list(EventActions.model_fields.keys()))

print("\nRunConfig fields:")
print(list(RunConfig.model_fields.keys()))