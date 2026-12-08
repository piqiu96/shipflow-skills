# shipflow-skills 设计初稿（v0.1 Draft）

> **Tagline**: *Industrial-grade delivery skills for AI coding agents — skip rebuilding dev workflows from scratch and get any new project shipping fast.*
>
> **定位**：面向 AI Coding Agent（Claude Code / Codex / Gemini / Cursor 等）的开源**工业级交付 Skill 套件**。把多仓生产项目沉淀出的研发治理机制一次性封装为通用底座，让开发者在开启任何新项目（Web 应用、Personal Agent、多仓系统）时，**无需重复搭建 `AGENTS.md`、流程规范、交接模板与验证门禁**，安装后几分钟即可按工业级流水线快速运转起来，专注业务本身。
>
> **状态**：初稿归档（Draft）。用于留存核心架构、当前折中与遗留 TODO，等待首个单仓项目（Personal Agent）实战抽离与迭代。

---

## 1. 核心设计哲学

1. **零重复建制，不降交付底线**：
   - 目标不是为了“快”而放弃规范，而是**把工业级交付机制做成即插即用的基础设施**；
   - 全局安装一次，新项目零拷贝；通过 `flow-init` 1 分钟生成最小可运转骨架（`AGENTS.md` + `.ai/flow-profile.yaml` + `docs/spec.md` + `docs/redlines.md`），立刻进入高确定性交付状态。
2. **混合驱动，按任务性质分流**：
   - 上游用 **轻量 SDD（规格与契约驱动）** 锁意图、边界与硬规则；
   - 执行层按 5 类任务精准选驱动：**契约 Contract-First / 后端与核心逻辑 TDD / Agent 非确定性行为 EDD（Eval 驱动） / UI 样板锚定 + BDD 走查 / 外部协议 Spike 夹具 → TDD**；
   - 验收层用 **端到端验证（`flow-verify`）+ 独立干净会话审查（`flow-review`）** 阻断假完成；
   - 收口层用 **10 秒法则事实提纯 + 施工单销毁（`flow-govern`）** 防止文档腐化。
3. **三层解耦：动词做 Skill，名词做 Reference / Profile**：
   - **Layer 1（Core）**：`shipflow-skills` 仅保留 8 个生命周期动词 Skill；通用质检标尺（PRD 红线、架构 Spec 清单、Web/Agent 验收清单）作为三层渐进披露的 `references/` 内聚在对应 Skill 内部，不单设顶层 `prd-spec / arch-spec / design-spec` Skill，避免路由冲突；
   - **Layer 2（Profile）**：项目根目录的 `.ai/flow-profile.yaml` 用 15~30 行声明拓扑、路径、命令与红线挂载点；
   - **Layer 3（Domain）**：项目特有业务红线与领域专属 Skill 留在各业务仓，保持单一事实源。

---

## 2. 仓库目录结构与开箱体验

```text
shipflow-skills/
├── README.md                           # 30 秒看懂定位、3 步上手、3 档 Preset 对比图
├── DESIGN.md                           # 本初稿演进为架构设计文档
├── LICENSE                             # 开源协议（建议 MIT / Apache-2.0）
├── scripts/
│   ├── install.py                      # 一键安装/软链至 ~/.claude/skills、~/.codex/skills 等
│   └── verify_kit.py                   # 静态门禁：零业务词硬编码、frontmatter 合法、references 无断链
├── examples/                           # 最小可运行配置样例（P1 补齐）
│   ├── single-web/
│   ├── single-agent/
│   └── multi-repo/
└── skills/
    ├── flow-init/
    │   ├── SKILL.md                    # 扫描仓库栈，按 Preset 1 分钟生成最小可运转骨架
    │   └── references/
    │       ├── presets.md              # single-web / single-agent / multi-repo 完整模板
    │       └── agent-redlines.md       # Personal Agent 默认安全与成本红线模板
    ├── flow-design/
    │   ├── SKILL.md                    # Grill & Spike + PRD 硬红线 + 样板/原型锚定 + Human Gate
    │   └── references/
    │       └── prd-rubric.md           # PRD 违反即返工硬规则与自检清单
    ├── flow-plan/
    │   ├── SKILL.md                    # L0/L1/L2 分流 + 架构预检 + 执行单 & 三态 AC
    │   └── references/
    │       ├── arch-spec-rubric.md     # 工程 Spec 通用质检清单（数据/并发/兼容/回滚）
    │       └── change-template.md      # 多仓 change.md 与单仓轻量任务单模板
    ├── flow-execute/
    │   └── SKILL.md                    # 接单门禁 + 5 类任务分层驱动矩阵 + 执行期文档冻结 + AC 映射回填
    ├── flow-debug/
    │   └── SKILL.md                    # L0 科学排错（红灯复现 -> 溯源 -> 最小修复 -> 同类隐患）
    ├── flow-verify/
    │   ├── SKILL.md                    # 按 Profile 自动激活 Web 走查/E2E、Agent Eval 或 API 冒烟
    │   └── references/
    │       ├── web-walkthrough.md      # 四态空/错/加载/回显/布局走查清单
    │       └── agent-eval.md           # Agent 行为回归、防注入、轨迹与成本验收清单
    ├── flow-review/
    │   └── SKILL.md                    # 强制独立干净会话 5 维审查 + 动态加载项目 redlines
    └── flow-govern/
        └── SKILL.md                    # 10 秒法则事实提纯回写 + 销毁施工单/Worktree + doc_check
```

