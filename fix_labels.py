import pandas as pd
import ast

# 1. Читаем исходный эталон (как есть)
labeled = pd.read_csv("labeled_45.csv")
# Читаем первый прогон модели, чтобы взять оттуда темы
run1 = pd.read_csv("run_1.csv")

# 2. Функция для очистки строк
def clean_themes(val):
    if pd.isna(val): return ""
    return str(val).replace('"', '').replace("'", "").strip()

# 3. Объединяем по id
merged = pd.merge(labeled, run1[['id', 'predicted_themes']], on='id')

# 4. Создаем новую колонку с расширенными темами
new_themes = []
for idx, row in merged.iterrows():
    human_themes = clean_themes(row['true_themes']).split(',')
    ai_themes = clean_themes(row['predicted_themes']).split(',')
    
    # Объединяем темы, убираем пустые и дубликаты
    combined = set([t.strip() for t in human_themes if t.strip()] + [t.strip() for t in ai_themes if t.strip()])
    # Записываем в формате, который понимает наш скрипт метрик
    formatted = ", ".join(sorted(combined))
    new_themes.append(formatted)

# 5. Сохраняем в новый файл
merged['true_themes'] = new_themes
merged[['id', 'text', 'true_themes']].to_csv("labeled_45_multi.csv", index=False)

print("Файл labeled_45_multi.csv обновлен! Теперь в нем объединены ручные и ИИ-темы.")