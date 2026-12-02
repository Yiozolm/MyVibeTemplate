# Project Documentation Index

`docs/` 是项目的**长期外部记忆**与权威事实目录。文档按职责分层，避免把一切塞进根 [AGENTS.md](../AGENTS.md)。

## 专题指南（按任务场景查阅）

- [AGENTS.md](AGENTS.md)：文档分级、篇幅预算、交叉链接与写作标准。
- [development.md](development.md)：开发环境、`uv`、Git/worktree 协作、提交规范、TODO 标记与发布清单。
- [testing.md](testing.md)：**测试策略单一事实来源（Single Source of Truth）**与验证分层。
- [defensive-patterns.md](defensive-patterns.md)：契约、幂等、状态机、资源清理与兼容性不变式。

## 目录结构

- `product-specs/`：产品意图与规格说明（区分已决定 / 明确禁止 / 尚未决定，模板见 [\_template.md](product-specs/_template.md)）。
- `design-docs/`：架构设计、模块边界、数据依赖与事实来源说明（模板见 [\_template.md](design-docs/_template.md)）。
- `decisions/`：统一管理 RFC 提案与 ADR 架构决策（`proposed/`、`accepted/`、`rejected/`，模板见 [\_template.md](decisions/_template.md)）。
- `exec-plans/`：长程任务状态交接计划（`active/` 进行中，`completed/` 已归档，模板见 [\_template.md](exec-plans/_template.md)）。
- `postmortems/`：事故与重大失败复盘，以及对应的回归测试与规则升级（模板见 [\_template.md](postmortems/_template.md)）。
- `generated/`：由脚本自动生成的目录、图谱或汇总产物（禁止手工编辑）。
- `references/`：调研笔记、外部资料摘要与参考架构（如 [gse-2026-principles.md](references/gse-2026-principles.md)）。
