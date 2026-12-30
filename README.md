# ДЗ 11. Гібридний пошук, реранкер і оцінка RAG

RAG для бази знань вигаданого видавництва «Зоряний лист». Порівнюються чотири варіанти пошуку, а відповіді перевіряє LLM-суддя. База Chroma (44 фрагменти) береться з ДЗ 10.

## Результати

| Варіант | Hit Rate@3 | MRR |
|---|---|---|
| Вектори | 0.88 | 0.88 |
| Слова (BM25) | 0.62 | 0.48 |
| Гібрид (RRF) | 0.88 | 0.75 |
| Гібрид + реранкер | 1.00 | 1.00 |

Метрики пораховано на 8 питаннях із відповіддю. Висновки — у [report.md](report.md).

## Файли

| Файл | Що це |
|---|---|
| `test_set.json` | 10 тестових питань: 6 звичайних, 2 з точними позначеннями, 2 без відповіді в базі |
| `config.py` | моделі, підключення до бази з ДЗ 10, повторні спроби запитів |
| `retrievers.py` | пошук за змістом, BM25, злиття RRF, реранкер |
| `eval_utils.py` | підрахунок Hit Rate@3 і MRR |
| `step1_check.py` | перевірка підключення до бази |
| `step3_vector.py` – `step6_rerank.py` | оцінка чотирьох варіантів пошуку |
| `step7a_distances.py` | відстані для вибору порога |
| `step7_answer.py` | відповіді з джерелами та відмовами, результат в `answers.json` |
| `step8_judge.py` | LLM-суддя: достовірність відповідей |
| `report.md` | звіт |

## Запуск (Windows, PowerShell)

Потрібен Python 3.13 і ключ Gemini API. Папки `lesson10_DZ` і `lesson11_DZ` мають лежати поруч.

**1. Завантажити обидва уроки**

```powershell
git clone https://github.com/gromfrom1-sketch/lesson10_DZ.git
git clone https://github.com/gromfrom1-sketch/lesson11_DZ.git
```

**2. Створити базу в ДЗ 10**

```powershell
cd lesson10_DZ
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
copy .env.example .env                   # вписати свій GEMINI_API_KEY
.venv\Scripts\python index.py            # Записів у колекції: 44
```

**3. Запустити ДЗ 11**

Окремий `.env` тут не обов'язковий: без нього ключ береться з `lesson10_DZ`.

```powershell
cd ..\lesson11_DZ
py -3.13 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python step1_check.py      # Фрагментів у базі: 44
.venv\Scripts\python step3_vector.py
.venv\Scripts\python step4_keyword.py
.venv\Scripts\python step5_hybrid.py
.venv\Scripts\python step6_rerank.py
.venv\Scripts\python step7a_distances.py
.venv\Scripts\python step7_answer.py     # створює answers.json
.venv\Scripts\python step8_judge.py      # читає answers.json
```

## Можливі проблеми

- **Крок 6, 7 або 8 надовго зупиняється.** Спрацював ліміт безкоштовного тарифу Gemini, запит повториться сам.
- **`DLL load failed while importing chromadb_rust_bindings`.** Бракує Visual C++ Runtime: `winget install Microsoft.VCRedist.2015+.x64`.
