# MyVibeTemplate

面向 **Agent Native（生成式软件工程）** 开发的轻量级项目模板，核心工程设计吸收自南京大学《生成式软件工程 (GSE 2026)》课程实践（详见 [gse-2026-principles.md](docs/references/gse-2026-principles.md)）。

## 核心设计理念

- **上下文分层而非堆砌**：根 [AGENTS.md](AGENTS.md) 只保留导航图与稳定硬约束（受字数/行数预算机械约束）；专题规范按需查阅 `docs/`；可复用方法沉淀在 `.agents/skills/`。
- **把 Intent → Spec → Impl 缺口显式化**：规格模板强制区分**已决定行为**、**明确禁止/不变式**与**尚未决定留白**，并记录 MVP 假设与证伪标准。
- **工作区即状态，门禁即机制**：长程任务通过 `docs/exec-plans/` 显式交接状态；机械检查统一收敛到 `scripts/run_gates.py`，由本地 Hook、Agent 与 CI 共享同一入口。
- **测试策略单一事实来源（Single Source of Truth）**：[docs/testing.md](docs/testing.md) 的测试注册表同时供人阅读、机器执行，并与仓库测试文件做**双向核对**，防止新增测试悄悄脱管。
- **默认面向 Python + `uv`，且门禁零外置依赖**：门禁脚本与自测仅使用 Python 标准库，克隆后离线即可立即运行。

## 目录结构

```text
.
├── AGENTS.md / CLAUDE.md       # Agent 常驻导航入口（CLAUDE.md 软链接至 AGENTS.md）
├── pyproject.toml              # Python + uv 起步配置（含 ruff / pytest 默认基线）
├── .githooks/                  # 轻量本地 Git Hooks（pre-commit / pre-push）
├── .github/                    # PR 证据模板与 CI 工作流
├── .agents/skills/             # 按需加载的工程 Skills（需求追问/评审/清理/蒸馏）
├── docs/                       # 分层项目文档（入口见 docs/README.md）
├── scripts/                    # 统一门禁执行器与模块化检查脚本
└── tests/                      # 测试目录（含门禁自身的正反例自测）
```

## 快速开始

1. **验证模板门禁与自测**（零外部依赖，离线可跑）：
   ```bash
   python scripts/run_gates.py --run-tests
   ```
2. **启用本地 Git Hooks**：
   ```bash
   git config core.hooksPath .githooks
   ```
3. **启动你的项目**：
   - 修改 `pyproject.toml` 中的项目元信息并运行 `uv sync --extra dev`（若为非 Python 项目，可移除 `pyproject.toml` 并按需调整 [docs/testing.md](docs/testing.md) 的 Runner）。
   - 用 `spec-interview` 技能在 `docs/product-specs/` 起草首个 MVP 规格。
   - 在 `docs/exec-plans/active/` 建立当前执行计划，并在实现后将新增测试目录登记到 [docs/testing.md](docs/testing.md)。

更多开发、协作、测试与发布约定见 [docs/development.md](docs/development.md) 和 [docs/README.md](docs/README.md)。
