---
name: flow-init
description: 为新建或存量项目一键接入 shipflow-skills 工业级交付流。扫描仓库栈并按 single-web、single-agent 或 multi-repo 预设生成最小可运转骨架（AGENTS.md、.ai/flow-profile.yaml、docs/spec.md、docs/redlines.md）。
---

# 项目交付流初始化（Flow Init）

用最少文件让任何项目在几分钟内按工业级交付流运转起来，避免为每个新项目重复搭建 AI 协作机制。**绝不创建空目录树，只落盘当前真实需要的文件。**

---

## 1. 仓库扫描与 Preset 判定

先快速只读探测目标仓库根目录（不扫描全仓业务源码）：

1. **识别拓扑与栈**：
   - 存在多仓映射配置或明显多仓控制面结构 → 推荐 `multi-repo`；
   - 存在 LLM/Agent 运行时、Prompt、Tool 或 `evals/` 目录（含或不含可视化 UI）→ 推荐 `single-agent`；
   - 存在后端服务 + 前端 Web 目录（`web/`、`frontend/`、`client/` 或全栈框架）→ 推荐 `single-web`。
2. **自动提取现有命令**：从 `package.json`、`pyproject.toml`、`Makefile`、`go.mod`、`Cargo.toml` 识别真实的单测、Lint、E2E 与启动命令（未知项填 `null` 留待补充，严禁编造命令）。
3. **一次确认**：将推荐的 `preset`、探测到的目录与命令、待生成文件清单汇总为 1 轮确认发给用户；存量文件（如已有 `AGENTS.md`）默认增量合并、不粗暴覆盖。

---

## 2. 按 Preset 生成最小起步骨架

确认后，按需查阅 [三档 Preset 与模板](references/presets.md) 落盘最小文件集：

- **单仓模式（`single-web` / `single-agent`）** 仅生成 4 个文件：
  1. `AGENTS.md`：薄入口（项目定位、唯一事实源链接、自然语言分流路由与常用命令）；
  2. `.ai/flow-profile.yaml`：约 15～25 行适配声明（拓扑、路径、UI/Eval 开关、命令与红线挂载点）；
  3. `docs/spec.md`：初始单一静态事实源（先 1 份活文档，超过 ~300 行或 ≥3 个独立业务域时再拆目录）；
  4. `docs/redlines.md`：本仓编码与安全红线（`single-agent` 必须载入 [Agent 默认安全红线](references/agent-redlines.md) 作为基线）。
- **多仓模式（`multi-repo`）**：优先复用既有 `docs/` 与仓库映射，仅补齐 `.ai/flow-profile.yaml` 并把既有红线文档挂载进 `docs.redlines`。
- **Git 忽略补齐**：检查 `.gitignore`，确保 `.ai/WORK_STATE.md` 已被忽略。

---

## 3. 初始化完成回执

输出简明清单：
1. 生成/更新的文件列表与所选 `preset`；
2. 已自动识别的验证命令与仍需用户手工填入的 `null` 项；
3. 提示用户下一步可直接按自然语言提出首个需求或缺陷，正式启动研发流。
