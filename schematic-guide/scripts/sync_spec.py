#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把根目录的《原理图指导规范》同步到 references/，并校验关键段落存在。

用法:
    python scripts/sync_spec.py

为什么需要：规范是唯一事实来源，skill 里的副本一旦过期，
模型读到的就是旧标准（曾出现"去耦按画像定"的旧表述残留）。
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "原理图指导规范.md")
DST = os.path.join(os.path.dirname(HERE), "references", "原理图指导规范.md")

MUST_HAVE = [
    "修饰符",
    "8.4 退耦电容容值",
    "8.5 封装选择",
    "按 §8.4 计算",
]


def main():
    if not os.path.exists(SRC):
        print("FAIL: 找不到源规范 " + SRC)
        return 1
    shutil.copy2(SRC, DST)
    with open(DST, encoding="utf-8") as f:
        text = f.read()
    missing = [k for k in MUST_HAVE if k not in text]
    if missing:
        print("FAIL: 同步后的副本缺少关键段落: " + ", ".join(missing))
        return 2
    print("OK: 已同步 %d 行 -> %s" % (text.count("\n") + 1, DST))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
