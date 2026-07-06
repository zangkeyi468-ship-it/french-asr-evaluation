"""
环节3：文本归一化 + WER/CER 计算
读取 data/references.json 和 output/transcripts.json，归一化后计算逐条及分层(短/中/长句)WER/CER
输出：output/wer_report.csv（逐条明细）+ 控制台打印分层汇总
"""

import sys
import io
import json
import re
import csv
import jiwer

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

REFERENCES_FILE = "data/references.json"
TRANSCRIPTS_FILE = "output/transcripts.json"
REPORT_FILE = "output/wer_report.csv"

TIERS = {}
for i in range(1, 11):
    TIERS[f"clip_{i:02d}.wav"] = "short"
for i in range(11, 21):
    TIERS[f"clip_{i:02d}.wav"] = "medium"
for i in range(21, 31):
    TIERS[f"clip_{i:02d}.wav"] = "long"


def normalize(text: str) -> str:
    text = text.lower()
    text = text.replace("’", "'").replace("‘", "'")  # 弯引号 -> 直引号
    text = text.replace("«", "").replace("»", "")     # « »
    text = re.sub(r'[.,;:!?"()\[\]“”]', "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


with open(REFERENCES_FILE, "r", encoding="utf-8") as f:
    references = json.load(f)
with open(TRANSCRIPTS_FILE, "r", encoding="utf-8") as f:
    transcripts = json.load(f)

rows = []
for name in sorted(references.keys(), key=lambda x: int(x.split("_")[1].split(".")[0])):
    if name not in transcripts:
        continue
    ref_norm = normalize(references[name])
    hyp_norm = normalize(transcripts[name])
    wer = jiwer.wer(ref_norm, hyp_norm)
    cer = jiwer.cer(ref_norm, hyp_norm)
    rows.append({
        "clip": name,
        "tier": TIERS.get(name, "?"),
        "wer": round(wer, 4),
        "cer": round(cer, 4),
        "ref_norm": ref_norm,
        "hyp_norm": hyp_norm,
    })

# 写 CSV
with open(REPORT_FILE, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=["clip", "tier", "wer", "cer", "ref_norm", "hyp_norm"])
    writer.writeheader()
    writer.writerows(rows)

# 控制台汇总：整体 + 分层（corpus-level，按词数/字符数加权，而非逐条平均）
def corpus_summary(subset):
    refs = [r["ref_norm"] for r in subset]
    hyps = [r["hyp_norm"] for r in subset]
    return jiwer.wer(refs, hyps), jiwer.cer(refs, hyps)

print(f"{'分层':8s} {'条数':4s} {'WER':>8s} {'CER':>8s}")
print("-" * 34)
overall_wer, overall_cer = corpus_summary(rows)
print(f"{'整体':8s} {len(rows):4d} {overall_wer:8.4f} {overall_cer:8.4f}")
for tier in ["short", "medium", "long"]:
    subset = [r for r in rows if r["tier"] == tier]
    w, c = corpus_summary(subset)
    print(f"{tier:8s} {len(subset):4d} {w:8.4f} {c:8.4f}")

print(f"\n逐条明细已保存到 {REPORT_FILE}")
