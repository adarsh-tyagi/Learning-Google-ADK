import inspect

from importlib.metadata import version


print("ADK version:", version("google-adk"))


try:

    from google.adk import Workflow

    from google.adk.workflow import (
        JoinNode,
        START
    )

    print("\nWorkflow constructor:")

    print(inspect.signature(Workflow))

    print("\nWorkflow source:")

    print(inspect.getfile(Workflow))

    print("\nJoinNode constructor:")

    print(inspect.signature(JoinNode))

    print("\nSTART:", START)

except ImportError:

    print(
        "Modern Workflow API is unavailable "
        "in this installed ADK version."
    )


try:

    from google.adk.agents import (
        SequentialAgent,
        ParallelAgent,
        LoopAgent
    )

    for cls in [
        SequentialAgent,
        ParallelAgent,
        LoopAgent
    ]:

        print("\nClass:", cls.__name__)

        print("Source:", inspect.getfile(cls))

        print("Constructor:", inspect.signature(cls))

except ImportError:

    print(
        "Legacy workflow agents are unavailable "
        "in this installed version."
    )