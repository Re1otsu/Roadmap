from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

with client.messages.stream(
    model="claude-haiku-5-5",
    max_tokens=4000,
    messages=[{"role": "user", "content": "Расскажи подробно, как работает конвейер на заводе."}],
) as stream:
    for chunk in stream.text_stream:
        print(chunk, end="", flush=True)
    resp = stream.get_final_message()

print()
print(resp.stop_reason, resp.usage.output_tokens)