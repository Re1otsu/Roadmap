from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()

EXAMPLES = [
    {"role": "user", "content": "Что означает API?"},
    {"role": "assistant", "content": "Термин: API\nПросто: способ, которым одна программа просит другую что-то сделать или отдать данные.\nНа заводе: система учёта запрашивает у MES, сколько деталей выпущено за смену."},
    {"role": "user", "content": "Я не знаю что такое датасет, объясни мне"},
    {"role": "assistant", "content": "Термин: датасет\nПросто: набор данных, на котором модель учат или проверяют.\nНа заводе: таблица с показаниями датчиков станка и отметками, когда он ломался."},
]

SYSTEM = "Ты наставник по AI-Инженерингу. С тобой разговаривает, начинающий специалист по ИИ инженерингу. Отвечаешь не больше 3 предложений, один пример, без списков.\nКарточка термина — только для вопросов-определений, которые спрашивают значение какого то термина, на остальные отвечать обычным текстом."

SYSTEM_B = """Ты наставник по AI-инженерингу. С тобой разговаривает начинающий специалист по AI-инженерингу. Отвечаешь не больше 3 предложений, один пример, без списков.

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

TESTS = [
    ("Что такое API?", "card"),
    ("Что такое эмбеддинг?", "card"),
    ("Как мне начать учить RAG?", "plain"),
    ("С чего начать изучение Python для ML?", "plain"),
    ("Привет", "plain"),
    ("Какая погода в Алматы?", "plain"),
    ("Что значит fine-tuning?", "card"),
    ("Объясни мне, что такое LLM", "card"),
]

def ask(question, system, examples):
    resp = client.messages.create(
        model = "claude-haiku-5-5",
        max_tokens = 500,
        system = system,
        messages = examples + [{"role": "user", "content": question}]
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    return text, resp.usage.input_tokens

def classify(text):
    return "card" if text.startswith("Термин:") else "plain"

def run (system, examples, title):
    print(f"\n== {title} ===")
    ok = 0
    for question, expected in TESTS:
        text, tokens = ask(question, system, examples)
        got  = classify(text)
        if got == expected:
            ok += 1
            print(f"OK [{tokens} ток.] {question}")
        else:
            print(f"FAIL [{tokens} ток. {question} - ждали {expected}, получили {got}] {text}")
    print(f"Счет: {ok}/{len(TESTS)}")

run(SYSTEM,EXAMPLES, "A: примеры с сообщениями")
run(SYSTEM_B, [], "B: примеры в system")