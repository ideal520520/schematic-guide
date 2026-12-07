# -*- coding: utf-8 -*-
"""生成一个最小可用的 work 目录，用于验证门禁脚本。"""
import json, os, sys
sys.stdout.reconfigure(encoding='utf-8')
w = os.path.join(os.path.dirname(__file__), '..', 'work', 'DEMO')
os.makedirs(w, exist_ok=True)

json.dump({
  "project": "DEMO", "profile": {"primary": "perf", "mix": None},
  "modifiers": ["learning"], "board_classes": ["audio"],
  "constraints": {"size_mm": [40, 30], "layers": 4, "min_package": "0402"},
  "interfaces": ["Type-C"], "certification": None, "assumed": False
}, open(os.path.join(w, 'brief.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

open(os.path.join(w, 'requirements.yaml'), 'w', encoding='utf-8').write(
  "- block: LDO_3V3\n  input: \"3.6~4.2V\"\n  output: \"3.3V ±2%\"\n  current: { typ: \"120mA\", peak: \"200mA\" }\n  excludes: [\"no PSRR\"]\n")

json.dump([{"block": "LDO_3V3", "lcsc": "C26833", "mpn": "TLV70233DBVR", "stock": 12000}],
          open(os.path.join(w, 'candidates.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

json.dump([{"id": "U5#Vout", "mpn": "TPS7A8001", "lcsc": "C105265", "doc": "TPS7A8001.pdf",
            "page": 5, "quote": "Output voltage range 0.8 V to 6 V", "level": "L2"}],
          open(os.path.join(w, 'evidence.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

json.dump([{"mpn": "MSM381A3729H9BPC", "stage": "fetch", "error": "no pdf",
            "impact": "no pinout", "suggestion": "ask vendor"}],
          open(os.path.join(w, 'failures.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

open(os.path.join(w, 'selection.md'), 'w', encoding='utf-8').write("| 器件 | 候选 | 总分 |\n|---|---|---|\n| LDO | TLV70233 | 86 |\n")
open(os.path.join(w, 'calc.md'), 'w', encoding='utf-8').write("C = dI*dt/dV = 20mA*5ns/100mV = 1000pF\n")
open(os.path.join(w, 'netlist_diff.md'), 'w', encoding='utf-8').write("致命 0 / 需修正 1 / 待确认 0\n")
open(os.path.join(w, 'report.md'), 'w', encoding='utf-8').write("check_products PASS\n")

guide = []
guide.append("# DEMO 原理图指导 v1.0\n")
guide.append("## §0 设计前提\n画像 perf + learning\n")
guide.append("## §1 投板前必须确认\n")
guide.append("| # | 项目 | 确认什么 | 找谁 | 确认后怎么改 |\n|---|---|---|---|---|\n")
guide.append("| 1 | MSM381A3729H9BPC | 手册缺失 | 原厂 | 拿到后补参数 |\n")
guide.append("## §2 系统框图\n")
guide.append("## §3 电源树\n| 网络 | 电压 | 证据 | 失效影响 |\n|---|---|---|---|\n| 3V3 | 3.3V | [E:U5#Vout] | 主控不工作 |\n")
guide.append("## §4 器件清单\n| 位号 | 型号 | C 编号 | 证据 |\n|---|---|---|---|\n| U5 | TPS7A8001 | C105265 | [E:U5#Vout] |\n")
guide.append("## §5 连线 · 网络中心\n")
guide.append("## §6 连线 · 器件中心\n")
guide.append("## §7 关键提醒\n")
guide.append("## 附录 A 证据索引\n")
guide.append("## 附录 B 成本与供货\n")
guide.append("## 附录 C 验证记录\n")
open(os.path.join(w, '原理图指导.md'), 'w', encoding='utf-8').write("\n".join(guide))
print('demo work dir:', os.path.abspath(w))
