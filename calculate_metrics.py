import pandas as pd
from sklearn.metrics import cohen_kappa_score, f1_score
from sklearn.preprocessing import MultiLabelBinarizer
import ast

def parse_themes(text):
    if pd.isna(text):
        return []
    text = str(text).replace('"', '').replace("'", "").replace("[", "").replace("]", "")
    return [t.strip() for t in text.split(',') if t.strip()]

print("Загружаем данные...")
labeled = pd.read_csv("labeled_45_multi.csv")
labeled['true_list'] = labeled['true_themes'].apply(parse_themes)

print("\n=== 1. ОЦЕНКА ТОЧНОСТИ (F1-score) ===")
for run_num in range(1, 4):
    run_df = pd.read_csv(f"run_{run_num}.csv")
    run_df['pred_list'] = run_df['predicted_themes'].apply(parse_themes)
    
    merged = pd.merge(labeled, run_df, on='id', how='inner')
    
    mlb = MultiLabelBinarizer()
    mlb.fit(merged['true_list'].tolist() + merged['pred_list'].tolist())
    
    y_true = mlb.transform(merged['true_list'])
    y_pred = mlb.transform(merged['pred_list'])
    
    f1_macro = f1_score(y_true, y_pred, average='macro', zero_division=0)
    f1_micro = f1_score(y_true, y_pred, average='micro', zero_division=0)
    
    print(f"Прогон {run_num}:")
    print(f"  F1-macro: {f1_macro:.2f}")
    print(f"  F1-micro: {f1_micro:.2f}")

print("\n=== 2. ОЦЕНКА СТАБИЛЬНОСТИ (Cohen's Kappa) ===")
runs = []
for i in range(1, 4):
    df = pd.read_csv(f"run_{i}.csv")
    df['pred_list'] = df['predicted_themes'].apply(parse_themes)
    runs.append(df)

for i in range(3):
    for j in range(i+1, 3):
        merged = pd.merge(runs[i], runs[j], on='id', suffixes=('_i', '_j'))
        kappa = cohen_kappa_score(merged['pred_list_i'].astype(str), merged['pred_list_j'].astype(str))
        print(f"Согласие между Прогоном {i+1} и Прогоном {j+1}: Kappa = {kappa:.4f}")

print("\nГотово! Скопируйте эти цифры для отчета.")