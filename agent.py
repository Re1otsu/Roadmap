from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

MACHINES = {"3": "стоит, перегрев", "5": "работает, сильная вибрация", "7": "работает нормально"}

def get_machine_status(machine):
    return MACHINES.get(machine, "станок не найден")

tools = [{
    "name": "get_machine_status",
    "description": "Возвращает текущее состояние станка по его номеру.",
    "input_schema": {
        "type": "object",
        "properties": {"machine": {"type": "string", "description": "Номер станка, только цифры"}},
        "required": ["machine"],
    },
},
{
    "name": "turn_off_machine",
    "description": "Останавливает станок. Вызывай только когда пользователь прямо просит остановить.",
    "input_schema": {
        "type": "object",
        "properties": {"machine": {"type": "string", "description": "Номер станка, только цифры"}},
        "required": ["machine"]
    }
}]

def turn_off_machine(machine):
    if machine not in MACHINES:
        return "Станок не найден"
    else:
        MACHINES[machine] = "остановлен"
        return MACHINES[machine]

messages = [{"role": "user", "content": "Проверь станок 5 и останови его, если есть проблема."}]

while True:
    resp = client.messages.create(
        model="claude-haiku-5-5", max_tokens=1000, tools=tools, messages=messages)
    messages.append({"role": "assistant", "content": resp.content})

    if resp.stop_reason != "tool_use":
        break

    results = []
    for block in resp.content:
        if block.type == "tool_use":
            machine = block.input["machine"]
            if block.name == "turn_off_machine":
                answer = input(f"Остановить станок {machine}? (да/нет): ")
                if answer == "да":
                    result = turn_off_machine(machine)
                else:
                    result = "Человек отклонил остановку, станок продолжает работать"
            else:
                result = get_machine_status(machine)
            print("Вызов:", block.name, machine, "->", result)
            results.append({"type": "tool_result", "tool_use_id": block.id, "content": result})
    messages.append({"role": "user", "content": results})

print("".join(b.text for b in resp.content if b.type == "text"))