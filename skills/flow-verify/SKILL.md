---
name: flow-verify
description: 编码单测绿灯后、独立 Code Review 前的端到端验收。根据 .ai/flow-profile.yaml 自动激活 Web 浏览器交互走查/Playwright E2E、Agent Eval 行为回归，或纯后端集成冒烟。
---

# 端到端行为与实测验收（Flow Verify）

编译与单元测试通过不代表系统真正可用。本 Skill 在进入独立 Review 前，根据项目 `.ai/flow-profile.yaml` 的能力开关，执行真实运行态的行为验收。

---

## 1. 按项目 Profile 自动激活验证维度

读取 `.ai/flow-profile.yaml`（无配置文件时按改动涉及的层自动判断）：

| Profile 条件 | 激活的验证模块 | 必读按需清单 |
| :--- | :--- | :--- |
| **`ui.enabled: true`** 且触及前端/可视化页面 | **Web 交互走查 + Playwright E2E**（启动本地服务，验证读写回显、四态空/错/加载、标杆对齐与受控自动化 E2E） | [Web 走查与 E2E 清单](references/web-walkthrough.md) |
| **`evals.enabled: true`** 且触及 Agent Prompt / 工具 / 编排 / 安全阀门 | **Agent 行为回归 Eval + 安全与成本抽检**（跑 `commands.test_eval`，核查轨迹、拒答、防注入与循环熔断） | [Agent Eval 与安全验收清单](references/agent-eval.md) |
| **两者皆为 `false`**（纯后端 / CLI / 库） | **真实集成与契约冒烟**（跑通核心端到端命令、边界输入与错误码实测） | *(直接按执行单 AC 实测)* |

> 若同时开启了 `ui.enabled: true` 与 `evals.enabled: true`（如带可视化界面的 Personal Agent），两个维度按受影响范围分别验证，互不替代。

---

## 2. 执行纪律

- **拒绝只点 Happy Path**：必须对照执行单中的 `AC-1..N` 逐条实测**正常、异常与边界**场景。
- **沉淀确定性回归**：探索跑通的关键用户旅程或 Agent 故障边界，优先固化为仓库内确定性的 E2E `.spec.ts` 或 `evals/` 用例，避免每次重复手工探路。
- **外部副作用保护**：涉及真实外部平台或付费 API 时，必须使用隔离测试环境/测试账号并获用户明确授权，绝不向生产环境发起未授权写操作。

---

## 3. 结果处置与移交

- 发现缺陷：局部小问题当场修复并重跑受影响测试；多点调整则写入 `.ai/WORK_STATE.md` 交回 `flow-execute` 修正后复验。
- 全部通过后：将实际执行的走查路径、Eval / E2E 命令与真实退出码回填到执行单第 5 节（临时截图放 `/tmp` 用完即清），移交**干净新会话**运行 `flow-review`。
