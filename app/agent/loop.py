import anthropic

from app.core.config import settings
from app.agent.system_prompt import SYSTEM_PROMPT
from app.agent.history import get_history, save_message
from app.tools.definitions import TOOL_DEFINITIONS
from app.tools.executor import execute_tool

client = anthropic.AsyncAnthropic(api_key=settings.anthropic_api_key)


async def run_agent(user_message: str) -> str:
    await save_message("user", user_message)
    messages = await get_history()

    while True:
        response = await client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            messages=messages,
            tools=TOOL_DEFINITIONS,
        )

        if response.stop_reason == "end_turn":
            text = next(b.text for b in response.content if b.type == "text")
            await save_message("assistant", text)
            return text

        elif response.stop_reason == "tool_use":
            tool_uses = [b for b in response.content if b.type == "tool_use"]
            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for tool_use in tool_uses:
                result = await execute_tool(tool_use.name, tool_use.input)
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": tool_use.id,
                        "content": str(result),
                    }
                )

            messages.append({"role": "user", "content": tool_results})
