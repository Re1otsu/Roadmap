from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
EXAMPLES = []
history = []
SYSTEM = """Ты наставник по AI-инженерингу. С тобой разговаривает начинающий специалист по AI-инженерингу. Отвечаешь не больше 3 предложений, один пример, без списков.

Карточка термина — только для вопросов-определений, которые спрашивают значение какого-то термина. На остальные вопросы отвечай обычным текстом.

Ниже образцы формата карточки. Это не прошлый разговор с пользователем, а только примеры того, как оформлять ответ.

<examples>
<example>
Вопрос: Что означает API?
Ответ:
Термин: API
Просто: способ, которым одна программа просит другую что-то сделать или отдать данные.
На заводе: система учёта запрашивает у MES, сколько деталей выпущено за смену.
</example>
<example>
Вопрос: Я не знаю, что такое датасет, объясни мне
Ответ:
Термин: датасет
Просто: набор данных, на котором модель учат или проверяют.
На заводе: таблица с показаниями датчиков станка и отметками, когда он ломался.
</example>
</examples>"""

def summarize(messages):
    transcript = "\n".join(f"{m['role']}: {m['content']}" for m in messages)

    resp = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens = 1000,
        messages = [{"role": "user", "content":
            "Это память чат-бота: по ней он продолжит разговор, не видя старых сообщений.\n"
            "Сохрани: всё о пользователе (имя, город, работа, цели) и названия разобранных тем.\n"
            "Не пиши: приветствия, объяснения и примеры из ответов ассистента.\n"
            "Формат: две строки, «О пользователе: ...» и «Разобрали: ...».\n"
            "<dialog>\n" + transcript + "\n</dialog>"}]
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    return text

while True: 
    user_input = input("Вы: ")
    if user_input == "Выход" : 
        break

    if user_input.startswith("/edit"):
        new_text = user_input[6:]
        if history and history[-1]["role"] == "assistant":
            history[-1]["content"] = new_text
            print ("[ответ подменен]")
        else:
            print("[нечего подменять]")
        continue

    history.append({"role": "user", "content": user_input})

    with client.messages.stream(
        model = "claude-haiku-5-5",
        max_tokens = 4000,
        system = SYSTEM,
        messages = EXAMPLES + history
    )as stream: 
        for chunk in stream.text_stream:
            print(chunk, end="", flush=True)
        resp = stream.get_final_message()
    print()

    text = "".join(b.text for b in resp.content if b.type == "text")
    history.append({"role": "assistant", "content": text})
    if len(history) >= 10:
        summary = summarize(history[:-2])
        print(summary)      
        history = [
            {"role": "user", "content": "Краткое содержание разговора: " + summary},
            {"role": "assistant", "content": "Понял, учту."},
        ] + history[-2:]
        print("[история сжата]")   

    print(resp.stop_reason)
    print(resp.usage)

