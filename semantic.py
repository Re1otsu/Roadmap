from fastembed import TextEmbedding
import numpy as np

model = TextEmbedding("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

chunks = [
    "Перегрев шпинделя: остановите станок, проверьте охлаждающую жидкость и фильтр.",
    "Сильная вибрация: проверьте крепление заготовки и износ подшипников.",
    "Замена масла в гидросистеме проводится каждые 2000 часов работы.",
    "После смены очистите стол станка от стружки.",
]
vectors = list(model.embed(chunks))

def search(query):
    q = list(model.embed([query]))[0]
    print("\nЗапрос:", query)
    for chunk, v in zip(chunks, vectors):
        score = np.dot(q, v) / (np.linalg.norm(q) * np.linalg.norm(v))
        print(round(float(score), 2), "|", chunk)

search("шпиндель горячий, что делать?")
search("станок трясётся")