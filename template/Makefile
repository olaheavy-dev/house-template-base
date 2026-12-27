# Owned by house-template-base. Stack layers don't edit this file: each adds mk/<layer>.mk, which
# appends its targets to these lists. `make help` lists every target.
#   INSTALLS     run by `make install`
#   CHECKS       run by `make check`, which CI runs
#   FAST_CHECKS  lint, format and type checks only, no tests: `make check-quick` (the agent stop hook)
#   FAST_TESTS   the tests: `make check-fast` runs check-quick, then these (the pre-push hook)

SHELL := bash
.SHELLFLAGS := -eu -o pipefail -c
.DEFAULT_GOAL := help
MAKEFLAGS += --no-builtin-rules

PRE_COMMIT_VERSION := 4.7.0
COPIER_VERSION := 9.19.1

INSTALLS := install-base
CHECKS := check-base
FAST_CHECKS :=
FAST_TESTS :=

-include mk/*.mk

.PHONY: help install check check-quick check-fast install-base check-base repo-settings template-status

help: ## List every target
	@grep -hE '^[a-zA-Z0-9_-]+:.*## ' Makefile $(wildcard mk/*.mk) | sort | awk -F':.*## ' '{printf "  %-20s %s\n", $$1, $$2}'

install: $(INSTALLS) ## Install toolchains, dependencies and git hooks

check: $(CHECKS) ## Everything CI runs

check-quick: $(FAST_CHECKS) ## Lint, format and type checks only: run by the agent stop hook
	@echo "check-quick: ok"

# The quick checks finish before the tests start, and the tests run one at a time, even under make -j.
# Before GNU Make 4.4, .NOTPARALLEL with a target turns -j off for every target.
.NOTPARALLEL: check-fast
check-fast: check-quick $(FAST_TESTS) ## check-quick, then the tests each stack layer lists in FAST_TESTS: run by the pre-push hook and agents before a push
	@$(if $(strip $(FAST_TESTS)),:,echo "check-fast: no tests ran (no layer lists any in FAST_TESTS)")
	@echo "check-fast: ok"

install-base: ## Install pre-commit and the git hooks
	uv tool install --upgrade "pre-commit==$(PRE_COMMIT_VERSION)"
	pre-commit install

check-base: ## Repository hygiene, secret scan and workflow lint on every file
	@# no-commit-to-branch guards commits, not checks: skip it so make check passes on main (CI)
	SKIP=no-commit-to-branch pre-commit run --all-files

repo-settings: ## Apply rulesets and security settings to the GitHub repository (owner only)
	tools/apply-repo-settings.sh

template-status: ## Show whether each template layer has a newer version
	@for f in .copier-answers.*.yml; do \
		printf "%s: " "$$f"; \
		if uvx "copier==$(COPIER_VERSION)" check-update --quiet --answers-file "$$f"; then echo "up to date"; \
		else status=$$?; if [ $$status -eq 2 ]; then echo "update available"; else echo "check failed ($$status)"; fi; fi; \
	done
