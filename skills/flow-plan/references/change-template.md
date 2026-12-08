# 执行单与三态 AC 模板

根据 `.ai/flow-profile.yaml` 中的 `docs.delivery_mode` 选用对应模板，单份执行单建议控制在 **60 行以内**，确保单次上下文可完整交付。

---

## 模板 A：单仓轻量执行单（`.ai/WORK_STATE.md` 或单文件任务单）

```markdown
# 任务：<简明标题>

## 1. 目标与边界
- **交付结果**：一句话说明可验证的用户可见结果或技术目标。
- **明确不改（Out of Scope）**：列出严禁顺手触碰的相邻模块或未授权重构。
- **关联基线**：`docs/spec.md#相关章节`、`docs/redlines.md`

## 2. 契约、数据结构与锚点
- **接口/Schema/数据变更**：（明确字段、类型与约束；无则填“无”）
- **UI 标杆页 / Agent Eval 落点**：（按项目启用情况填写；无则填“无”）
- **实现红线**：（2～4 条硬约束）

## 3. 验收标准（AC：覆盖正常 / 异常 / 边界）
- [ ] **AC-1（正常）**：Given <前提>，When <动作>，Then <可观测结果>
- [ ] **AC-2（异常）**：Given <故障/越权/非法输入>，When <动作>，Then <错误码/文案/保护行为>
- [ ] **AC-3（边界）**：Given <并发/空态/重复/上限>，When <动作>，Then <兜底或拦截行为>

## 4. 按序执行任务（契约/接口 → 提供方 → 消费方）
- [ ] Task 1 (`契约 | 核心逻辑 | Agent行为 | UI | 外部协议`)：修改文件与目标，验证命令 `<cmd>`
- [ ] Task 2 (`...`)：修改文件与目标，验证命令 `<cmd>`

## 5. 执行期补充与验证证据（执行端回填）
- **执行期补充约束**：无
- **AC 与测试映射**：`AC-1 -> <测试名/命令> (exit 0)`
```

---

## 模板 B：多仓标准 CHG（`delivery/active/<CHG>/change.md`）

在模板 A 顶部增加多仓 YAML frontmatter，并在每个 Task 中标明所属仓库（`(<repo> | <驱动类型>)`）：

```yaml
---
id: CHG-YYYYMMDD-NNN
parent: delivery/milestones/M-xxx.md#锚点（独立单次变更填 none）
status: IMPLEMENTING
depends_on: []
affected_repos: [repo-a, repo-b]
risk: L | M | H
---
```
