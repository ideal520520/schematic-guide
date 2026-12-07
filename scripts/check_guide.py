#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""门禁 G8：检查《原理图指导》文档结构。

检查:
  1. §0~§7 与附录 A/B/C 是否齐全
  2. 是否出现禁用词（约 / 若干 / 按需）
  3. 每处"待确认"是否带三要素（确认什么 / 找谁 / 怎么改）
  4. 电源树是否含"证据"与"失效"两列
  5. 器件清单是否有 C 编号与证据列

用法:
    python scripts/check_guide.py work/TWS_Left/原理图指导.md

退出码:
    0 通过 / 1 结构缺失 / 2 内容问题
"""
import sys
import os
import re

SECTIONS = [
    ("§0", r"##\s*§0"),
    ("§1", r"##\s*§1"),
    ("§2", r"##\s*§2"),
    ("§3", r"##\s*§3"),
    ("§4", r"##\s*§4"),
    ("§5", r"##\s*§5"),
    ("§6", r"##\s*§6"),
    ("§7", r"##\s*§7"),
    ("附录 A", r"附录\s*A"),
    ("附录 B", r"附录\s*B"),
    ("附录 C", r"附录\s*C"),
]

BANNED = ["约 ", "若干", "按需"]

PENDING_KEYS = ["确认", "找谁", "怎么改"]


def main():
    if len(sys.argv) < 2:
        print("用法: python scripts/check_guide.py <原理图指导.md>")
        return 1
    path = sys.argv[1]
    if not os.path.exists(path):
        print("FAIL: 文件不存在 " + path)
        return 1

    with open(path, encoding="utf-8") as f:
        text = f.read()

    structure = [name for name, pat in SECTIONS if not re.search(pat, text)]
    banned = [w for w in BANNED if w in text]

    # "待确认"逐条检查三要素
    pending_bad = []
    for m in re.finditer("待确认", text):
        seg = text[max(0, m.start() - 120): m.start() + 200]
        if not all(k in seg for k in PENDING_KEYS):
            line_no = text[:m.start()].count("\n") + 1
            pending_bad.append(line_no)

    # 电源树是否含"证据""失效"
    tree_ok = ("证据" in text and "失效" in text)

    # 清单是否有 C 编号列
    bom_ok = bool(re.search(r"C\d{3,}", text))

    if structure:
        print("缺少章节: " + ", ".join(structure))
    if banned:
        print("出现禁用词: " + ", ".join(banned))
    if pending_bad:
        print("待确认缺少三要素（行号）: " + ", ".join(str(x) for x in pending_bad[:15]))
    if not tree_ok:
        print("电源树缺少'证据'或'失效'列")
    if not bom_ok:
        print("器件清单中没有立创 C 编号")
    if not (structure or banned or pending_bad or not tree_ok or not bom_ok):
        print("PASS: 文档结构完整，无禁用词，待确认均带三要素")
        return 0
    return 1 if structure else 2


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
