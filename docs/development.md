# Development, Git & Release Workflow

本文件定义日常开发、版本控制、多 Agent 并行协作与发布交付的统一约定。

## 1. Python 与 `uv` 工具链

- 统一使用 `uv` 管理 Python 虚拟环境与依赖（`uv sync --extra dev`、`uv add`、`uv run`）。
- 必须提交 `uv.lock` 以锁定直接与间接依赖树；CI 安装应使用冻结锁文件模式（`uv sync --frozen`），禁止靠自动改写锁文件掩盖缺失依赖。
- `.gitignore` 必须排除构建产物（`dist/`、`build/`）、运行日志、私人机器配置、系统临时文件与一切凭据（`.env`、`*.pem`、`*.key`）。
- 模板自带的门禁脚本 `scripts/run_gates.py` 与 `tests/harness/` 仅使用 Python 标准库，确保克隆后离线即可运行。

## 2. 原子变更与提交规范

- **原子变更（Atomic Change）**：每次提交只围绕一个明确意图，能被独立解释、验证和 `git revert` / `git bisect`。不要把顺手格式化与行为修复混在同一次提交里。
- **Conventional Commits**：标题格式为 `<type>(<scope>): <summary>`（如 `feat(parser): ...`、`fix(gates): ...`、`docs(testing): ...`、`refactor(...)`、`chore(...)`）。
- **正文解释“为什么”**：diff 已经展示了改了什么，提交正文说明改动动机、保留的不变量以及刻意放弃的替代方案。
- **改写历史安全**：整理个人分支历史后，推送必须使用 `git push --force-with-lease`，严禁裸 `git push --force`。

## 3. 多 Agent 并行与 Git Worktree

- 多任务或并行 Agent 开发时，使用 `git worktree` 隔离工作区（一个任务/PR 对应一个独立目录和分支），避免互相覆盖文件或污染运行中的测试：
  ```bash
  git worktree add -b feat/my-task ../project-my-task
  ```
- **先收敛接口再并行**：架构与接口边界优先单线程收敛并落盘文档/契约，再拆分低耦合任务并行实现。
- **共享 `.git` 陷阱**：`git config core.hooksPath .githooks` 对同一仓库下的所有 worktree 共享生效；修改 Hook 或仓库级 Git 配置时需确认不影响其他并行 worktree。

## 4. 代码注释标记语义（Markers）

| 标记 | 含义 | 处理要求 |
| --- | --- | --- |
| `FIXME` | 已知缺陷或发布阻塞项 | 发布前必须清零，或关联明确追踪 Issue |
| `TODO` | 近期计划补齐的功能或重构 | 写明具体条件/上下文，禁止含糊的“以后再说” |
| `XXX` | 值得注意的脆弱假设或远期优化 | 说明当前权衡依据，帮助后来者避坑 |

## 5. 本地验证、Hooks 与 CI 分工

- 启用本地 Hooks：`git config core.hooksPath .githooks`。
  - `pre-commit`：仅跑快速静态检查（`git diff --cached --check` + `doc_budgets` / `md_links` / `repo_hygiene`）。
  - `pre-push`：执行 `python scripts/run_gates.py --run-tests`，与 `.github/workflows/ci.yml` 保持同一入口。
- 本地推送前，根据本次改动范围补跑受影响的专项测试（如真实 API、打包产物、跨平台验证），不要假设窄范围 Hook 已覆盖全部风险。

## 6. 发布与上线检查清单

1. **产物即真相**：在干净环境中验证实际构建产物/安装包（而非仅在开发源码目录运行），确认所需资源与依赖声明完整。
2. **线上零停机迁移三步法**（涉及持久化 schema/数据格式变更时）：
   - 先扩展兼容（新增可选字段，确保新旧程序都能读写）；
   - 再让所有读者支持新格式并回填历史数据，之后开放新写入；
   - 最后待旧写入完全退场再收紧约束（如 `NOT NULL`）。
3. **可观测与可回退**：明确定义面向用户的可靠性指标（不仅检查进程存活，而检查端到端核心结果），并提前确认回退路径不会破坏已写入数据。
