from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

resp = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=300,
    messages=[{"role": "user", "content": "Объясни, что такое токен в LLM, в 3 предложениях."}],
)
print(resp.content[0].text)
print(resp.usage)