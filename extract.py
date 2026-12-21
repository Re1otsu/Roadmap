from dotenv import load_dotenv
import anthropic
import json

load_dotenv()
client = anthropic.Anthropic()

report = "Смена прошла спокойно."

incident = {
    "type": "object",
    "properties": {
        "machine": {"type": "string"},
        "problem": {"type": "string"},
        "downtime_minutes": {"anyOf": [{"type": "integer"}, {"type": "null"}],
                             "description": "null, если время простоя не указано"},
        "action": {"type": "string"},
    },
    "required": ["machine", "problem", "downtime_minutes", "action"],
    "additionalProperties": False,
}

schema = {
    "type": "object",
    "properties": {"incidents": {"type": "array", "items": incident}},
    "required": ["incidents"],
    "additionalProperties": False,
}

resp = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    output_config={"format": {"type": "json_schema", "schema": schema}},
    messages=[{"role": "user", "content":
        "Извлеки все поломки из сообщения.\n<message>\n" + report + "\n</message>"}])

text = "".join(b.text for b in resp.content if b.type == "text")
data = json.loads(text)
if not data["incidents"]:
    print("Поломок не найдено")

for item in data["incidents"]:
    if item["downtime_minutes"] is None:
        print(item["machine"], item["problem"], "- время простоя не указано" , "-", item["action"])
    else:
        print(item["machine"], item["problem"], "-", item["downtime_minutes"], "мин", "-", item["action"])