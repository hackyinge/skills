import pandas as pd
import json
import os

def jsonl_to_csv(input_file, output_file):
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found.")
        return

    data = []
    print(f"[*] Reading {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                data.append(json.loads(line))
            except:
                continue
    
    df = pd.DataFrame(data)
    
    # --- 数据清洗 ---
    # 1. 去重
    before_count = len(df)
    df.drop_duplicates(subset=['id'], keep='first', inplace=True)
    print(f"[*] Removed {before_count - len(df)} duplicate entries.")
    
    # 2. 排序（按星数降序）
    if 'stars' in df.columns:
        df['stars'] = pd.to_numeric(df['stars'], errors='coerce').fillna(0)
        df.sort_values(by='stars', ascending=False, inplace=True)
    
    # 3. 提取关键字段
    cols = ['name', 'stars', 'author', 'description', 'githubUrl', 'marketplaceUrl']
    cols = [c for c in cols if c in df.columns]
    df = df[cols]

    # 保存为 CSV
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"[√] Processed data saved to {output_file}")
    print(f"[*] Final count: {len(df)} skills.")

if __name__ == "__main__":
    jsonl_to_csv("/Users/mac/.shared/skillsmp/skills_data.jsonl", "/Users/mac/.shared/skillsmp/skills_final.csv")
