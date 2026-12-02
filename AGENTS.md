# Project Agent Instructions

本文件是仓库的**常驻导航图与稳定硬约束**（`CLAUDE.md` 软链接至此）。按需阅读下述专题文档与技能，勿把临时细节堆砌到本文件。

## Documentation Map

- `docs/README.md`: 文档总索引与目录职责。
- `docs/AGENTS.md`: 文档分级、篇幅预算、交叉链接与写作纪律。
- `docs/development.md`: 开发环境、`uv` 用法、Git/worktree 协作、提交与发布清单。
- `docs/testing.md`: **测试策略单一事实来源（Single Source of Truth）**与验证规范。
- `docs/defensive-patterns.md`: 契约、幂等、状态机、资源清理与兼容性不变式。
- `docs/references/gse-2026-principles.md`: 本模板背后的 GSE 2026 工程原则索引。

## On-Demand Skills (`.agents/skills/`)

- `spec-interview`: 动手实现前澄清 Intent → Spec（已决定 / 明确禁止 / 尚未决定）与 MVP 假设。
- `code-review`: 独立多视角审查（正确性、不变式、架构局部性、测试与文档），核实后再提。
- `repo-gc`: 清理 AI Slop、冗余规则与文档漂移，必要时做需求变更演练。
- `distill-feedback`: 将复盘与人工纠正沉淀为回归测试、门禁或有边界的规则，避免过拟合。

## Non-Negotiable Invariants

1. **Intent → Spec → Impl 显式化**：非平凡需求先明确已决定行为、禁止行为、未决留白与可验证的完成标准；重大假设不得在代码里静默固化。
2. **Source of Truth 优先**：权威事实与策略只在一处维护（如测试注册表在 `docs/testing.md`），派生视图或生成物放 `docs/generated/`，禁止手工复制多份真相。
3. **机械门禁先行，如实报告**：推送前必须运行 `python scripts/run_gates.py --run-tests`；严禁通过删断言、降阈值或跳过测试来“变绿”；未执行的检查必须如实标注未运行。
4. **原子变更与历史安全**：每个提交围绕单一清晰意图，遵循 Conventional Commits，提交说明写清“为什么”；并行开发使用 `git worktree`；禁止裸 `git push --force`（改用 `--force-with-lease`）。
5. **文档与计划同步**：活跃计划放在 `docs/exec-plans/active/`，完成后更新状态并移至 `docs/exec-plans/completed/` 且修复所有引用；结构性取舍记录在 `docs/decisions/`，事故复盘记在 `docs/postmortems/`。
6. **模块化与规模纪律**：不写巨型文件或膨胀文档；核心文档受 `scripts/doc-budgets.json` 预算约束，优先把可检查规则落进 `scripts/gates/`。
7. **Python 工具链约定**：Python 项目统一使用 `uv` 管理环境与依赖，并提交 `uv.lock`；禁止提交构建产物、日志、私人路径配置或任何密钥。

## Quick Commands

- 运行全部门禁（不跑测试）：`python scripts/run_gates.py`
- 运行全部门禁 + 注册表测试：`python scripts/run_gates.py --run-tests`
- 启用本地 Git Hooks：`git config core.hooksPath .githooks`
- 同步 Python 开发环境（启用项目代码后）：`uv sync --extra dev`
