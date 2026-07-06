# 法语 ASR 评测项目

对 OpenAI Whisper（`small` 模型）在法语语音识别任务上的表现做系统评测，
并对错误做法语专项的语言学分析。
最终报告见 [`output/report.md`](output/report.md)。

## 项目流程

项目分四个阶段，脚本按顺序执行：

| 阶段 | 脚本 | 产出 |
|---|---|---|
| 1. 准备语料 | `download_data.py` | `data/audio/clip_01~30.wav`、`data/references.json` |
| 2. Whisper 转写 | `transcribe.py` | `output/transcripts.json` |
| 3. 归一化 + WER/CER 计算 | `evaluate.py` | `output/wer_report.csv` |
| 4. 错误分类分析 | `error_diff.py` → `error_analysis.py` | `output/word_diffs.txt`、`output/error_categories.csv` |

阶段4的输出经过人工语言学分析和一轮标注质量核查，最终整理为：

- [`output/phonological_annotation.md`](output/phonological_annotation.md) —— 49条错误逐条的语言学分析（现象/成因/标注建议）
- [`output/annotation_qc.md`](output/annotation_qc.md) —— 标注质量核查（抽样复核方法、一致率、发现与修正）
- [`output/annotation_guidelines.md`](output/annotation_guidelines.md) —— 标注规范（类别判定标准、判定流程、边界案例规则、质量核查协议），
  把前两份材料背后实际使用的判定标准提炼为可复用的规范文档
- [`output/report.md`](output/report.md) —— 整合以上全部内容的完整报告

## 如何复现

```bash
# 阶段1：下载并采样30条法语音频（FLEURS数据集）
python download_data.py

# 阶段2：Whisper转写（可传起止编号+模型档位分批跑，默认small模型、全部30条）
python transcribe.py [起始编号] [结束编号] [模型档位]

# 阶段3：文本归一化 + WER/CER计算（整体 + 短/中/长句分层）
python evaluate.py

# 阶段4a：生成词级对齐差异（供人工标注参考）
python error_diff.py

# 阶段4b：错误分类统计（分类标注为人工产出，已写入脚本内的 ANNOTATIONS 列表）
python error_analysis.py
```

注：Windows控制台为GBK编码，运行前建议设置 `$env:PYTHONIOENCODING="utf-8"`。

## 核心结果

- 整体 WER 12.0% / CER 4.1%（30条，短/中/长句分层见 `output/wer_report.csv`）
- 49处错误归入9个语言学类别（详见 `output/error_categories.csv`），其中约22%的"错误"
  （性数一致性标记、数字格式差异、纯拼写差异）与模型听辨能力无直接关系，是法语书面-口语
  系统性差异导致，而非声学识别缺陷——这是本项目分析中最主要的发现。

## 目录结构

```
asr_projet/
├── data/
│   ├── audio/clip_01.wav ~ clip_30.wav   # FLEURS采样音频
│   └── references.json                    # 参考文本
├── output/
│   ├── transcripts.json                   # Whisper转写结果
│   ├── wer_report.csv                     # 逐条WER/CER明细
│   ├── word_diffs.txt                     # 词级对齐差异（原始）
│   ├── error_categories.csv               # 错误分类标注表（49条）
│   ├── phonological_annotation.md         # 逐条语言学分析
│   ├── annotation_qc.md                   # 标注质量核查
│   ├── annotation_guidelines.md           # 标注规范（判定标准+流程+边界规则）
│   └── report.md                          # 完整报告
├── download_data.py
├── transcribe.py
├── evaluate.py
├── error_diff.py
└── error_analysis.py
```

## 已安装依赖

`openai-whisper`、`jiwer`、`pandas`、`datasets`、`soundfile`、`pyarrow`、`huggingface_hub`
