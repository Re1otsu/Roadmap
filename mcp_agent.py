import asyncio
import sys
from dotenv import load_dotenv
import anthropic
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

load_dotenv()
client = anthropic.Anthropic()

async def main():
    params = StdioServerParameters(command=sys.executable, args=["server.py"])
    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.list_tools()
            tools = [{"name": t.name, "description": t.description,
                      "input_schema": t.inputSchema} for t in result.tools]

            messages = [{"role": "user", "content":
                "Что со станком 3 и сколько он простоял за последние 7 дней?"}]

            while True:
                resp = client.messages.create(
                    model="claude-haiku-5-5", max_tokens=1000,
                    tools=tools, messages=messages)
                messages.append({"role": "assistant", "content": resp.content})
                if resp.stop_reason != "tool_use":
                    break

                results = []
                for block in resp.content:
                    if block.type == "tool_use":
                        if block.name == "turn_off_machine" and input("Остановить? (да/нет): ") != "да":
                            text = "Человек отклонил остановку"
                        else:
                            answer = await session.call_tool(block.name, block.input)
                            text = answer.content[0].text
                        answer = await session.call_tool(block.name, block.input)
                        print("Вызов:", block.name, block.input, "->", text)
                        results.append({"type": "tool_result",
                                        "tool_use_id": block.id, "content": text})
                messages.append({"role": "user", "content": results})

            print("".join(b.text for b in resp.content if b.type == "text"))

asyncio.run(main())