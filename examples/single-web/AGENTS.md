# My Web App Agent Entry

本项目已接入 `shipflow-skills`（`preset: single-web`），适配配置见 `.ai/flow-profile.yaml`。

## 项目事实源
- 产品与核心架构事实：`docs/spec.md`
- 编码、UI 与安全红线：`docs/redlines.md`
- 当前任务/返工交接：`.ai/WORK_STATE.md`（Git 忽略）

## 日常路由（严禁小事大办）
- **小 Bug / 样式文案微调（L0）**：直接走 `flow-debug` 或最小修复 + 单测，不改文档、不建任务单。
- **新功能 / 跨前后端改动（L1 / L2）**：先对齐 `docs/spec.md`（`flow-design`）→ 写入 `.ai/WORK_STATE.md` 或任务单（`flow-plan`）→ 按 `共享 Schema -> 后端 TDD -> 前端样板+Playwright` 执行（`flow-execute` / `flow-verify`）→ 新开干净会话 `flow-review` → 合入后 `flow-govern` 提纯回写。
