"""
环节4 辅助脚本：用 jiwer 逐条输出词级别对齐差异（substitute/insert/delete）
供人工做语言学错误分类标注用，输出 output/word_diffs.txt
"""
import sys
import io
import json
import csv
import jiwer

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

REPORT_FILE = "output/wer_report.csv"
OUT_FILE = "output/word_diffs.txt"

rows = []
with open(REPORT_FILE, "r", encoding="utf-8-sig", newline="") as f:
    reader = csv.DictReader(f)
    rows = list(reader)

lines = []
for row in rows:
    if float(row["wer"]) == 0:
        continue
    ref = row["ref_norm"]
    hyp = row["hyp_norm"]
    out = jiwer.process_words(ref, hyp)
    lines.append(f"=== {row['clip']} ({row['tier']}) WER={row['wer']} ===")
    ref_words = out.references[0]
    hyp_words = out.hypotheses[0]
    for chunk in out.alignments[0]:
        if chunk.type == "equal":
            continue
        ref_seg = " ".join(ref_words[chunk.ref_start_idx:chunk.ref_end_idx])
        hyp_seg = " ".join(hyp_words[chunk.hyp_start_idx:chunk.hyp_end_idx])
        lines.append(f"  [{chunk.type:9s}] REF: '{ref_seg}'  ->  HYP: '{hyp_seg}'")
    lines.append("")

text = "\n".join(lines)
with open(OUT_FILE, "w", encoding="utf-8") as f:
    f.write(text)

print(text)
