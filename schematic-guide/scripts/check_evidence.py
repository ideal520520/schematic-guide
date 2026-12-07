#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""门禁 G3/G8：校验证据链。

检查三件事:
  1. evidence.json 每条记录字段完整（id/mpn/page/quote）
  2. 产出文档里的每个 [E:xxx] 锚点都能在 evidence.json 找到
  3. failures.json 里每个失败器件都在文档 §1 出现（不许静默跳过）

用法:
    python scripts/check_evidence.py work/TWS_Left

退出码:
    0  通过
    1  证据缺字段
    2  锚点悬空（引用了不存在的证据）
    3  失败器件未上报
"""
import sys
import os
import re
import json

ANCHOR_RE = re.compile(r"\[E:([^\]]+)\]")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def as_list(data):
    if isinstance(data, list):
        return data
    for key in ("items", "records", "list"):
        if isinstance(data, dict) and isinstance(data.get(key), list):
            return data[key]
    return []


def main():
    work = sys.argv[1] if len(sys.argv) > 1 else "work"
    ev_path = os.path.join(work, "evidence.json")
    fail_path = os.path.join(work, "failures.json")
    guide_path = os.path.join(work, "原理图指导.md")

    if not os.path.exists(ev_path):
        print("FAIL: 找不到 " + ev_path)
        return 1
    if not os.path.exists(guide_path):
        print("FAIL: 找不到 " + guide_path)
        return 1

    evidence = as_list(load(ev_path))
    ids = set()
    bad = []
    for i, e in enumerate(evidence):
        missing = [k for k in ("id", "mpn", "page", "quote") if e.get(k) in (None, "", [])]
        if missing:
            bad.append("evidence[%d] 缺 %s" % (i, ",".join(missing)))
        else:
            ids.add(str(e["id"]))
        if str(e.get("level", "")).upper() == "L0":
            bad.append("evidence[%d] 等级 L0，不允许引用" % i)

    with open(guide_path, encoding="utf-8") as f:
        guide = f.read()
    anchors = ANCHOR_RE.findall(guide)
    dangling = sorted(set(a for a in anchors if a not in ids))

    unreported = []
    if os.path.exists(fail_path):
        failures = as_list(load(fail_path))
        sec1 = guide.split("§1")[1].split("## §2")[0] if "§1" in guide else ""
        for f in failures:
            mpn = str(f.get("mpn", ""))
            if mpn and mpn not in sec1:
                unreported.append(mpn)

    print("证据条目 %d 条，文档锚点 %d 处（唯一 %d）" % (len(evidence), len(anchors), len(set(anchors))))
    if bad:
        print("字段问题:")
        for b in bad[:20]:
            print("  " + b)
    if dangling:
        print("悬空锚点（文档引用了不存在的证据）:")
        for d in dangling[:20]:
            print("  [E:%s]" % d)
    if unreported:
        print("未上报的失败器件（必须出现在 §1）:")
        for u in unreported[:20]:
            print("  " + u)

    if bad:
        return 1
    if dangling or unreported:
        return 2
    print("PASS: 证据链闭合，失败已上报")
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