### 用户 3 步快速运转体验（README 首页目标形态）

1. **全局安装一次**（支持 Claude Code / Codex / Antigravity 等）：
   ```bash
   git clone https://github.com/<owner>/shipflow-skills.git
   python3 shipflow-skills/scripts/install.py --target all
   ```
2. **在新项目运行 `flow-init`**（1 分钟接入，自动识别技术栈与命令）：
   - 对 AI 说：“使用 `flow-init` 按 `single-web`（或 `single-agent` / `multi-repo`）初始化本项目研发流”。
   - 自动生成 `AGENTS.md`、`.ai/flow-profile.yaml`、`docs/spec.md`、`docs/redlines.md`。
3. **直接按自然语言开发**：
   - 不必背诵 8 个 Skill 名，`AGENTS.md` 内置轻量触发路由：聊新功能自动走设计/拆单与人工确认、修 Bug 自动走 L0 科学排错、开干自动走分层驱动与验证、合入前自动提示独立会话 Review。

---

## 3. 8 个核心 Skill 规格初稿

| Skill | 触发时机 | 核心输入 | 核心产出 / 门禁 | 单仓自动裁剪行为 |
| :--- | :--- | :--- | :--- | :--- |
| **`flow-init`** | 新建或存量项目首次接入 | 仓库目录扫描 + 用户确认 Preset | `AGENTS.md`、`.ai/flow-profile.yaml`、`docs/spec.md`、`docs/redlines.md` | 仅建 3~4 个文件，不建空目录树 |
| **`flow-design`** | 需求模糊、0→1 新模块、复杂交互改版 | 现有 `docs/spec.md` 或模块 PRD | 无歧义业务规则 + 视觉样板/原型锚点 + **Human Gate 显式三项汇报** | 初期原位更新 `docs/spec.md`，不另建独立需求文档 |
| **`flow-plan`** | 已澄清需求拆解执行单 | 设计结论 + `flow-profile.yaml` | 判级 L0/L1/L2；产出含 **明确不改** 与 **正常/异常/边界 AC** 的执行单 | L0/小 L1 直接写 `.ai/WORK_STATE.md`；关闭 `LEDGER` 与 `Milestone` |
| **`flow-execute`** | 正式编码或返工执行 | `change.md` 或 `.ai/WORK_STATE.md` | 按 `契约/接口 → 提供方 → 消费方` 与 **5 类驱动矩阵** 实施；回填 `AC ↔ 测试` | 自动忽略多仓 `repo_map` 与 Worktree 逻辑 |
| **`flow-debug`** | 报错、回归失败、未知根因 Bug | 报错栈/日志 + 目标代码 | 失败单测或失败 Eval（Red）→ 根因修复（Green）→ 同类排查 | 全程零文档税 |
| **`flow-verify`** | 编码与单测绿灯后、Review 前 | `flow-profile.yaml` 启用的验证维度 | Web 交互走查/Playwright E2E，和/或 Agent `evals/` 回归与轨迹成本核验 | `ui.enabled: false` 自动跳过浏览器；`evals.enabled: false` 跳过 Eval |
| **`flow-review`** | 验证通过后，**必须新会话/只读子 Agent** | `git diff` + 执行单 + 项目 `redlines` | 五维审查（越界 / AC 真实性 / 契约兼容 / 项目红线 / 质量）→ `BLOCKER/MAJOR/NIT` | 自动从 `flow-profile.yaml` 动态挂载本仓 `redlines` |
| **`flow-govern`** | 合入主分支后收口 | 本次 Diff + 执行单补充栏 | 10 秒法则回写静态事实源 + 销毁临时单 + 跑 `doc_check` | 单仓 30 秒极简收口，只更新 `docs/spec.md` 并清空 `WORK_STATE.md` |

### `flow-execute` 5 类任务分层驱动矩阵

