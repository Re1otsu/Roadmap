import numpy as np
from fastembed import TextEmbedding

embedder = TextEmbedding("sentence-transformers/paraphrase-multilingual-mpnet-base-v2")

chunks = [
    "Перегрев шпинделя: остановите станок, проверьте охлаждающую жидкость и фильтр.",
    "Станок трясётся, дрожит или гудит (сильная вибрация): проверьте крепление заготовки и износ подшипников.",
    "Замена масла в гидросистеме проводится каждые 2000 часов работы.",
    "После смены очистите стол станка от стружки.",
]
vectors = list(embedder.embed(chunks))

# вопрос и номер куска, который должен найтись (счёт с нуля)
tests = [
    ("шпиндель раскалился", 0),
    ("станок ходит ходуном", 1),
    ("когда менять масло", 2),
    ("как убраться после работы", 3),
]

passed = 0
for question, expected in tests:
    q = list(embedder.embed([question]))[0]
    scores = [np.dot(q, v) / (np.linalg.norm(q) * np.linalg.norm(v)) for v in vectors]
    best = sorted(range(len(chunks)), key=lambda i: scores[i], reverse=True)[:2]
    ok = expected in best
    passed += ok
    print("OK  " if ok else "FAIL", question, "->", best)

print(f"Пройдено {passed} из {len(tests)}")