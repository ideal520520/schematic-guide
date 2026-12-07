# schematic-guide

硬件原理图设计的选型、手册取证与《原理图指导》文档产出。遵循 [Agent Skills 规范](https://agentskills.io/specification)。

## 这个 skill 解决什么

直接读《原理图指导规范》能理解标准，但**执行时容易走样**：跳过没手册的器件、用记忆补参数、产物不落盘、门禁靠自觉。

本 skill 把流程固定为可检查的状态：每个阶段有产物文件，每个门禁有脚本，失败必须写进 failures.json。

## 结构

    schematic-guide/
    ├── SKILL.md                    路由、门禁命令、五条硬规则（66 行）
    ├── references/
    │   ├── workflow.md             G0~G8 每步的动作、产物格式、失败处理
    │   └── 原理图指导规范.md        质量标准：画像、板类包、评分卡、参数规范、自检
    ├── scripts/
    │   ├── check_products.py       work/ 产物完整性与字段检查
    │   ├── check_evidence.py       证据锚点回查、失败上报检查
    │   ├── check_guide.py          文档章节、禁用词、待确认三要素
    │   └── tests/                  生成 demo 与负向测试
    ├── templates/原理图指导模板.md   交付文档骨架
    └── examples/DEMO/              最小可运行示例

## 验证

    python scripts/tests/_make_demo.py
    python scripts/check_products.py examples/DEMO --stage=G8
    python scripts/check_evidence.py examples/DEMO
    python scripts/check_guide.py examples/DEMO/原理图指导.md

三条命令都应返回 0。

负向测试（故意制造 5 类错误，验证脚本能拦住）：

    python scripts/tests/_negative_test.py

## 依赖

- Python 3.8+（标准库，无第三方包）
- datasheet-mcp：提供 ds_search / ds_fetch / ds_pinout / ds_keyparams / ds_quote 等工具
- 可选：EasyEDA 专业版 + easyeda-agent daemon（仅 L2 落图模式需要）

## 加载方式

把整个目录放进 agent 的 skills 路径，或作为附件提供给 agent。SKILL.md 是入口，其余文件按需加载。
