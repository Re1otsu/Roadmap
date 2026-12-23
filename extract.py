from dotenv import load_dotenv
import anthropic
from pydantic import BaseModel

load_dotenv()
client = anthropic.Anthropic()

class Person(BaseModel):
    name: str
    city: str
    job: str

TEXT = "Меня зовут Бека, работаю ML-инженером"

resp = client.messages.parse(
    model="claude-haiku-5-5",
    max_tokens=500,
    messages=[{"role": "user", "content": "Извлеки данные о человеке:\n" + TEXT}],
    output_format=Person,
)

print(resp.stop_reason)
person = resp.parsed_output
print(person)
print(person.city)