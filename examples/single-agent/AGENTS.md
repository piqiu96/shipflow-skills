# My Personal Agent Entry

本项目已接入 `shipflow-skills`（`preset: single-agent`），适配配置见 `.ai/flow-profile.yaml`。

## 项目事实源
- Agent 能力边界、工具清单与记忆协议：`docs/spec.md`
- 安全红线（路径沙箱 / 命令白名单 / 轨迹日志 / 循环与成本熔断）：`docs/redlines.md`
- 当前任务/返工交接：`.ai/WORK_STATE.md`（Git 忽略）

## 验证双轨纪律
- **确定性代码**（Tools、权限阀门、压缩、记账、状态机）：严格 TDD（`pytest tests/`）。
- **LLM 行为与 Prompt / 工具规划**：EDD 回归评测（`pytest evals/ -m smoke`）。
- **可视化界面**（`ui.enabled: true` 时）：`flow-verify` 做真实浏览器走查。
