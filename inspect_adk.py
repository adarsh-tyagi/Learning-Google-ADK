import inspect

from google.adk.agents import Agent, LlmAgent
from google.adk.runners import Runner

print("Agent alias:")
print(Agent is LlmAgent)

print("\nAgent source file:")
print(inspect.getfile(LlmAgent))

print("\nAgent inheritance:")
print(LlmAgent.__mro__)

print("\nAgent fields:")

for field, info in LlmAgent.model_fields.items():
    print(field, ":", info.annotation)

print("\nRunner source file:")
print(inspect.getfile(Runner))

print("\nRunner.run_async signature:")
print(inspect.signature(Runner.run_async))