| 任务类型 | 驱动模式 | 核心闭环 |
| :--- | :--- | :--- |
| **契约 / Schema / 数据迁移** | **SDD（Contract-First）** | 先改共享契约/OpenAPI/Schema 并跑校验与类型生成 → 再实现提供方与消费方 |
| **后端状态机 / 权限 / 并发 / Agent 确定性底座** | **严格 TDD** | 先按 `AC` 写失败单测（Red：覆盖正常/异常/边界）→ 最小实现（Green）→ 全量回归 |
| **Agent Prompt / Skill 加载 / 工具编排** | **EDD（Eval 驱动）** | 先在 `evals/` 增补回归场景（正常/反问/注入拦截/容错）→ 调优 Prompt/逻辑 → 跑通 Eval 冒烟 |
| **Web UI / 可视化观测面板** | **样板锚定 + 逻辑 TDD + BDD 走查** | 纯逻辑 Store/Helper 跑 TDD；页面对齐标杆页与公共组件，交互四态交给 `flow-verify`（Playwright） |
| **第三方平台协议适配** | **Spike 夹具 → TDD** | 先采脱敏实测样本写入 Fixture 夹具 → 基于夹具写拦截红灯单测 → 实现跑绿 |

---

## 4. 项目适配协议：`.ai/flow-profile.yaml` 草案

通用 `flow-*` 启动时读取项目根目录 `.ai/flow-profile.yaml`；若不存在，默认按 `single-web` 且关闭 `ui` / `evals` 的极简模式降级运行。

### 4.1 协议字段全集

```yaml
schema_version: 1
project: <project-name>
preset: single-web | single-agent | multi-repo

topology:
  mode: single-repo | multi-repo
  repo_map: null                   # multi-repo 时指向 config/repository-map.yaml
  contract_map: null               # multi-repo 时指向 config/contract-map.yaml

docs:
  spec: docs/spec.md               # 单仓活文档路径（或 multi-repo 下的产品/工程目录映射）
  delivery_mode: work-state | chg  # work-state（单仓轻量）| chg（多仓 delivery/active/）
  redlines:
    - docs/redlines.md             # 动态挂载给 flow-plan 与 flow-review 的项目专属红线

ui:
  enabled: false                   # false 时 flow-verify 自动跳过浏览器走查
  dir: web/
  sample_page: null                # 常规迭代视觉标杆页
  shared_components: null
  proto_strategy: none             # none | retire-on-launch

evals:
  enabled: false                   # true 时激活 flow-execute EDD 行与 flow-verify Agent 验收
  dir: evals/

commands:
  test_unit: null                  # 确定性单测命令
  test_eval: null                  # Agent Eval 冒烟命令
  test_e2e: null                   # Playwright / 端到端命令
  lint: null
  dev_up: null
  doc_check: null
  worktree_cleanup: null
```

### 4.2 三档工业级 Preset 示例

#### Preset A：`single-web`（单仓：接口 + Web UI）
```yaml
preset: single-web
docs:
  spec: docs/spec.md
  redlines: [docs/redlines.md]
ui:
  enabled: true
  dir: web/
  sample_page: web/src/pages/MainView.vue
commands:
  test_unit: pytest server/tests && npm --prefix web test
  test_e2e: npx playwright test
  dev_up: ./scripts/dev.sh
```

#### Preset B：`single-agent`（单仓：Agent 脚本/运行时 + 可选可视化界面）
```yaml
preset: single-agent
docs:
  spec: docs/spec.md
  redlines: [docs/redlines.md]     # 默认由 flow-init 注入 4 条安全底线：路径沙箱/命令白名单/轨迹日志/循环与成本熔断
ui:
  enabled: true                    # 纯脚本期设 false，加可视化面板后改 true
  dir: ui/
evals:
  enabled: true
  dir: evals/
commands:
  test_unit: pytest tests/
  test_eval: pytest evals/ -m smoke
  dev_up: uv run python -m app.ui
```

#### Preset C：`multi-repo`（多仓协同，如 WT Media）
```yaml
preset: multi-repo
topology:
  mode: multi-repo
  repo_map: config/repository-map.yaml
  contract_map: config/contract-map.yaml
docs:
  delivery_mode: chg
  redlines:
    - docs/standards/coding/code-quality.md
    - docs/standards/frontend/README.md
    - docs/contracts/compatibility-policy.md
    - docs/engineering/architecture/system-architecture.md
ui:
  enabled: true
  proto_strategy: retire-on-launch
commands:
  doc_check: python3 scripts/docs/check.py
  worktree_cleanup: python3 scripts/wt.py chg remove {chg_id}
```

---

## 5. 当前折中与刻意取舍（Trade-offs）

