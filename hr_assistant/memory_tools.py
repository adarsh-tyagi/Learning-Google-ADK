from google.adk.tools import ToolContext


async def recall_past_conversations(
    query: str,
    tool_context: ToolContext
) -> dict:
    """
    Search relevant information from the user's
    previously indexed conversations.
    """

    result = await tool_context.search_memory(query)

    memories = []

    for entry in result.memories[:5]:

        for part in entry.content.parts or []:

            if part.text:
                memories.append(part.text)

    return {
        "status": "success",
        "memories": memories
    }