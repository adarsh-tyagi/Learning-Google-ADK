from hr_assistant.security import PRINCIPALS

from hr_assistant.leave_service import (
    leave_service
)


def main():

    principal = PRINCIPALS["hr_admin"]

    request_id = input(
        "Leave request ID: "
    ).strip()

    decision = input(
        "Approve or reject? "
    ).strip().casefold()

    if decision not in {
        "approve",
        "reject"
    }:

        print("Invalid decision")

        return

    result = leave_service.decide_request(

        principal=principal,

        request_id=request_id,

        approve=decision == "approve"
    )

    print(result)


if __name__ == "__main__":
    main()