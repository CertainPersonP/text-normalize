#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""skill 自身一致性检查。改完 skill 跑一遍，几秒能发现漂移。

用法:
    python lint_skill.py [skill根目录]

检查项:
  L1 frontmatter 有 name 与 description，且 name 与目录名一致
  L2 所有 markdown 内链可解析
  L3 批次用编号（批1..批7），没有残留 A批/B批/C批/E批/F批/T批
  L4 没有陈旧表述（四条驱动、六级分诊、十二类合同）
  L5 保护区表与「不转」清单都覆盖 文献著录 与 目录前导符
  L6 SKILL.md 引用的 references 文件都存在
  L7 关键文件齐全
"""
import os
import re
import sys

REQUIRED = [
    "SKILL.md",
    "references/typography.md",
    "references/grading.md",
    "references/report-format.md",
    "references/templates.md",
    "references/proposal.md",
    "references/contract.md",
    "references/contract-types.md",
    "references/thesis.md",
    "references/journal.md",
    "references/official-doc.md",
    "references/application.md",
    "references/generic.md",
    "references/format-library.md",
    "references/format-sources.md",
    "references/tables.md",
]

STALE = [
    (r"四条驱动", "标题与表行数不符"),
    (r"四套要素表", "表已扩到七行"),
    (r"六级分诊", "现在是七级加挂起"),
    (r"十二类合同", "已扩到十三类"),
    (r"[ABCEFT]批", "批次改用编号 批1..批7"),
    (r"v1不带", "版本号陈旧"),
]

errors, warns = [], []


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f"检查目录：{root}")

    # L7 必备文件
    for rel in REQUIRED:
        if not os.path.exists(os.path.join(root, rel)):
            errors.append(f"L7 缺文件：{rel}")

    skill = os.path.join(root, "SKILL.md")
    if not os.path.exists(skill):
        print("没有 SKILL.md，终止")
        sys.exit(1)
    txt = read(skill)

    # L1 frontmatter
    m = re.match(r"^---\s*\n(.*?)\n---", txt, re.S)
    if not m:
        errors.append("L1 frontmatter 缺失")
    else:
        fm = m.group(1)
        name = re.search(r"^name:\s*(\S+)", fm, re.M)
        desc = re.search(r"^description:\s*(.+)", fm, re.M)
        if not name:
            errors.append("L1 缺 name")
        elif name.group(1) != os.path.basename(root.rstrip("/\\")):
            errors.append(f"L1 name({name.group(1)}) 与目录名不一致")
        if not desc:
            errors.append("L1 缺 description")
        elif len(desc.group(1)) > 1024:
            errors.append("L1 description 超过 1024 字符")

    # L3 / L4 陈旧与批次
    all_md = []
    for r, _, fs in os.walk(root):
        for f in fs:
            if f.endswith(".md"):
                all_md.append(os.path.join(r, f))

    for p in all_md:
        if os.path.basename(p).startswith("_"):
            continue
        body = read(p)
        rel = os.path.relpath(p, root)
        for pat, why in STALE:
            for mt in re.finditer(pat, body):
                line = body[:mt.start()].count("\n") + 1
                errors.append(f"L4 {rel}:{line} 「{mt.group(0)}」{why}")
        # L2 内链
        for mt in re.finditer(r"\]\(([^)]+\.md)\)", body):
            target = mt.group(1)
            base = root if target.startswith("references/") else os.path.dirname(p)
            if not os.path.exists(os.path.join(base, target)):
                errors.append(f"L2 {rel} 断链 -> {target}")

    # L5 保护区覆盖
    typo = os.path.join(root, "references", "typography.md")
    if os.path.exists(typo):
        t = read(typo)
        for kw in ["文献著录", "目录前导符"]:
            if t.count(kw) < 3:
                warns.append(f"L5 typography.md 里「{kw}」出现 {t.count(kw)} 次，保护区与不转清单应各写一次")

    # L6 SKILL 引用的 references 是否存在
    for mt in re.finditer(r"references/([\w.-]+\.md)", txt):
        if not os.path.exists(os.path.join(root, "references", mt.group(1))):
            errors.append(f"L6 SKILL.md 引用不存在：references/{mt.group(1)}")

    print("\n".join(errors) if errors else "无错误")
    if warns:
        print("\n提示：")
        print("\n".join(warns))
    print(f"\n文件数 {len(all_md)}，错误 {len(errors)}，提示 {len(warns)}")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()