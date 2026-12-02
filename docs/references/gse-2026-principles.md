# GSE 2026 Engineering Principles Reference

本模板的工程结构、门禁机制与 Skills 设计系统吸收自南京大学蒋炎岩老师《生成式软件工程 (GSE 2026)》课程讲义、实验与 DeepSeek Harness (`dsh`) 演进实践（来源：`https://jyywiki.cn/GSE/2026/`）。

## 课程核心概念 → 模板落地映射

| GSE 2026 来源 | 核心洞见 | 本模板对应机制 |
| --- | --- | --- |
| Lect 1, 2, 5 | **Intent → Spec → Impl 缺口**：模型靠猜填补未说清的空白；需显式区分已决定、禁止与未决留白，并写清可检验的“完成”标准 | [docs/product-specs/_template.md](../product-specs/_template.md)、`.agents/skills/spec-interview/SKILL.md` |
| Lect 2, 8, 10 & `dsh` #6281–#6685 | **上下文工程与防膨胀**：规则争夺注意力；避免“番茄炒蛋（不放蒜版）”式堆砌禁令；根 `AGENTS.md` 只当导航图并设篇幅预算 | 根 [AGENTS.md](../../AGENTS.md)、[docs/AGENTS.md](../AGENTS.md)、[scripts/doc-budgets.json](../../scripts/doc-budgets.json)、`doc_budgets` 门禁 |
| Lect 3, 4, 10 | **原子变更、Worktree 并行与历史安全**：项目是由原子变更推进的快照；多 Agent 用 worktree 隔离；禁止裸强推；忽略构建物/日志/密钥 | `.gitignore`、[docs/development.md](../development.md)、`.githooks/`、`repo_hygiene` 门禁 |
| Lect 4, 6, 7 | **MVP 假设检验与架构解空间**：分解本质复杂性、消减附带复杂性；保存权威事实（Source of Truth），派生其余状态 | [docs/design-docs/_template.md](../design-docs/_template.md)、[docs/defensive-patterns.md](../defensive-patterns.md) |
| Lect 8, 10, 13 | **工作区即状态，CI 阻止、Agent 修正**：确定性流程交给代码（Mechanism is King）；长程任务靠工作区状态交接；持续 GC 清算 slop | `docs/exec-plans/`、`docs/decisions/`、`docs/postmortems/`、`scripts/run_gates.py`、`.github/workflows/ci.yml`、`.agents/skills/repo-gc/SKILL.md` |
| Lect 9, 11, 14 | **故障恢复、幂等、契约与零停机演进**：结果未知需幂等核实；先停消费者再关资源；线上迁移分步兼容；按用户可观察指标验收 | [docs/defensive-patterns.md](../defensive-patterns.md)、[docs/development.md](../development.md) 发布清单 |
| Lect 11, 12 & `dsh-checks` | **测试策略单一事实来源与双向核对**：Registry ↔ Repository 双向检查；Fault→Error→Failure；门禁自身也要测失败路径 | [docs/testing.md](../testing.md)、`scripts/gates/testing_registry.py`、[tests/harness/test_gates.py](../../tests/harness/test_gates.py) |
| Lect 2, 10, 13 & Lab 1–3 | **可复用方法沉淀与递归自我改进（RSI）**：把有效评审/排障策略写成按需 Skill；把人工纠正沉淀为回归测试或无过拟合的评测集 | `.agents/skills/code-review/SKILL.md`、`.agents/skills/distill-feedback/SKILL.md`、`.github/pull_request_template.md` |

## 演进原则

- 本模板只保留跨项目通用的**最小承载结构**（参考 Lect 10“核心轻、生态重”与“不要过早引入猜测性抽象”）。
- 随着具体项目成长，按实际痛点在 `scripts/gates/` 增补领域特定门禁（如类型检查、依赖方向检查、持久化格式兼容检查），并将过时规则及时归档或删除。
