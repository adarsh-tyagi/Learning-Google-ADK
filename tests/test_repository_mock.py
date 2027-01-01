from unittest.mock import AsyncMock

import pytest


async def retrieve_profile(repository, employee_id):

    employee = await repository.get_by_id(
        employee_id
    )

    if employee is None:

        return {
            "status": "not_found"
        }

    return {
        "status": "success",
        "name": employee["name"],
    }


@pytest.mark.asyncio
async def test_profile_lookup():

    repository = AsyncMock()

    repository.get_by_id.return_value = {
        "employee_id": "101",
        "name": "Rahul",
    }

    result = await retrieve_profile(
        repository,
        "101",
    )

    assert result == {
        "status": "success",
        "name": "Rahul",
    }

    repository.get_by_id.assert_awaited_once_with(
        "101"
    )