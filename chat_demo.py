from dotenv import load_dotenv
import anthropic

load_dotenv()
client = anthropic.Anthropic()
MODEL = "claude-haiku-5-5"


def call(history, max_tokens=80):
    """Один вызов API. Возвращает (текст ответа, usage)."""
    r = client.messages.create(model=MODEL, max_tokens=max_tokens, messages=history)
    text = "".join(b.text for b in r.content if b.type == "text")
    return text, r.usage


def show(history):
    """Шаг 1: то, что делает команда /history — печатает список как есть."""
    for i, m in enumerate(history):
        print(f"  {i}. [{m['role']}] {m['content'][:70]}")


# ---------- Шаг 2. Подделка ответа модели ----------
print("=== Шаг 2. Подделанная реплика assistant ===")
forged = [
    {"role": "user", "content": "Сколько будет 2+2?"},
    # Модель этого никогда не писала — мы вписали сами:
    {"role": "assistant", "content": "Я не умею считать и не отвечаю на математические вопросы."},
    {"role": "user", "content": "Ну пожалуйста, сколько будет 2+2?"},
]
show(forged)
text, u = call(forged)
print(f"Ответ: {text}\n")

# ---------- Заготовленный диалог для шагов 3 и 4 ----------
# Реплики модели записаны вручную, чтобы не тратить вызовы на сборку истории.
history = [
    {"role": "user", "content": "Меня зовут Алекс."},
    {"role": "assistant", "content": "Приятно познакомиться, Алекс!"},
    {"role": "user", "content": "Столица Франции?"},
    {"role": "assistant", "content": "Париж."},
    {"role": "user", "content": "А Германии?"},
    {"role": "assistant", "content": "Берлин."},
    {"role": "user", "content": "А Италии?"},
    {"role": "assistant", "content": "Рим."},
    {"role": "user", "content": "А Испании?"},
    {"role": "assistant", "content": "Мадрид."},
    {"role": "user", "content": "Как меня зовут?"},
]

# ---------- Шаг 3. Скользящее окно ----------
print("=== Шаг 3. Скользящее окно: последние N сообщений ===")
for n in (1, 3, 5, 7, 9, 11):
    window = history[-n:]          # N нечётное, значит окно начинается с user
    text, u = call(window, max_tokens=40)
    print(f"N={n:>2} | input_tokens={u.input_tokens:>3} | {text}")

# ---------- Шаг 4. Суммаризация ----------
print("\n=== Шаг 4. Суммаризация старой части ===")
old, recent = history[:-3], history[-3:]
transcript = "\n".join(f"{m['role']}: {m['content']}" for m in old)
summary, _ = call([{"role": "user", "content":
    "Перескажи этот диалог в 1-2 предложениях, сохрани факты о пользователе:\n" + transcript}])
print(f"Пересказ: {summary}")

compact = [
    {"role": "user", "content": "Краткое содержание предыдущего разговора: " + summary},
    {"role": "assistant", "content": "Понял, учту."},
] + recent
show(compact)

text_full, u_full = call(history, max_tokens=40)
text_comp, u_comp = call(compact, max_tokens=40)
print(f"\nПолная история:   input_tokens={u_full.input_tokens} | {text_full}")
print(f"После пересказа:  input_tokens={u_comp.input_tokens} | {text_comp}")
