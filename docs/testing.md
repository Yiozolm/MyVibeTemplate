# Testing Strategy & Registry (Single Source of Truth)

本文件是仓库测试策略的**唯一事实来源（Single Source of Truth）**。下方注册表同时供开发者阅读、由 `scripts/run_gates.py --run-tests` 解析执行，并由 `testing_registry` 门禁与仓库文件做**双向核对**。

## 1. 测试注册表（Registry ↔ Repository 双向校验）

> 规则：
> 1. 表中每条 `Scope` 必须在仓库中匹配到实际测试文件（除非 `Metadata` 含 `optional`）。
> 2. 仓库 `tests/` 下的每个测试文件必须至少被表中一条 `Scope` 覆盖，防止新增测试悄悄脱管不跑。
> 3. 允许的 `Level`：`unit`、`module`、`integration`、`system`、`e2e`、`harness`、`eval`。

<!-- test-registry:start -->
| Scope | Level | Runner | Args | Metadata |
| --- | --- | --- | --- | --- |
| `tests/harness/**/test_*.py` | harness | `python` | `-m unittest discover -s tests/harness -p "test_*.py" -v` | `fast,offline,required` |
<!-- test-registry:end -->

新增业务测试套件时，请直接向此表追加条目，例如（启用 `uv` + `pytest` 后）：

- `` `tests/unit/**/test_*.py` | unit | `uv` | `run pytest tests/unit` | `fast,required` ``
- `` `tests/integration/**/test_*.py` | integration | `uv` | `run pytest tests/integration` | `isolated,required` ``
- `` `tests/e2e/**/test_*.py` | e2e | `uv` | `run pytest tests/e2e` | `slow,requires-env,optional` ``

## 2. 验证哲学与质量红线

- **区分 Fault → Error → Failure**：测试通过有区分力的输入触发隐藏缺陷（Fault → Error），运行时断言与不变量检查尽早把错误状态暴露为可观察失败（Error → Failure）。
- **每条测试必须包含断言（Arrange → Act → Assert）**：覆盖率高不等于正确；仅仅把代码执行一遍而没有校验核心结果的测试无效。
- **架构决定可测性**：优先把核心逻辑抽离为纯函数或显式状态转换，注入时钟、随机数与外部 I/O 边界，避免所有验证都退化成脆弱的整系统黑盒截图/重试。
- **回归测试必须先复现失败（Fail-to-Pass）**：修复 bug 时，新补的回归测试应在修复前明确失败、修复后稳定通过，且不破坏已有测试（Pass-to-Pass）。
- **验收门禁也要测失败路径**：新增或修改质量门禁时，必须用负例证明“门真的关得住”，而不是只看绿色对勾。

## 3. 测试方法选型指南

| 场景 | 推荐手段 | 说明 |
| --- | --- | --- |
| 规则条件组合、边界值 | 黑盒等价类、边界值、决策表、状态转换 | 先依据 Spec 写出预期结果再跑程序 |
| 协议、解析器、编解码不变量 | 基于性质的测试（Property-based） / Fuzzing | 表达普遍性质并保留最小化失败反例 |
| 参考实现或重构等价验证 | 差分测试（Differential） / 录制回放快照 | 固定模型或外部响应，避免测试结果随机漂移 |
| 外部服务异常与竞态 | 可控替身（Stub/Mock/Digital Twin） + 真实集成验收 | 替身覆盖超时/重复/乱序，最终仍须核验真实集成 |
| Prompt / Agent 行为对齐 | 隔离上下文评测集（`eval` 层级） | 遮住参考答案重跑，防止修好新问题却退化旧样例 |

## 4. 诚实报告原则

- 严禁通过删除断言、弱化测试条件、无差别抹平 snapshot 差异或降低覆盖门槛来让 CI 变绿。
- 因缺少密钥、网络或特定环境而未执行的测试，必须明确报告为 `SKIPPED` / 未运行及原因，不得写作“全部通过”。
- 测试之间必须隔离（不依赖固定端口、残留全局状态或脆弱 `sleep`），退出前等待异步任务与子进程完全清理。
