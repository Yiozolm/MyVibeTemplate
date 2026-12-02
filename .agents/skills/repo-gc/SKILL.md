---
name: repo-gc
description: Clean up AI slop, stale docs, duplicated logic, and run architectural change-drills to verify modification locality.
---

# Repository Garbage Collection Skill

应对生成式开发中的“熵增与 AI Slop 化”：定期清理不良模式扩散，避免下一轮 Agent 以混乱代码为上下文继续复制坏结构。

## 触发时机

- 完成一个里程碑或合并多次快速迭代 PR 后。
- 发现修改一个小需求需要同步改很多文件、或文档/规则越来越臃肿时。

## 执行步骤

1. **文档与规则审计**：
   - 运行 `python scripts/run_gates.py --run-tests` 检查文档预算、失效链接、过期活跃计划与卫生问题。
   - 检查根 `AGENTS.md` 与专题文档是否有过时、重复或只针对单次偶发问题的零碎禁令；能用代码/测试/门禁强制的规则移出散文。
   - 检查 `docs/exec-plans/active/` 是否残留已完成或长期停滞的计划，按状态归档。
2. **代码与边界清理**：
   - 查找跨文件复制粘贴的重复逻辑、死代码、未使用的导出或配置项、以及散落的 `FIXME`/`TODO`/`XXX`。
   - 检查派生状态是否被误当成独立事实多处写入，能否回归单一事实来源。
3. **架构变更演练（Change Drill，可选）**：
   - 设想 1–2 个最可能到来的真实需求变化（例如新增一种输出格式/存储后端/输入源），推演或隔离分支试改：它会波及多少模块？打破哪些假设？
   - 若暴露严重局部性缺陷，在 `docs/decisions/proposed/` 提出重构 RFC，而不是继续打补丁。

## 纪律

- 每次 GC 提交保持小步、原子、可单独回退，并用测试证明对外行为未退化。
