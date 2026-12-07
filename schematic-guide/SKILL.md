---
name: schematic-guide
description: 硬件原理图设计前的器件选型、数据手册取证与《原理图指导》文档产出。当用户要求做原理图指导、器件选型、查某器件的手册/引脚/参数、核对 BOM 或网表时使用。
license: MIT
metadata:
  version: "1.1.0"
  requires: datasheet-mcp
  spec: agentskills.io/specification
---

# 原理图指导

把"选型 → 取证 → 裁决 → 成文"做成可复核的流程。每个阶段有产物、有门禁、有失败路径。

**本文件只做路由和门禁**；质量标准在 references/原理图指导规范.md，流程细节在 references/workflow.md。

## 加载顺序（硬规则）

1. 读本文件。
2. 判断任务类型，按下表选一条路线。
3. 只读该路线需要的文件，不要一次读完整个 references/。
4. 每个门禁跑对应脚本，退出码非 0 就停下报告，不许跳。

## 路线选择

| 用户要求 | 路线 | 先读 | 产物 |
|---|---|---|---|
| 出方案/选型/写指导文档 | L1 咨询（默认） | references/workflow.md | work/<项目>/ 十个产物 |
| 直接画到 EasyEDA | L2 落图 | references/workflow.md 的 G6 | 工程 + 网表 |
| 核对已有 BOM / 网表 | L3 验证 | references/workflow.md 的 G7 | netlist_diff.md |
| 只问某个器件参数 | 直达 | 无需流程 | ds_pinout / ds_keyparams 结果 |

默认走 L1。用户说"画出来"才进 L2；L2 需要 EasyEDA 已打开且 daemon 在跑。

## G0 必问清单（一次问完 12 题）

**不许用默认值代替提问然后自称已确认。** 用户没说"你定"就停下来等回答。

| # | 问什么 | 默认建议 |
|---|---|---|
| 1 | 主画像（cost / perf / reliability / edu，可混合） | perf |
| 2 | 修饰符（多选）：learning / production / hand_solder / high_speed / testability / low_power / repairable / high_voltage | 无 |
| 3 | 板类（可多选，见规范 §3.2 的 22 类） | 按需求推断 |
| 4 | 尺寸与层数 | 40×30mm / 4 层 |
| 5 | 最小封装 | 0402 |
| 6 | 谁焊（自己 / 工厂）、是否要返修 | 回流焊 |
| 7 | 输入电源类型与范围 | USB 5V |
| 8 | 需要几路电源、上电顺序 | 单级 3V3 |
| 9 | 必须引出的接口 | 调试口 + 电源 |
| 10 | 保护等级（全口 / 关键口 / 基础） | 关键口 |
| 11 | 测试点要求（全节点 / 关键节点 / 少量） | 关键节点 |
| 12 | 退耦策略：大比例不同容值 / 小比例 1:2~1:3 / 全部相同容值 | 大比例 |

认证（CE/FCC/车规）只在上市、上车、医疗时问，普通项目不问。

回答写进 brief.json；用默认值时必须标 assumed: true，并在产出文档 §0 逐条列出假设。

## 十个产物

     work/<项目>/
     ├── brief.json          画像与约束
     ├── requirements.yaml   需求卡
     ├── candidates.json     候选池
     ├── evidence.json       证据
     ├── failures.json       失败清单
     ├── selection.md        裁决
     ├── calc.md             计算
     ├── netlist_diff.md     网表比对
     ├── report.md           自检报告
     └── 原理图指导.md        交付文档

没有产物 = 这一步没做完。

## 门禁（跑脚本，不靠自觉）

    # G0~G2 之后：产物是否齐全、字段是否完整
    python scripts/check_products.py work/<项目> --stage=G0

    # G3 之后：证据是否有页码+原文，失败是否记录
    python scripts/check_products.py work/<项目> --stage=G3

    # G8 之前：锚点能否回查到证据，失败器件是否进了 §1
    python scripts/check_evidence.py work/<项目>

    # G8 之前：文档章节、禁用词、待确认三要素
    python scripts/check_guide.py work/<项目>/原理图指导.md

退出码含义：0 通过；非 0 按脚本提示补齐后重跑。

## 五条硬规则

1. **手册没拿到就报缺**，写进 failures.json，并在文档 §1 出现；禁止凭记忆补参数。
2. **引脚以图为准**：ds_pinout 解析失败时给渲染图路径，不许只给部分引脚。
3. **容值按公式算**，不许用画像削减退耦容值（规范 §8.4）。
4. **来源优先于标题**：器件页面挂的手册直接采用，系列手册不因正文没写全型号而否定。
5. **门禁不过不前进**：脚本非 0 就停在该阶段，把阻塞点告诉用户。

## 常见跑偏

| 跑偏 | 纠正 |
|---|---|
| 跳过没手册的器件 | 写 failures.json，汇总到 §1 |
| 用"典型值"填空 | 写"待确认（确认什么/找谁/怎么改）" |
| 一次读完整份规范 | 按路线只读需要的章节 |
| 把 OCR 表格当准确数据 | 标注"可能有误"，以渲染图为准 |
| 只给一个选型答案 | 给 Top3 + 淘汰理由（规范 §4.4） |

## 参考文件

- references/workflow.md —— G0~G8 每步的动作、产物格式、失败处理
- references/原理图指导规范.md —— 质量标准：画像、板类包、评分卡、参数规范、自检清单

工具依赖 datasheet-mcp：ds_search / ds_part_info / ds_fetch / ds_outline / ds_pinout / ds_keyparams / ds_app / ds_quote。
