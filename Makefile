.PHONY: help verify test install check-install uninstall list

PYTHON ?= python3
TARGET ?= all
MODE ?= symlink

help: ## 显示 shipflow-skills 常用命令
	@awk 'BEGIN {FS = ":.*##"; printf "shipflow-skills 常用命令:\n\n"} /^[a-zA-Z0-9_-]+:.*?##/ { printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2 }' $(MAKEFILE_LIST)

verify: ## 运行套件静态门禁（frontmatter / 引用无断链 / 零业务硬编码 / 示例校验）
	$(PYTHON) scripts/verify_kit.py

test: ## 运行完整单元测试（verify_kit + install/check/uninstall 全链路）
	$(PYTHON) -m unittest discover -s tests -v

list: ## 列出本套件包含的所有 Skill
	$(PYTHON) scripts/install.py list

install: ## 安装 Skills 到本地客户端 (可指定 TARGET=claude|codex|agents|all MODE=symlink|copy)
	$(PYTHON) scripts/install.py install --target $(TARGET) --mode $(MODE)

check-install: ## 检查已安装 Skills 的一致性与漂移状态
	$(PYTHON) scripts/install.py check --target $(TARGET)

uninstall: ## 精准卸载由 shipflow-skills 安装的 Skills（不影响其他自定义 Skill）
	$(PYTHON) scripts/install.py uninstall --target $(TARGET)
