---
name: spec-interview
description: Clarify ambiguous Intent into a verifiable Spec (Decided / Forbidden / Undecided + MVP hypothesis) before writing implementation code.
---

# Spec Interview Skill

面向非平凡需求或新项目起步阶段：在 Agent 动手写代码并把未确认的猜测固化进实现之前，主动缩小 Intent → Spec 缺口。

## 触发时机

- 用户提出宽泛或带形容词的需求（如“做一个好用的工具”“加个记忆功能”）。
- 准备在 `docs/product-specs/` 新建规格或开启较大架构改动前。

## 执行步骤

1. **识别隐含选择**：通读需求，列出那些一旦猜错返工代价最高的决策（数据模型、事实来源、权限边界、失败恢复、兼容口径、外部依赖）。
2. **聚焦高杠杆追问**：一次只提 3–5 个最关键、可拍板的问题，每个问题给出默认建议与权衡，避免把细节琐事抛给用户。
3. **强制落盘三元契约**（使用 `docs/product-specs/_template.md`）：
   - **已决定（Decided）**：把模糊愿望改写成第三方可判定的验收标准（给定输入与产物即可验证）。
   - **明确禁止（Forbidden / Invariants）**：列出绝不能发生的非法状态、数据破坏或重复副作用。
   - **尚未决定（Undecided）**：把暂不拍板的问题显式留白，禁止实现时默认悄悄拍板。
4. **写明 MVP 假设与证伪标准**：明确第一版最小闭环验证什么假设、出现什么结果说明方向有误。

## 退出检查

- 是否所有高返工风险假设都已显式确认或标记在 `Undecided`？
- 是否每条核心要求都能落成可执行的测试、断言或人工可检查产物？
