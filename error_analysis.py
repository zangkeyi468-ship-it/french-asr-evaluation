"""
环节4：法语专项错误分类分析
基于 error_diff.py 输出的词级对齐差异，人工标注语言学错误类型，
生成 output/error_categories.csv（逐条标注）+ output/report.md（分类统计+文字总结）
"""
import sys
import io
import csv

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")

# 分类标注：(clip, 类别, REF片段, HYP片段, 说明)
# 类别取自对30条转写结果的词级对齐差异人工归纳
ANNOTATIONS = [
    # A. 专有名词误识别
    ("clip_22", "专有名词误识别", "layton", "leiton", "人名，元音拼写误判"),
    ("clip_20", "专有名词误识别", "aristote", "aristate", "人名，词尾误判"),
    ("clip_16", "专有名词误识别", "cuomo", "kouomo", "人名，首音节添加/塞音误加"),
    ("clip_10", "专有名词误识别", "machu picchu", "matchu pitu", "地名，非法语音系专名，音节脱落"),
    ("clip_11", "专有名词误识别", "fichte", "fisht", "德语人名，辅音丛简化"),
    ("clip_11", "专有名词误识别", "schlegel", "schlägel", "德语人名，元音误判"),
    ("clip_25", "专有名词误识别", "han", "an", "朝代名，送气/送气h脱落（法语h不发音，属正常现象，但导致同音专名误判）"),
    ("clip_25", "专有名词误识别", "jin", "gine", "朝代名，非法语专名误判"),
    ("clip_02", "专有名词误识别", "dunlap broadsides", "don la  brotsides", "英语历史术语（专名词组），完全误判且被重新切分"),

    # B. 生僻词/术语误识别
    ("clip_05", "生僻词/术语误识别", "rossby", "rose billes", "天文学术语「罗斯贝数」，误判为常见词并错误切分"),
    ("clip_11", "生僻词/术语误识别", "déterminisme", "tétaminisme", "哲学术语，音近误判"),
    ("clip_27", "生僻词/术语误识别", "blocus", "burqus", "军事/历史术语「封锁」，音近误判为无意义词"),
    ("clip_26", "生僻词/术语误识别", "rachis (×2)", "rachie", "解剖学术语「羽干」，同一词在句中两次被误判，具有一致性（提示为词表外词/OOV）"),
    ("clip_24", "生僻词/术语误识别", "civitas / civis", "civilitas / molatin civilis", "拉丁语术语，误判且与前文粘连"),
    ("clip_15", "生僻词/术语误识别", "boda-boda moto taxi", "boudas boudas bautotaxies", "东非斯瓦希里语借词，法语ASR训练语料中很可能未见过"),

    # C. 语素切分/联诵错误
    ("clip_17", "语素切分/联诵错误", "quiconque", "qui conque", "单词被错误切分为两个虚词，形似联诵边界误判"),
    ("clip_17", "语素切分/联诵错误", "franchit des cols", "franchies d'école", "词边界与性数同时误判，franchit(动词)->franchies(形容词化)"),
    ("clip_11", "语素切分/联诵错误", "d'écrivains tels que", "décrivain t'accueillent", "严重切分错误，联诵后的音流被重新分词为完全不同的词汇串"),
    ("clip_14", "语素切分/联诵错误", "énergie", "l'énergie", "省音成分(l')被误加，可能是前文energie重复触发的插入"),
    ("clip_24", "语素切分/联诵错误", "mot latin", "molatin", "「mot latin」连读后被误判为单一词「molatin」，联诵吞并了词边界"),
    ("clip_13", "语素切分/联诵错误", "des cris / des...grondements", "décrits / dégrondement", "复数标记「des」与后续名词连读后被重新分析为动词/派生词"),
    ("clip_29", "语素切分/联诵错误", "de type alpin", "de tipalpa", "「type alpin」连读脱落为杜撰词「tipalpa」"),

    # D. 性数一致性错误（法语书面语性数标记多为哑音，纯听觉输入难以还原）
    ("clip_02", "性数一致性错误", "connus", "connues", "阳性复数->阴性复数，-s/-es均不发音，纯靠语言模型猜测"),
    ("clip_09", "性数一致性错误", "leurs recherches", "leur recherche", "复数->单数，物主代词与名词数一致性丢失"),
    ("clip_18", "性数一致性错误", "nombreux", "nombreuses", "阳性->阴性，词尾-x/-ses不发音"),
    ("clip_25", "性数一致性错误", "provinces divisées", "province divisé", "复数阴性->单数阳性，两处标记同时丢失"),
    ("clip_26", "性数一致性错误", "dinosaure / montrent", "dinosaures / montre", "单复数互换，动词第三人称复数词尾-nt为哑音"),
    ("clip_30", "性数一致性错误", "les routes", "la route", "复数->单数"),
    ("clip_17", "性数一致性错误", "températures glaciales", "température glacial", "复数阴性->单数阳性，形容词一致性丢失"),
    ("clip_29", "性数一致性错误", "pratiquent", "pratique", "动词复数->单数，-ent为哑音词尾"),

    # E. 虚词同音混淆（法语高频单音节虚词声学区分度低）
    ("clip_09", "虚词同音混淆", "le", "du", "定冠词误判"),
    ("clip_12", "虚词同音混淆", "au / des", "du / de", "介词冠词缩合形式混淆"),
    ("clip_18", "虚词同音混淆", "ou", "au", "连词/介词音近混淆"),
    ("clip_20", "虚词同音混淆", "ou / du", "en / de", "介词混淆"),
    ("clip_21", "虚词同音混淆", "la", "leur", "限定词误判"),
    ("clip_25", "虚词同音混淆", "est", "et", "系动词与连词同音（法语经典同音对）"),
    ("clip_29", "虚词同音混淆", "ces", "ses", "指示/物主限定词同音（法语经典同音对）"),

    # F. 数字格式差异（非真实识别错误，源于Whisper输出风格与FLEURS转写规范不一致）
    ("clip_01", "数字格式差异", "cinq", "5", "拼写数字->阿拉伯数字"),
    ("clip_10", "数字格式差异", "trente pour cent", "30%", "拼写数字+单位->百分号"),
    ("clip_12", "数字格式差异", "35 mm", "35mm", "空格/单位缩写风格差异"),

    # G. 拼写变体/实词近音替代
    ("clip_12", "拼写变体/实词近音替代", "pellicule", "pelicule", "缺失重音符号（Whisper解码风格，非真正听辨错误）"),
    ("clip_12", "拼写变体/实词近音替代", "répandu", "répondu", "单元音误判(a->o)，音近实词替代"),
    ("clip_19", "拼写变体/实词近音替代", "pellicule", "pédicule", "音近实词替代，误判为医学术语「蒂/柄」"),
    ("clip_27", "拼写变体/实词近音替代", "avérée", "avirée", "单元音误判"),
    ("clip_24", "拼写变体/实词近音替代", "ville-état", "vil-état", "连字符复合词，塞音脱落"),
    ("clip_29", "拼写变体/实词近音替代", "bottes", "botts", "缺失重音符号"),
    ("clip_29", "拼写变体/实词近音替代", "randonnée", "rendue", "音近实词替代"),
    ("clip_06", "拼写变体/实词近音替代", "hostile", "vestil", "常见词音近误判为无意义词"),
    ("clip_27", "拼写变体/实词近音替代", "bien", "même", "语义层面替换，可能是语言模型层面的误判而非纯声学混淆"),
]

OUT_CSV = "output/error_categories.csv"
with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["clip", "类别", "REF", "HYP", "说明"])
    writer.writerows(ANNOTATIONS)

# 分类统计
from collections import Counter
cat_counts = Counter(row[1] for row in ANNOTATIONS)
total = sum(cat_counts.values())

CATEGORY_ORDER = [
    "专有名词误识别", "生僻词/术语误识别", "语素切分/联诵错误",
    "性数一致性错误", "虚词同音混淆", "数字格式差异", "拼写变体/实词近音替代",
]

print(f"{'类别':24s} {'数量':4s} {'占比':6s}")
print("-" * 40)
for cat in CATEGORY_ORDER:
    n = cat_counts[cat]
    print(f"{cat:24s} {n:4d} {n/total:6.1%}")
print("-" * 40)
print(f"{'合计':24s} {total:4d}")
print(f"\n逐条标注已保存到 {OUT_CSV}")
