"""
用 Whisper 转写 data/audio/ 下的音频，输出到 output/transcripts.json
用法: python transcribe.py [起始编号] [结束编号] [模型档位]
默认转写全部30条，模型 small
"""

import sys
import io
import os
import json
import time
import whisper

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

AUDIO_DIR = "data/audio"
REFERENCES_FILE = "data/references.json"
OUTPUT_FILE = "output/transcripts.json"

start = int(sys.argv[1]) if len(sys.argv) > 1 else 1
end = int(sys.argv[2]) if len(sys.argv) > 2 else 30
model_size = sys.argv[3] if len(sys.argv) > 3 else "small"

with open(REFERENCES_FILE, "r", encoding="utf-8") as f:
    references = json.load(f)

os.makedirs("output", exist_ok=True)
if os.path.exists(OUTPUT_FILE):
    with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
        results = json.load(f)
else:
    results = {}

print(f"加载 Whisper 模型: {model_size} ...")
t0 = time.time()
model = whisper.load_model(model_size)
print(f"模型加载完成，耗时 {time.time() - t0:.1f}s\n")

clip_names = [f"clip_{i:02d}.wav" for i in range(start, end + 1)]

for name in clip_names:
    path = os.path.join(AUDIO_DIR, name)
    if not os.path.exists(path):
        print(f"  跳过 {name}（文件不存在）")
        continue

    t0 = time.time()
    result = model.transcribe(path, language="fr")
    elapsed = time.time() - t0
    hyp = result["text"].strip()
    ref = references.get(name, "")

    results[name] = hyp
    print(f"[{name}] ({elapsed:.1f}s)")
    print(f"  REF: {ref}")
    print(f"  HYP: {hyp}\n")

with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"完成！结果已保存到 {OUTPUT_FILE}")
