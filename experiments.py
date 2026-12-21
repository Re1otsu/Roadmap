from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

def ask(prompt, **kw):
    r = client.messages.create(
        model=MODEL, max_tokens=kw.pop("max_tokens", 200),
        messages=[{"role": "user", "content": prompt}], **kw)
    text = "".join(b.text for b in r.content if b.type == "text")
    return text, r.usage

# 1. Русский против английского: сравните input_tokens
for p in ["What is a token in an LLM? Answer briefly.",
          "Что такое токен в LLM? Ответь кратко."]:
    _, u = ask(p)
    print(f"{u.input_tokens:>4} токенов на вход | {p}")

# 2. Вариативность: одни и те же вопросы 3 раза (temperature задать нельзя)
for label, prompt in [("открытый вопрос", "Придумай название для кофейни. Только название."),
                      ("жёсткий формат", "Столица Франции? Ответь одним словом.")]:
    print(f"\n--- {label} ---")
    for _ in range(3):
        text, _ = ask(prompt, max_tokens=30)
        print(text)

# 3. Модель не помнит: два отдельных вызова
print("\n--- память ---")
print(ask("Меня зовут Алекс. Запомни это.")[0])
print(ask("Как меня зовут?")[0])