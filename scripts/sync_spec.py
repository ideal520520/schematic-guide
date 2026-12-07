#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""校验（或同步）references/原理图指导规范.md。

skill 自包含：references/ 里的副本就是正本。
如果规范在别处编辑过，用 --src 指定源文件来同步。

用法:
    python scripts/sync_spec.py                 # 只校验副本完整性
    python scripts/sync_spec.py --src <规范.md>  # 从源同步后再校验
    set SPEC_SRC=<规范.md>                      # 或用环境变量

退出码: 0 通过 / 1 副本缺失 / 2 关键段落缺失
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL_ROOT = os.path.dirname(HERE)
DST = os.path.join(SKILL_ROOT, "references", "原理图指导规范.md")

MUST_HAVE = [
    "修饰符",
    "8.4 退耦电容容值",
    "8.5 封装选择",
    "按 §8.4 计算",
    "15 原理图绘制",
    "三种退耦策略",
]


def main():
    src = None
    args = sys.argv[1:]
    if "--src" in args:
        i = args.index("--src")
        if i + 1 < len(args):
            src = args[i + 1]
    src = src or os.environ.get("SPEC_SRC")

    if src:
        if not os.path.exists(src):
            print("FAIL: 源文件不存在 " + src)
            return 1
        shutil.copy2(src, DST)
        print("已同步: %s -> references/" % src)

    if not os.path.exists(DST):
        print("FAIL: 找不到 references/原理图指导规范.md")
        return 1
    with open(DST, encoding="utf-8") as f:
        text = f.read()
    missing = [k for k in MUST_HAVE if k not in text]
    if missing:
        print("FAIL: 副本缺少关键段落: " + ", ".join(missing))
        return 2
    print("OK: 规范副本完整（%d 行）" % (text.count("\n") + 1))
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
