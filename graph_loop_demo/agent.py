
from google.adk import Event, Workflow
from google.adk.workflow import START


def initialize(
    node_input: str
):

    return {
        "topic": node_input,
        "draft": [],
        "iteration": 0
    }


def refine(
    node_input: dict
):

    result = dict(node_input)

    result["draft"] = [
        *result["draft"],
        f"Report point {result['iteration'] + 1}"
    ]

    result["iteration"] += 1

    return result


def review(
    node_input: dict
):

    if len(node_input["draft"]) >= 3:

        return Event(
            route="approved",
            output=node_input
        )

    if node_input["iteration"] >= 5:

        return Event(
            route="exhausted",
            output=node_input
        )

    return Event(
        route="retry",
        output=node_input
    )


def finalize(
    node_input: dict
) -> str:

    return (
        f"Approved report for {node_input['topic']}:\n"
        + "\n".join(node_input["draft"])
    )


def report_failure(
    node_input: dict
) -> str:

    return (
        "Report did not meet the requirements "
        "within the iteration budget."
    )


root_agent = Workflow(
    name="bounded_refinement_workflow",

    edges=[
        (
            START,
            initialize,
            refine,
            review
        ),

        (
            review,

            {
                "approved": finalize,

                "retry": refine,

                "exhausted": report_failure
            }
        )
    ]
)
