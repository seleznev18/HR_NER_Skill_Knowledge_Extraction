---

# 🧠 Распознавание навыков и знаний в текстах вакансий (HR NER Skill & Knowledge Extraction)

Репозиторий содержит код, данные и блокноты, использованные в исследовании
**«Распознавание навыков и знаний в текстах вакансий с использованием доменной адаптации трансформеров и аугментации данных»**.

Проект посвящён задаче **извлечения сущностей типов `Skill` и `Knowledge` из русскоязычных текстов вакансий**.
Решение основано на трансформерных моделях `ruBERT-tiny2` и `ruRoBERTa-large`, с применением **доменной адаптации (MLM)** и **аугментации данных**.

---

## 📁 Структура репозитория

```
HR_NER_Skill_Knowledge_Extraction/
│
├── Data_markup/              # Скрипты и файлы для ручной разметки (doccano)
│
├── golden_jobs/              # Размеченные вакансии: оригинальные и аугментированные (JSONL)
│
├── jobs_clean_text/          # Очищенные тексты вакансий (.csv и .jsonl)
│
├── jobs_urls_export/         # Экспортированные ссылки на вакансии (CSV)
│
├── Notebooks/                # Все Jupyter Notebook блокноты проекта
│   ├── Data_augmentation.ipynb
│   ├── ExtractCleanText.ipynb
│   ├── ruBERT_tiny2_ner_finetune.ipynb
│   ├── ruBERT_tiny2_ner_finetune_augmented.ipynb
│   ├── ruRoBERTa_large_ner_finetune.ipynb
│   ├── ruRoBERTa_large_ner_finetune_augmented.ipynb
│   ├── ruBERT_base_cased_ner_test.ipynb
│   └── URLsParser.ipynb
|
└── README.md
```

---

## 📘 Описание данных

Для экспериментов использовались тексты вакансий с платформ **hh.ru** и **habr.career**:

| Источник    | Кол-во | Тематика                  |
| ----------- | ------ | ------------------------- |
| hh.ru       | 5000   | 2500 IT, 2500 blue collar |
| habr.career | 5000   | IT-вакансии               |

После очистки и фильтрации — **9329 текстов вакансий**, сохранены в `jobs_clean.jsonl`
в формате:

```json
{"id": 12312312, "text": "Приглашаем в команду разработки…"}
```

Разметка выполнялась вручную в **doccano**, в соответствии с гайдлайнами из *Appendix B SkillSpan*
(например, `[самостоятельным|Skill]`, `[Python|Knowledge]` и др.).

Итог:

* Размечено вручную: **250 вакансий**
* После аугментации: **500 вакансий**

---

## 🔁 Аугментация данных

Для каждого размеченного примера создавалось 2–5 искусственных версий с сохранением контекста.
Использовались операции:

* замена сущности на другую из того же домена (например, IT),
* добавление/удаление сущностей,
* перестановки внутри текста,
* изменение значений зарплаты или названия компании.

Пример формата данных:

```json
{
  "id": 201,
  "text": "Приглашаем в команду разработки…",
  "meta": {"augmented_from": "124830462", "source": "hh_blue"},
  "label": [[397, 423, "Skill"], [425, 481, "Skill"]],
  "Comments": []
}
```

Подробнее процесс описан в блокноте `Data_augmentation.ipynb`.

---

## ⚙️ Описание блокнотов

