# Documentation Governance

本规范约束 `README.md`、`AGENTS.md`、`docs/` 与 `.agents/skills/` 的组织方式，防止文档膨胀成“AI Slop”。

## 1. 上下文三级分层

| 层级 | 文件位置 | 加载时机 | 职责 |
| --- | --- | --- | --- |
| Tier 0（常驻导航） | 根 `AGENTS.md`、`README.md`、`docs/README.md` | 每次会话默认可见 | 目录导航、核心命令与不可违背的硬约束 |
| Tier 1（专题规范） | `docs/AGENTS.md`、`docs/development.md`、`docs/testing.md`、`docs/defensive-patterns.md` | 改动涉及该主题时阅读 | 稳定的工程标准、测试注册表与防御不变式 |
| Tier 2（按需/演进） | `docs/product-specs/`、`design-docs/`、`decisions/`、`exec-plans/`、`postmortems/`、`.agents/skills/` | 具体任务按需读取 | 需求规格、决策理由、阶段状态与可复用方法 |

## 2. 记录“为什么”，不抄写代码镜像

- **代码里能直接读出或生成的事实**（函数列表、字段枚举、目录树明细），优先通过代码注释或脚本生成到 `docs/generated/`，不要在散文里手工维护第二份真相。
- **文档真正该长期保留的**是代码无法反推的信息：为什么选择这个需求边界、为什么拒绝备选方案、哪些假设绝不能被破坏、以及历史事故留下的教训。
- **只写当前成立的事实**：不要在正式说明或代码注释里保留过程废话（例如“因为上次 review 建议，所以改成……”）；讨论过程留在 PR 或 `decisions/` 中。

## 3. 篇幅预算与防膨胀（Doc Budgets）

- 上下文里的每条规则都在争夺模型注意力。遇到一次具体问题就往根 `AGENTS.md` 追加一条“不要做 X”，会导致“番茄炒蛋（不放蒜、不放香菜……）”式的过拟合与注意力稀释。
- 核心文档受 [scripts/doc-budgets.json](../scripts/doc-budgets.json) 机械约束，由 `python scripts/run_gates.py --gate doc_budgets` 校验。
- 新增规则时的优先顺序：**类型/断言/测试 > 机械门禁脚本（`scripts/gates/`） > 按需 Skill > 专题文档 > 根 `AGENTS.md`**。

## 4. 状态同步与交叉链接

- `docs/exec-plans/active/` 中的计划必须在文件顶部维护 `status: active`（或 `in-progress` / `blocked`）；完成后改为 `status: completed` 并移入 `docs/exec-plans/completed/`。
- `docs/decisions/` 按状态分目录存放（`proposed/`、`accepted/`、`rejected/`），文件顶部 `status:` 字段必须与所在目录一致，推荐以 `YYYY-MM-DD-topic.md` 命名。
- 移动或重命名文档后，必须同步更新所有相对链接；`md_links` 门禁会自动校验所有本地文件路径与 `#heading` 锚点。
- 所有文本文件统一 UTF-8、无尾随空格、文件末尾保留单个换行符。
