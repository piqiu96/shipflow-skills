# 三档 Preset 与最小起步模板

`flow-init` 在落盘 `.ai/flow-profile.yaml` 与 `AGENTS.md` 时按目标形态选用以下对应模板。

---

## 1. `single-web`（单仓：接口 + Web UI）

```yaml
schema_version: 1
project: <project-name>
preset: single-web

topology:
  mode: single-repo

docs:
  spec: docs/spec.md
  delivery_mode: work-state
  redlines:
    - docs/redlines.md

ui:
  enabled: true
  dir: <web-dir>                  # 如 web/ 或 frontend/
  sample_page: null               # 常规迭代对齐的现成标杆页
  shared_components: null         # 公共组件目录
  proto_strategy: none            # none | retire-on-launch

evals:
  enabled: false

commands:
  test_unit: <unit-test-cmd>
  test_e2e: <e2e-cmd-or-null>
  lint: <lint-cmd-or-null>
  dev_up: <dev-up-cmd-or-null>
```

---

## 2. `single-agent`（单仓：Agent 运行时/脚本 + 可选可视化界面）

```yaml
schema_version: 1
project: <project-name>
preset: single-agent

topology:
  mode: single-repo

docs:
  spec: docs/spec.md
  delivery_mode: work-state
  redlines:
    - docs/redlines.md

ui:
  enabled: false                  # 有同仓可视化界面时改为 true
  dir: ui/
  sample_page: null
  proto_strategy: none

evals:
  enabled: true
  dir: evals/

commands:
  test_unit: <unit-test-cmd>
  test_eval: <eval-smoke-cmd>
  lint: <lint-cmd-or-null>
  dev_up: <dev-up-cmd-or-null>
```

---

## 3. `multi-repo`（多仓协同系统）

```yaml
schema_version: 1
project: <project-name>
preset: multi-repo

topology:
  mode: multi-repo
  repo_map: config/repository-map.yaml
  contract_map: config/contract-map.yaml

docs:
  product: docs/product/modules/
  specs: docs/engineering/specs/
  standards: docs/standards/
  delivery: delivery/active/
  delivery_mode: chg
  redlines:
    - docs/standards/coding/code-quality.md

ui:
  enabled: true
  proto_strategy: retire-on-launch

evals:
  enabled: false

commands:
  doc_check: <doc-check-cmd-or-null>
  worktree_cleanup: <cleanup-cmd-or-null>
```

---

## 4. 单仓薄入口 `AGENTS.md` 骨架

```markdown
# <Project Name> Agent Entry

本项目使用 `shipflow-skills`（`preset: <preset>`），适配配置见 `.ai/flow-profile.yaml`。

## 核心事实源
- 产品与架构事实：`docs/spec.md`
- 编码与安全红线：`docs/redlines.md`
- 临时交接单：`.ai/WORK_STATE.md`（Git 忽略）

## 日常分流（严禁小事大办）
- **L0（小 Bug / 文案样式 / 局部重构）**：直接走 `flow-debug` 或最小改动 + 单测，不改文档、不建任务单。
- **L1 / L2（新功能 / 跨前后端或核心能力变更）**：`flow-design` 对齐 `docs/spec.md` → `flow-plan` 拆执行单与三态 AC → `flow-execute` 分层实施 → `flow-verify` 端到端验证 → 新开干净会话 `flow-review` → 合入后 `flow-govern` 提纯回写。
```
