#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""确定性字符层扫描。只查能数出来的东西，不做判断。

用法:
    python scan.py <文件或目录> [--json out.json]

覆盖规则:
  S1 中文与中文之间的空格
  S2 中文与拉丁/数字之间的空格
  S3 空格紧邻全角标点
  S4 中文语境里的半角标点
  S5 三点省略号
  S6 双连字符
  S7 段首全角空格或两个以上半角空格（假缩进）

保护区整段跳过: 文献著录、目录前导符、代码、网址邮箱、标准号、专名+数字
"""
import json
import os
import re
import sys

CJK = "\u4e00-\u9fff"

# 整行跳过的保护区
LINE_SKIP = [
    (re.compile(r"^\s*\[\d+\]"), "文献著录"),
    (re.compile(r"\[(?:J|M|D|C|S|R|P|EB/OL)\]"), "文献著录"),
    (re.compile(r"^\s*\S.*?\.{3,}\s*\d+\s*$"), "目录前导符"),
    (re.compile(r"^\s*```"), "代码块"),
]

# 行内保护，命中即用占位符遮住
SPAN_SKIP = [
    (re.compile(r"https?://\S+"), "网址"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "邮箱"),
    (re.compile(r"[A-Z]{2,}\s?/\s?T\s?\d+(?:\.\d+)?(?:[-—]\d{4})?"), "标准号"),
    (re.compile(r"\b(?:Office|Windows|iPhone|iPad|Microsoft|Adobe|Excel|Word|Python|Nature|Science)\s+\d[\w.]*"), "专名"),
    (re.compile(r"第[0-9一二三四五六七八九十百]+[章节条部分]\s+\S+"), "编号后空格"),
    (re.compile(r"[图表]\s?\d+(?:[-—.]\d+)?\s+\S+"), "编号后空格"),
    (re.compile(r"^\s*\d+(?:\.\d+)*[.、]?\s+\S+"), "编号后空格"),
    (re.compile(r"`[^`]+`"), "行内代码"),
]


def mask(text):
    """把保护区替换成等长占位符，保持下标不变。"""
    buf = list(text)
    for pat, _ in SPAN_SKIP:
        for m in pat.finditer(text):
            for i in range(m.start(), m.end()):
                buf[i] = "\x00"
    return "".join(buf)


def skip_line(text):
    for pat, _ in LINE_SKIP:
        if pat.search(text):
            return True
    return False


RULES = [
    ("S1", re.compile(rf"(?<=[{CJK}]) (?=[{CJK}])"), "中文与中文之间的空格"),
    ("S2", re.compile(rf"(?<=[{CJK}]) (?=[A-Za-z0-9])"), "中文与拉丁/数字之间的空格"),
    ("S2", re.compile(rf"(?<=[A-Za-z0-9]) (?=[{CJK}])"), "拉丁/数字与中文之间的空格"),
    ("S3", re.compile(rf" (?=[，。；：？！、（）“”《》])"), "空格紧邻全角标点"),
    ("S4", re.compile(rf"(?<=[{CJK}])[,;:?!]|[,;:?!](?=[{CJK}])"), "中文语境里的半角标点"),
    ("S5", re.compile(r"(?<!\d)\.\.\.(?!\d)"), "三点省略号"),
    ("S6", re.compile(r"(?<!-)--(?!-)"), "双连字符"),
    ("S7", re.compile(r"^\u3000+|^[ ]{2,}"), "段首空格伪造缩进"),
]


def scan_text(text, pid):
    hits = []
    if skip_line(text):
        return hits
    m = mask(text)
    for code, pat, name in RULES:
        for mt in pat.finditer(m):
            s = max(0, mt.start() - 12)
            e = min(len(text), mt.end() + 12)
            hits.append({
                "规则": code,
                "说明": name,
                "段落": pid,
                "位置": mt.start(),
                "片段": text[s:e].replace("\n", " "),
            })
    return hits


def read_paragraphs(path):
    if path.lower().endswith(".docx"):
        try:
            import docx
        except ImportError:
            print("缺 python-docx，无法读 .docx", file=sys.stderr)
            return []
        d = docx.Document(path)
        return [p.text for p in d.paragraphs]
    with open(path, encoding="utf-8", errors="ignore") as f:
        return f.read().split("\n")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    target = sys.argv[1]
    out = None
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]

    files = []
    if os.path.isdir(target):
        for root, _, fs in os.walk(target):
            for f in fs:
                if f.lower().endswith((".docx", ".txt", ".md")):
                    files.append(os.path.join(root, f))
    else:
        files = [target]

    result = {"文件": [], "汇总": {}}
    total = {}
    for path in files:
        paras = read_paragraphs(path)
        hits = []
        for i, p in enumerate(paras):
            if p.strip():
                hits.extend(scan_text(p, i + 1))
        for h in hits:
            total[h["规则"]] = total.get(h["规则"], 0) + 1
        result["文件"].append({"路径": path, "命中": len(hits), "明细": hits})
        if hits:
            print(f"{os.path.basename(path)}  命中 {len(hits)}")
            for h in hits[:8]:
                print(f"    [{h['规则']}] 第{h['段落']}段 {h['说明']}：…{h['片段']}…")
    result["汇总"] = total
    print("\n汇总：" + "，".join(f"{k} {v}" for k, v in sorted(total.items())) if total else "\n汇总：无命中")
    if out:
        with open(out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"明细已写入 {out}")


if __name__ == "__main__":
    main()