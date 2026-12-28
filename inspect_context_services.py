import inspect

from google.adk.sessions import (
    Session,
    DatabaseSessionService,
    InMemorySessionService
)

from google.adk.memory import (
    InMemoryMemoryService
)

from google.adk.artifacts import (
    InMemoryArtifactService
)

from google.adk.tools import ToolContext


classes = [
    Session,
    DatabaseSessionService,
    InMemorySessionService,
    InMemoryMemoryService,
    InMemoryArtifactService,
    ToolContext
]


for cls in classes:

    print("\nClass:", cls.__name__)

    print("Source:", inspect.getfile(cls))


print("\nSession fields:")

print(list(Session.model_fields.keys()))


print("\nAppend event signature:")

print(
    inspect.signature(
        DatabaseSessionService.append_event
    )
)


print("\nMemory search signature:")

print(
    inspect.signature(
        InMemoryMemoryService.search_memory
    )
)


print("\nArtifact save signature:")

print(
    inspect.signature(
        InMemoryArtifactService.save_artifact
    )
)