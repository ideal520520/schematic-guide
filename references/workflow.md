# 工作流程 G0~G8

本文件是 SKILL.md 的流程细则。按路线只读需要的阶段。

## 交付边界

| 级别 | 产出 | 是否操作 EDA | 默认 |
|---|---|---|---|
| **L1 咨询** | 原理图指导.md + BOM + 网络表草案 + 证据索引 | 否 | 是 |
| **L2 落图** | EasyEDA 工程：器件放置、连线、保存、导出网表 | 是 | 需明确要求 |
| **L3 验证** | 回读网表与文档比对、DRC | 是 | 需 L2 完成 |

L2 前置：EasyEDA 已打开、daemon 在跑（easyeda health 返回 found）、用户授权写入、器件能在库里找到。

L2 不承诺：布局美观、一次画全、参数与文档 100% 一致（必须 L3 回读）。

---

## G0 需求澄清

**动作**

1. 按 SKILL.md 的「G0 必问清单」12 题一次问完，每题给默认值；细则见规范 §10 与附录 A。
   **不许用默认值代替提问然后自称已确认**；用户说"你定"时才用默认值，并标 assumed。
2. 写 brief.json。
3. 用户说"你看着办"时用默认值，但标 assumed: true，并在文档 §0 声明。

**brief.json**

    {
      "project": "TWS_Left",
      "profile": { "primary": "edu", "mix": null },
      "modifiers": ["learning", "hand_solder", "testability"],
      "board_classes": ["audio", "low_power"],
      "constraints": { "size_mm": [40, 30], "layers": 4, "min_package": "0402", "bom_target_cny": 30, "hand_solder": true },
      "interfaces": ["Type-C", "I2S", "耳机座"],
      "certification": null,
      "assumed": false
    }

**门禁**：check_products.py --stage=G0（profile/modifiers/board_classes/constraints 非空）。

---

## G1 需求卡

**动作**：按功能块拆解，每块一张卡，阈值必须可量化。

**requirements.yaml**

    - block: LDO_3V3
      input: "3.6~4.2V"
      output: "3.3V ±2%"
      current: { typ: "120mA", peak: "200mA" }
      noise: "< 40uVrms"
      dropout: "< 200mV @ 200mA"
      package_max: "SOT23-5"
      temp: "-20~70C"
      excludes: ["无 PSRR 数据"]
      evidence_needed: ["Vin range", "Iq", "dropout"]

**门禁**：每个 block 有 input/output/current；excludes 至少一条或写"无"。

---

## G2 候选检索

**动作**

1. ds_search(query="<型号或关键词>", limit=10)
2. 多个 C 编号时用 ds_part_info(ident="Cxxxx") 拿结构化描述
3. 按规范 §4.2 硬门槛过滤，保留 ≥3 个
4. 写 candidates.json

**候选条目**

    { "block": "LDO_3V3", "lcsc": "C26833", "mpn": "TLV70233DBVR",
      "package": "SOT-23-5", "stock": 12000, "price": 0.42,
      "describe": "输出电流:300mA;PSRR:68dB@1kHz;",
      "hard_filter": "pass", "source": "jlc" }

**门禁**：check_products.py --stage=G2；每个候选有 C 编号与库存。

---

## G3 取证

**动作（按顺序，失败即记录并跳下一步）**

    1. ds_fetch(ident="<MPN 或 C编号>")
       → lcsc / pages / source_url / source_trust / mpn_match / sha256
    2. ds_outline(ident=...)
       → pinout / absmax / electrical / app 四类章节页码
    3. ds_pinout(ident=..., package="<封装>")
       → 引脚表；失败记 rendered 图路径
    4. ds_keyparams(ident=...)
       → 重点参数（min/typ/max + 页码）
    5. ds_app(ident=...)
       → 典型应用文本 + 渲染图
    6. ds_quote(ident=..., text="<原文>", page=N)
       → 校验引文确实在该页

**证据条目**

    { "id": "U5#Vout", "mpn": "TPS7A8001", "lcsc": "C105265",
      "doc": "TPS7A8001.pdf", "page": 5,
      "quote": "Output voltage range 0.8 V to 6 V",
      "level": "L2", "sha256": "...", "fetched_at": "2026-12-06T08:00:00Z" }

**失败条目**

    { "mpn": "MSM381A3729H9BPC", "stage": "fetch",
      "error": "详情页/LCSC/搜索均无 PDF",
      "tried": ["jlc_detail", "lcsc_page", "web_search"],
      "impact": "无引脚与灵敏度数据",
      "suggestion": "向原厂索取 PDF，或用 ds_fetch(url=...) 手动入库" }

**门禁**：check_products.py --stage=G3；每个必须查的器件 evidence 或 failures 二选一。

**铁律**

- 手册没拿到 → 报缺，不许凭记忆写参数
- 引脚解析失败 → 给渲染图路径
- 扫描件 → 标注，OCR 结果标"可能有误"

---

## G4 裁决

按规范 §2.3 权重 + §4.3 评分算法打分，每器件给 Top3。

    | 器件 | 候选 | 总分 | 优势 | 代价 | 结论 |
    |---|---|---|---|---|---|
    | LDO_3V3 | TLV70233 (C26833) | 86 | PSRR 68dB | 库存 12k | 选中 |
    | LDO_3V3 | TPS7A8001 (C105265) | 81 | 1A 输出 | 贵 3 倍 | 备选 |

**门禁**：每个器件有分数与理由，分数可被同样权重复算。

---

## G5 计算

每条写：公式 / 输入 / 单位 / 结果 / 结论。

必算：退耦电容（规范 §8.4）、LDO 功耗与结温、DC-DC 电感饱和、分压/限流/RC。

**门禁**：数值有单位有依据；"经验值"必须显式标注。

---

## G6 落图（L2，可选）

**默认不执行**。用户明确要求"画出来"且满足 L2 前置条件才做。

**动作顺序**

    project.create 或 project.open
    → schematic.page.create（按功能块分页）
    → lib by-lcsc（C 编号解析成库器件 uuid）
    → schematic.component.place（按 BOM 放置）
    → schematic.wire.create（按 §5 网络表连线）
    → schematic.check
    → schematic.save
    → schematic.export.netlist

解析不到的器件记 failures.json，不硬放。

**绘制规范**：按规范 §15 执行。注意 §15 的 8 条是"EasyEDA MCP 当前能力不足"导致的已知问题清单，不是完整制图规范——常规的对齐、栅格、标注清晰同样要求。只出文档（L1）时不涉及本节。

**门禁**：器件数与 BOM 一致；位号唯一、极性统一；网络数不少于文档 §5。

---

## G7 网表核对

1. 解析 .tel 的 $PACKAGES 与 $NETS。
2. 按引脚集合比对文档 §5/§6。
3. 三级输出：致命 / 需修正 / 待确认。
4. 写 netlist_diff.md。

**门禁**：无"致命"项，或每项都有用户确认的例外。

---

## G8 自检交付

1. 跑三个脚本：check_products（G8 阶段）、check_evidence、check_guide。
2. failures 全部进文档 §1。
3. 写 report.md + 验收表。
4. 产出 原理图指导.md（结构见规范 §6）。

**门禁**：三个脚本退出码均为 0。

---

## 产物模板

见 templates/原理图指导模板.md。
