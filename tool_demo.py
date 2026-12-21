from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

tools = [{
    "name": "get_today",
    "description": "Возвращает сегодняшнюю дату. Вызывай, когда нужно знать, какое сегодня число.",
    "input_schema": {"type": "object", "properties": {}},
}]

resp = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    tools=tools,
    messages=[{"role": "user", "content": "Какое сегодня число?"}],
)

print(resp.stop_reason)
print(resp.content)


from datetime import date

def get_today():
    return date.today().isoformat()

# берём из ответа блок с заявкой
call = next(b for b in resp.content if b.type == "tool_use")
result = get_today()
print("Функция вернула:", result)

messages = [
    {"role": "user", "content": "Какое сегодня число?"},
    {"role": "assistant", "content": resp.content},          # заявка модели
    {"role": "user", "content": [
        {"type": "tool_result", "tool_use_id": call.id, "content": result}  # наш ответ на неё
    ]},
]

final = client.messages.create(
    model="claude-haiku-5-5", max_tokens=1000, tools=tools, messages=messages)

print(final.stop_reason)
print("".join(b.text for b in final.content if b.type == "text"))