# shipflow-skills

> **Industrial-grade delivery skills for AI coding agents — skip rebuilding dev workflows from scratch and get any new project shipping fast.**

面向 AI Coding Agent（Claude Code / Codex / Cursor / Antigravity 等）的开源**工业级研发交付 Skill 套件**。

把多仓生产项目踩坑沉淀出的研发治理机制一次性封装为通用底座：以后开启任何新项目（单仓 Web、单仓 Personal Agent、或多仓协同系统），**无需从零搭建 `AGENTS.md`、流程规范、交接模板与审查红线**——全局安装一次、在新项目跑 1 次 `flow-init`，几分钟内即可按工业级流水线高速运转起来。

---

## 核心特性

- **零重复建制，不降交付底线**：全局安装一次，业务仓零拷贝；单仓项目仅需 3～4 个最小文件即可开跑，复杂多仓无缝启用契约锁与 Worktree。
- **混合驱动，拒绝一刀切**：上游用轻量 **SDD（规格/契约驱动）** 锁意图与硬红线；执行层按 5 类任务精准分流（**Contract-First / 严格 TDD / Agent Eval 驱动 EDD / UI 样板+BDD / 外部协议 Spike→TDD**）。
- **三层解耦，零事实源分裂**：
  - `shipflow-skills`（Core）：8 个正交生命周期动词 Skill + 按需披露的通用质检清单；
  - `<project>/.ai/flow-profile.yaml`（Profile）：15 行声明本项目拓扑、命令、UI/Eval 开关与红线挂载点；
  - `<project>/docs/`（Domain）：项目特有业务规则与红线留在各业务仓自身。
- **开箱适配三档 Preset**：`single-web`（单仓接口+Web UI）、`single-agent`（单仓 Agent 脚本/运行时+可选可视化界面+`evals/`）、`multi-repo`（多仓协同）。

---

## 3 步快速上手

### 第 1 步：全局安装一次

```bash
git clone https://github.com/<your-username>/shipflow-skills.git
cd shipflow-skills

# 默认以软链模式安装到 Claude Code / Codex / ~/.agents/skills
python3 scripts/install.py install --target all

# 或仅安装到指定客户端（支持 claude | codex | agents | all，或 --dest <自定义路径>）
python3 scripts/install.py install --target claude
```

> 软链模式（默认）下，以后 `git pull` 更新 `shipflow-skills` 后全机项目即时生效；如需锁定独立副本可使用 `--mode copy`。

### 第 2 步：在目标项目运行 `flow-init`（1 分钟接入）

进入任意新项目或存量项目，对你的 AI Coding Agent 说：

> “使用 `flow-init` 按 `single-web`（或 `single-agent` / `multi-repo`）初始化本项目研发流。”

`flow-init` 会自动扫描仓库技术栈与测试命令，生成最小可运转骨架：
- `AGENTS.md`（薄入口 + 自然语言路由习惯 + 本仓命令）
- `.ai/flow-profile.yaml`（约 15 行适配配置）
- `docs/spec.md`（初始单一事实源活文档）
- `docs/redlines.md`（本仓编码/安全红线，供 `flow-review` 自动挂载）

### 第 3 步：直接按自然语言开发

日常无需死记 8 个 Skill 名称，按习惯表达即可自动分流：
- **聊新想法 / 复杂功能** → 触发 `flow-design`（脑爆拷问 + PRD 红线 + 人工确认门禁）→ `flow-plan`（拆执行单 + 三态 AC）
- **修 Bug / 小优化（L0）** → 触发 `flow-debug`（零文档税，先写失败测试/Eval 复现再根因修复）
- **确认开干** → 触发 `flow-execute`（5 类分层驱动 + 文档冻结）→ `flow-verify`（Web 走查/E2E 或 Agent Eval 回归）→ 新开干净会话 `flow-review` → 合入后 `flow-govern` 10 秒提纯收口

---

## 8 个核心 Skill 一览

| Skill | 阶段 | 职责 | 内置按需资源（三层披露） |
| :--- | :--- | :--- | :--- |
| **`flow-init`** | 初始化 | 扫描仓库并按 Preset 生成最小起步骨架 | `presets.md`, `agent-redlines.md` |
| **`flow-design`** | 设计澄清 | 脑爆拷问、15 分钟探针、PRD 硬红线与 Human Gate 汇报 | `prd-rubric.md` |
| **`flow-plan`** | 规划拆单 | L0/L1/L2 分流、工程 Spec 自检、单文件任务单与三态 `AC` | `arch-spec-rubric.md`, `change-template.md` |
| **`flow-execute`** | 编码执行 | 接单门禁、5 类任务分层驱动（SDD/TDD/EDD/BDD）与文档冻结 | *(内联精简)* |
| **`flow-debug`** | 快速排错 | L0 四步科学排错（红灯复现 → 溯源 → 最小修 → 同类查） | *(超轻零负担)* |
| **`flow-verify`** | 端到端验证 | 按 Profile 自动激活 Web 浏览器走查/E2E、Agent Eval 或 API 冒烟 | `web-walkthrough.md`, `agent-eval.md` |
| **`flow-review`** | 独立审查 | 强制干净会话/只读子 Agent 五维审 Diff + 动态加载项目红线 | *(动态读项目 Profile)* |
| **`flow-govern`** | 收口治理 | 10 秒法则事实提纯回写、销毁临时单/Worktree 与静态校验 | *(内联精简)* |

---

## 三档预设与示例

仓库 [`examples/`](examples/) 提供了开箱可对照的最小配置样例：

| Preset | 适用形态 | 典型验证闭环 | 示例 |
| :--- | :--- | :--- | :--- |
| **`single-web`** | 单仓：后端 API + Web UI | 共享 Schema → 后端 TDD → 前端样板对齐 + Playwright 走查 | [`examples/single-web/`](examples/single-web/) |
| **`single-agent`** | 单仓：Agent 运行时/脚本 + 可选可视化面板 | 底座/权限阀门 TDD + Prompt/工具编排 EDD（`evals/`）+ 可选 UI 走查 | [`examples/single-agent/`](examples/single-agent/) |
| **`multi-repo`** | 多仓协同系统（跨端/客户端/独立控制面） | Contract → Provider → Consumer + Worktree 隔离 + 跨仓兼容审查 | [`examples/multi-repo/`](examples/multi-repo/) |

> **零配置降级**：即使项目尚未创建 `.ai/flow-profile.yaml`，`flow-*` 也会自动按「单仓极简模式」运行，不强制引入多仓脚手架。

---

## 常用维护命令

本仓库所有脚本仅依赖 **Python 3.10+ 标准库**，零第三方依赖：

```bash
make verify          # 静态门禁：校验 frontmatter、references 断链、禁词防泄露与示例合法性
make test            # 运行套件单元测试（覆盖 verify_kit 与 install/check/uninstall 全链路）
make install         # 默认软链安装到 all 目标（claude + codex + agents）
make check-install   # 检查已安装目标是否存在断链或漂移
make uninstall       # 仅精准卸载由 shipflow-skills 管理的 flow-*，绝不误伤其他 Skill
```

更多架构决策、当前折中取舍与演进路线图请见 [`DESIGN.md`](DESIGN.md)。

---

## License

[MIT](LICENSE)
