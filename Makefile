.PHONY: lint test check-scripts-named

# Runs both, even if the first fails, so one run shows every problem.
# Calls `make`, not $(MAKE): make executes lines containing $(MAKE) even with -n.
lint:
	@rc=0; \
	pre-commit run --all-files || rc=1; \
	make --no-print-directory check-scripts-named || rc=1; \
	exit $$rc

# Hand-written because no linter checks that a file is mentioned in docs.
check-scripts-named:
	@git ls-files -- '*/scripts/*' | { rc=0; while read -r f; do \
		d=$${f%%/scripts/*}; [ -f "$$d/SKILL.md" ] || continue; \
		grep -qsF -- "$${f##*/}" "$$d/SKILL.md" "$$d"/references/*.md || { echo "$$f: not named in $$d/SKILL.md or $$d/references/*.md"; rc=1; }; \
	done; exit $$rc; }

test:
	@if [ -d tests ]; then python3 -m unittest discover -s tests; else echo "No tests/ directory, nothing to run."; fi
