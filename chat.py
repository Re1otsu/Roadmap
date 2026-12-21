from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"

# Вся "память" чата — это обычный список. API ничего не хранит,
# поэтому на каждом шаге мы отправляем ВСЮ историю заново.
history = []

# System prompt — отдельный параметр, а не сообщение в history.
# Задаёт роль, стиль и правила на весь диалог. Попробуйте менять его и сравнивать ответы.
SYSTEM = (
    "Ты — наставник по AI-инженерии для начинающих. "
    "Отвечай по-русски, коротко (до 4 предложений), с одним простым примером. "
    "Если вопрос не про программирование или AI, вежливо верни разговор к теме."
)

print("Чат с моделью. Команды: 'выход' — завершить, 'сброс' — очистить историю.\n")

while True:
    user_input = input("Вы: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ("выход", "exit", "quit"):
        break
    if user_input.lower() == "сброс":
        history.clear()
        print("[история очищена]\n")
        continue

    history.append({"role": "user", "content": user_input})

    # Streaming: текст приходит кусочками и сразу печатается, не дожидаясь конца ответа
    print("Модель: ", end="", flush=True)
    with client.messages.stream(
            model=MODEL, max_tokens=500, system=SYSTEM, messages=history) as stream:
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
        r = stream.get_final_message()  # полный ответ + usage, как в обычном вызове
    text = "".join(b.text for b in r.content if b.type == "text")

    # Ответ модели тоже кладём в историю, иначе она "забудет", что говорила
    history.append({"role": "assistant", "content": text})

    print(f"\n[сообщений в истории: {len(history)} | input_tokens: {r.usage.input_tokens}]\n")
