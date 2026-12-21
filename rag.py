from dotenv import load_dotenv
import anthropic
import numpy as np
from fastembed import TextEmbedding

load_dotenv()
client = anthropic.Anthropic()
embedder = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

chunks = [
    "Перегрев шпинделя: остановите станок, проверьте охлаждающую жидкость и фильтр.",
    "Станок трясётся, дрожит или гудит (сильная вибрация): проверьте крепление заготовки и износ подшипников.",
    "Замена масла в гидросистеме проводится каждые 2000 часов работы.",
    "После смены очистите стол станка от стружки.",
]
vectors = list(embedder.embed(chunks))

def search(query, k=2):
    q = list(embedder.embed([query]))[0]
    scores = [np.dot(q, v) / (np.linalg.norm(q) * np.linalg.norm(v)) for v in vectors]
    for s, c in zip(scores, chunks):
        print(round(float(s), 2), "|", c)
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:k]
    return [chunks[i] for i in best]

question = input("Вопрос: ")
found = search(question)
print("Найдено:", found)

resp = client.messages.create(
    model="claude-haiku-5-5",
    max_tokens=1000,
    system="Отвечай только по тексту из <docs>. Если ответа там нет, скажи: «В инструкции этого нет».",
    messages=[{"role": "user", "content":
        "<docs>\n" + "\n".join(found) + "\n</docs>\n\nВопрос: " + question}])

print("".join(b.text for b in resp.content if b.type == "text"))