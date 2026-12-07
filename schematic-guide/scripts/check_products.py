#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""门禁 G0~G8：检查 work/<project>/ 下的产物是否齐全、关键字段是否有值。

用法:
    python scripts/check_products.py work/TWS_Left
    python scripts/check_products.py work/TWS_Left --stage G3

退出码:
    0  通过
    1  缺文件
    2  字段缺失或为空
"""
import sys
import os
import json

STAGES = {
    "G0": ["brief.json"],
    "G1": ["requirements.yaml"],
    "G2": ["candidates.json"],
    "G3": ["evidence.json", "failures.json"],
    "G4": ["selection.md"],
    "G5": ["calc.md"],
    "G6": [],          # 落图模式才有产物
    "G7": ["netlist_diff.md"],
    "G8": ["report.md", "原理图指导.md"],
}

REQUIRED_JSON = {
    "brief.json": ["project", "profile", "modifiers", "board_classes", "constraints"],
    "candidates.json": None,   # 数组，逐条检查
    "evidence.json": None,
    "failures.json": None,
}

REQUIRED_ITEM = {
    "candidates.json": ["block", "lcsc", "mpn", "stock"],
    "evidence.json": ["id", "mpn", "page", "quote"],
    "failures.json": ["mpn", "stage", "error", "impact"],
}


def validate_brief(data):
    """brief.json 专项：画像与修饰符必须显式，假设必须留痕。"""
    probs = []
    prof = data.get("profile") or {}
    if not prof.get("primary"):
        probs.append("brief.json: profile.primary 为空（主画像必填）")
    mods = data.get("modifiers")
    if not isinstance(mods, list):
        probs.append("brief.json: modifiers 必须是数组（无修饰符写 []）")
    cons = data.get("constraints") or {}
    if len(cons) < 3:
        probs.append("brief.json: constraints 少于 3 项（至少尺寸/层数/最小封装）")
    if data.get("assumed") and not data.get("assumptions"):
        probs.append("brief.json: assumed=true 但未列出 assumptions（假设必须留痕）")
    return probs


def load_json(path):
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
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    stage = None
    for a in sys.argv[1:]:
        if a.startswith("--stage"):
            stage = a.split("=")[-1] if "=" in a else None
    work = args[0] if args else "work"
    if not os.path.isdir(work):
        print("FAIL: 工作目录不存在: " + work)
        return 1

    problems = []
    missing = []

    # G8 是最终交付，必须检查全部产物；其余阶段只看本阶段
    if stage and stage in STAGES and stage != "G8":
        targets = {stage: STAGES[stage]}
    else:
        targets = STAGES
    for st, files in targets.items():
        for fn in files:
            p = os.path.join(work, fn)
            if not os.path.exists(p):
                missing.append((st, fn))
                continue
            if fn in REQUIRED_JSON:
                try:
                    data = load_json(p)
                except Exception as e:
                    problems.append("%s: JSON 解析失败 (%s)" % (fn, e))
                    continue
                req = REQUIRED_JSON[fn]
                if req and isinstance(data, dict):
                    for k in req:
                        if not data.get(k):
                            problems.append("%s: 缺少字段 %s" % (fn, k))
                if fn == "brief.json" and isinstance(data, dict):
                    problems.extend(validate_brief(data))
                item_req = REQUIRED_ITEM.get(fn)
                if item_req:
                    items = as_list(data)
                    if not items:
                        problems.append("%s: 没有任何记录" % fn)
                    for i, it in enumerate(items[:200]):
                        for k in item_req:
                            if it.get(k) in (None, "", []):
                                problems.append("%s[%d]: 缺少字段 %s" % (fn, i, k))
                                break

    if missing:
        print("缺产物（%d 项）:" % len(missing))
        for st, fn in missing:
            print("  [%s] %s" % (st, fn))
    if problems:
        print("字段问题（%d 项）:" % len(problems))
        for p in problems[:40]:
            print("  " + p)

    if missing:
        return 1
    if problems:
        return 2
    print("PASS: %s 产物齐全，关键字段完整" % work)
    return 0


if __name__ == "__main__":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    sys.exit(main())