| Блокнот                                 | Назначение                                                                                                   |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------ |
| **Data_augmentation.ipynb**             | Генерация новых примеров с заменами и добавлениями сущностей на основе доменных пулов (`Skill`, `Knowledge`) |
| **ExtractCleanText.ipynb**              | Сборка и очистка текстов вакансий с сайтов                                                                   |
| **ruBERT_tiny2_ner_finetune*.ipynb**    | Обучение `ruBERT-tiny2` для NER на исходных и аугментированных данных                                        |
| **ruRoBERTa_large_ner_finetune*.ipynb** | Обучение `ruRoBERTa-large` для NER на исходных и аугментированных данных                                     |
| **ruBERT_base_cased_ner_test.ipynb**    | Воспроизведение метода из [arXiv:2407.19816](https://arxiv.org/abs/2407.19816) (без MLM, с заморозкой слоёв) |
| **URLsParser.ipynb**                    | Сбор ссылок на вакансии (hh.ru, habr.career)                                                                 |
| **Data_markup/**                        | Настройка и экспорт данных из doccano                                                                        |

---

## 🧠 Использованные модели (HuggingFace)

Все дообученные модели опубликованы на HuggingFace:

| Модель                          | Ссылка                                                                                                                 | Описание                                       |
| ------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| `ruBERT-tiny2-NER-augmented`    | [🔗 seleznevchamp1/rubert-tiny2-NER-augmented](https://huggingface.co/seleznevchamp1/rubert-tiny2-NER-augmented)       | ruBERT-tiny2, дообучена с аугментацией         |
| `ruBERT-tiny2-NER-no_aug`       | [🔗 seleznevchamp1/rubert-tiny2-NER-no_aug](https://huggingface.co/seleznevchamp1/rubert-tiny2-NER-no_aug)             | ruBERT-tiny2, без аугментации                  |
| `ruRoBERTa-large-NER-augmented` | [🔗 seleznevchamp1/ruroberta-large-NER-augmented](https://huggingface.co/seleznevchamp1/ruroberta-large-NER-augmented) | ruRoBERTa-large, с аугментацией                |
| `ruRoBERTa-large-NER-no_aug`    | [🔗 seleznevchamp1/ruroberta-large-NER-no_aug](https://huggingface.co/seleznevchamp1/ruroberta-large-NER-no_aug)       | ruRoBERTa-large, без аугментации               |
| `ruBERT-base-cased-NER-Matkin`  | [🔗 seleznevchamp1/rubert-base-cased-NER-Matkin](https://huggingface.co/seleznevchamp1/rubert-base-cased-NER-Matkin)   | Модель из работы Matkin et al., 2024 (без MLM) |

---

## 🧩 Формат данных NER

После предобработки данные переводятся в BIO-разметку:

```
['O', 'B-Knowledge', 'I-Knowledge', 'B-Skill', 'I-Skill']
```

Токены выравниваются с метками через `offset_mapping`.
Специальные токены исключаются из расчёта метрик (`-100`).

---

## 🚀 Пример инференса модели

Ниже приведён пример, как запустить распознавание сущностей типов **Skill** и **Knowledge** на тексте вакансии.
Для примера можно использовать любую опубликованную модель с [HuggingFace](https://huggingface.co/seleznevchamp1) —
например:
`seleznevchamp1/ruroberta-large-NER-augmented` или `seleznevchamp1/rubert-tiny2-NER-no_aug`.

```python
# === INFERENCE FOR SKILL & KNOWLEDGE NER ===
!pip install -q transformers datasets seqeval

from transformers import AutoTokenizer, AutoModelForTokenClassification, pipeline

# Укажите путь к модели (локально или с HuggingFace)
model_path = "seleznevchamp1/ruroberta-large-NER-augmented"

# Загрузка токенизатора и модели
tokenizer = AutoTokenizer.from_pretrained(model_path)
model = AutoModelForTokenClassification.from_pretrained(model_path)

# Создание пайплайна NER
ner_pipeline = pipeline(
    "ner",
    model=model,
    tokenizer=tokenizer,
    aggregation_strategy="simple"
)

# Пример текста вакансии
job_text = """
IOS-разработчик Привет! Мы "Smorodina" — команда профессиональной мобильной разработки.
Сейчас мы в поисках iOS-разработчика, который усилит нашу команду.
Чем предстоит заниматься: разработка нового функционала, участие в code review, работа в SCRUM-команде.
Что мы ждем от кандидата: уверенное владение Swift, UIKit, XCTest, Clean Architecture, SOLID.
"""

# Предсказание сущностей
entities = ner_pipeline(job_text)

# Фильтрация только Skill / Knowledge
filtered_entities = [e for e in entities if e['entity_group'] in ['Skill', 'Knowledge']]

print("Найденные сущности:")
for e in filtered_entities:
    print(f"{e['entity_group']}: {e['word']} (позиции {e['start']}–{e['end']})")

# Визуализация разметки в тексте
highlighted_text = job_text
for e in sorted(filtered_entities, key=lambda x: x['start'], reverse=True):
    highlighted_text = (
        highlighted_text[:e['start']] +
        f"[{e['word']}|{e['entity_group']}]" +
        highlighted_text[e['end']:]
    )

print("\nТекст с подсветкой сущностей:")
print(highlighted_text)
```
---

## 📊 Результаты

| Модель                     | Precision | Recall   | F1-score |
| -------------------------- | --------- | -------- | -------- |
| ruBERT-tiny2               | 0.35      | 0.41     | 0.38     |
| ruBERT-tiny2 (aug)         | 0.48      | 0.58     | 0.52     |
| ruRoBERTa-large            | 0.59      | 0.68     | 0.63     |
| **ruRoBERTa-large (aug)**  | **0.64**  | **0.74** | **0.69** |
| ruBERT-base-cased (Matkin) | 0.63      | 0.71     | 0.67     |
| Gigachat (few-shot)        | 0.60      | 0.50     | 0.55     |

📈 *График сравнения метрик представлен в статье (Рис. 1).*

---

## 📚 Цитирование

Если вы используете этот репозиторий или модели, пожалуйста, укажите ссылку на статью:

> Селезнев И., *Распознавание навыков и знаний в текстах вакансий с использованием доменной адаптации трансформеров и аугментации данных*, 2025.

---

## ⚖️ Лицензия

Этот проект распространяется под лицензией **MIT License**.
Данные вакансий собраны только в исследовательских целях и не предназначены для коммерческого использования.

---

