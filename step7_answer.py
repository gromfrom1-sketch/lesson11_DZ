import json
from google.genai import types
from config import client, MODEL
from eval_utils import TESTS
from retrievers import vector_search, hybrid_search, rerank, TEXT_BY_ID

THRESHOLD = 0.38   # максимальна косинусна ВІДСТАНЬ, підібрано за кроком 7a (q08 = 0.368)
NO_ANSWER = "У базі знань немає відповіді на це питання."

SYSTEM = f"""Ти асистент, який відповідає ЛИШЕ на основі наданих фрагментів.
Правила:
1. Використовуй тільки інформацію з фрагментів. Не додавай знань ззовні.
2. Після кожного твердження вказуй джерело у квадратних дужках, наприклад [FAQ_dostavka#000].
3. Якщо у фрагментах немає відповіді, відповідай рівно: "{NO_ANSWER}"
4. Не вгадуй числа, дати та імена."""


def answer(question):
    # Запобіжник 1: поріг релевантності
    best_distance = vector_search(question, k=1)[0][1]
    if best_distance > THRESHOLD:
        return NO_ANSWER, []

    # Найкращий пошук з кроку 6
    top = rerank(question, hybrid_search(question, k=10), top=3)
    context = "\n\n".join(f"[{doc_id}] {TEXT_BY_ID[doc_id]}" for doc_id, _ in top)

    # Запобіжники 2 і 3: суворий промпт і цитати
    r = client.models.generate_content(
        model=MODEL,
        contents=f"Фрагменти:\n{context}\n\nПитання: {question}",
        config=types.GenerateContentConfig(system_instruction=SYSTEM, temperature=0),
    )
    return r.text.strip(), [doc_id for doc_id, _ in top]


results = []
for t in TESTS:
    text, used = answer(t["question"])
    print(f"\n{t['id']}: {t['question']}\nВикористано: {used}\nВідповідь: {text}")
    results.append({"id": t["id"], "question": t["question"], "answer": text, "used_ids": used})

json.dump(results, open("answers.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("\nЗбережено в answers.json")