1. **暂不抽象 `flow-release`**：
   - *原因*：多仓客户端发版（不可变 Tag + Manifest + DMG/EXE）与单仓项目发版（`uv` / Docker / 本地直跑）差异极大，强抽只会变成空壳。
   - *折中*：发版留在各业务仓做成项目专属 Skill，待 ≥3 个项目出现共性发版模式后再决定是否纳入。
2. **不拆独立顶层 `prd-spec / arch-spec / design-spec` Skill**：
   - *原因*：通用 Coding Agent 缺少代码层阶段阀门，顶层 Skill 过多易导致路由冲突或漏调，且易与项目 `docs/standards/` 产生双事实源。
   - *折中*：通用质检红线下沉为 `flow-design` / `flow-plan` 的按需 `references/*-rubric.md`。
3. **用「薄 `AGENTS.md` 自然语言路由 + Profile 声明」替代自研 Python 阶段状态机外壳**：
   - *原因*：用户直接使用 Claude Code / Codex / Antigravity 等原生环境，若额外要求运行外挂状态机外壳会显著抬高接入门槛。
   - *折中*：以轻微牺牲“代码级强拦跳步”为代价，换取零外部运行时依赖、跨 AI 客户端通用和极低上手成本（用 Human Gate 显式确认汇报弥补）。
4. **单仓默认 1 份 `docs/spec.md` 起步**：
   - *原因*：初期即铺设 `docs/product/` + `docs/engineering/specs/` 多层目录容易产生空文件负担。
   - *折中*：先单文件原位演进，约定当 `docs/spec.md` 超过 ~300 行或出现 3 个以上独立业务域时，再由 `flow-govern` 拆为目录。
5. **Agent 行为验证暂采用轻量本地 `evals/` 冒烟集**：
   - *原因*：避免引入重型第三方 Eval 平台，先用固定输入/Mock 工具/核心安全断言跑通最小回归闭环。

---

## 6. 遗留 TODO 与演进路线图

### P0｜抽离落地前必须完成（启动 Personal Agent 同步实现）
- [ ] **编写 8 个 `skills/flow-*/SKILL.md` 完整正文**：剥离全部业务词与路径硬编码，统一改读 `.ai/flow-profile.yaml` 插槽。
- [ ] **补齐 6 份内置按需 `references/`**：
  - `flow-init/references/presets.md`、`agent-redlines.md`
  - `flow-design/references/prd-rubric.md`
  - `flow-plan/references/arch-spec-rubric.md`、`change-template.md`
  - `flow-verify/references/web-walkthrough.md`、`agent-eval.md`
- [ ] **实现 `scripts/verify_kit.py`**：静态门禁校验 frontmatter、包内 `references/` 断链，并内置禁词扫描（确保零单项目业务硬编码）。
- [ ] **实现 `scripts/install.py`**：支持 `--target claude|codex|all` 一键软链或同步安装，支持 `--check` 与 `--prune`。
- [ ] **定义 `flow-init` 自动探测规则**：从 `package.json` / `pyproject.toml` / `go.mod` / 目录树自动推断 `preset` 与默认 `commands`。

### P1｜Personal Agent 首个完整闭环后校准（面向开源打磨）
- [ ] **校准 `single-agent` 的 EDD（Eval）实操粒度**：验证 Mock LLM vs 低成本小模型在 `evals/` 中的速度、稳定性与成本平衡。
- [ ] **统一 `AC`（验收标准）书写格式**：在实战后拍板固定为单行 `Given/When/Then` 还是更轻量的「正常/异常/边界」编号条目。
- [ ] **收口多仓 CHG 状态枚举一致性**：明确新落盘 `change.md` 的初始状态是 `PLANNED` 还是 `IMPLEMENTING`，确保与多仓校验脚本对齐。
- [ ] **验证跨模型交接在单仓的顺滑度**：测试设计端写入 `.ai/WORK_STATE.md` 后，执行端一句话接单是否零摩擦。
- [ ] **补齐 `examples/` 与中英双语 `README.md`**：提供 `single-web` / `single-agent` / `multi-repo` 三个最小可对照样例与 30 秒上手流程图，并确认开源 `LICENSE`。

### P2｜≥ 3 个真实项目或外部用户接入后再评估
- [ ] **评估打包为标准 Agent Plugin / Marketplace 发布**：支持原生插件市场一键安装与版本升级，替代手跑 `install.py`。
- [ ] **评估多仓通用脚手架抽象**：视需求决定是否将多仓 Worktree/CHG 管理能力抽为独立轻量 CLI。
- [ ] **评估 `flow-release` 共性**：仅在多个项目出现稳定发版共性时再抽象为可选第 9 个 Skill。
- [ ] **评估多 Agent / Subagent 并行审查模板**：在 `flow-execute` / `flow-review` 中沉淀跨客户端通用的只读审查提示模板。
