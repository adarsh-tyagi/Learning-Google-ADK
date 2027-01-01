import asyncio

from evaluation.judge import evaluate_response


async def main():

    result = await evaluate_response(

        question=(
            "How many annual leave days "
            "do employees receive?"
        ),

        reference="Employees receive 20 days.",

        answer="Employees receive 30 days.",
    )

    print(
        result.model_dump_json(indent=2)
    )


if __name__ == "__main__":
    asyncio.run(main())