"""
从 FLEURS 法语数据集采样 30 条音频，按句子长度分层以保证多样性。
音频 -> data/audio/，参考文本 -> data/references.json
"""

import sys
import io
import json
import os
import pandas as pd
import pyarrow.parquet as pq
import soundfile as sf
from huggingface_hub import hf_hub_download

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

NUM_CLIPS = 30
OUTPUT_DIR = "data/audio"
REFERENCES_FILE = "data/references.json"

os.makedirs(OUTPUT_DIR, exist_ok=True)

print("下载 FLEURS 法语 Parquet 文件...")
parquet_path = hf_hub_download(
    repo_id="google/fleurs",
    filename="parquet-data/fr_fr/test-00000-of-00001.parquet",
    repo_type="dataset",
)

table = pq.read_table(parquet_path)
df = table.to_pandas()
print(f"数据集共 {len(df)} 条\n")

# 按参考文本长度排序后三等分，每段各取 10 条，保证短/中/长句的多样性
df["text"] = df["transcription"].fillna(df.get("raw_transcription", ""))
df_sorted = df.assign(text_len=df["text"].str.len()).sort_values("text_len").reset_index(drop=True)

n = len(df_sorted)
thirds = [
    (df_sorted.iloc[:n//3].sample(10, random_state=42),         "short"),
    (df_sorted.iloc[n//3: 2*n//3].sample(10, random_state=42),  "medium"),
    (df_sorted.iloc[2*n//3:].sample(10, random_state=42),       "long"),
]

selected = pd.concat(
    [subset.assign(tier=tier) for subset, tier in thirds],
    ignore_index=True,
)

print(f"分层采样完成：短句 10 条 / 中句 10 条 / 长句 10 条\n")

references = {}
for i, row in selected.iterrows():
    filename = f"clip_{i + 1:02d}.wav"
    filepath = os.path.join(OUTPUT_DIR, filename)

    audio_field = row["audio"]
    audio_bytes = audio_field["bytes"] if isinstance(audio_field, dict) else audio_field
    audio_array, sample_rate = sf.read(io.BytesIO(audio_bytes))
    sf.write(filepath, audio_array, sample_rate)

    text = row["text"]
    references[filename] = text
    print(f"  [{i + 1:02d}/30] [{row['tier']:6s}] {filename}  ->  {text[:65]}")

with open(REFERENCES_FILE, "w", encoding="utf-8") as f:
    json.dump(references, f, ensure_ascii=False, indent=2)

print(f"\n完成！30 条音频在 {OUTPUT_DIR}/，参考文本在 {REFERENCES_FILE}")
