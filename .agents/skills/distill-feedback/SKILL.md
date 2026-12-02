---
name: distill-feedback
description: Distill postmortems and recurring human corrections into regression tests, mechanical gates, or scoped skills without overfitting.
---

# Distill Feedback (RSI) Skill

把“反复踩坑与反复口头纠正”沉淀为可复用的工程资产（参考 GSE 2026 Lect 10 & Lab 3），同时严格防范“番茄炒蛋（不放蒜版）”式规则过拟合。

## 沉淀优先级（从最可靠到最弱）

1. **类型 / 断言 / 回归测试**：能由程序客观判定的错误，优先写进类型系统、边界断言或 `tests/` 回归用例。
2. **机械门禁（`scripts/gates/`）**：会跨文件反复出现的仓库级违规（命名、链接、预算、注册表漏登、禁止模式），写成带修复指引的 gate 脚本。
3. **按需 Skill 或专题文档**：属于搜索策略、判断标准或领域工作流的方法论，沉淀到 `.agents/skills/` 或 `docs/` 对应专题。
4. **根 `AGENTS.md`（最后手段）**：仅当规则跨全部任务稳定成立且无法被前 3 层表达时才允许加入，并遵守预算上限。

## 防过拟合检查（必做）

- **剥离偶发上下文**：这条纠正是不是仅在某个特定任务背景成立？若是，标明适用条件，不要泛化成全局禁令。
- **反例与回归核对**：若修改了提示词或 Skill，准备若干正反样例在隔离上下文中重跑，确认“治好今天的问题”没有让“昨天做对的场景”变差或输出变怪。
- **定期剪枝**：合并同类规则，删掉已被门禁覆盖或模型已稳定遵守的陈旧提示。
