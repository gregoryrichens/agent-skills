.PHONY: lint test check-scripts-named

lint:
	@pre-commit run --all-files

# Hand-written because no linter checks that a file is mentioned in docs.
check-scripts-named:
	@git ls-files -- '*/scripts/*' | { rc=0; while read -r f; do \
		d=$${f%%/scripts/*}; [ -f "$$d/SKILL.md" ] || continue; \
		grep -qsF -- "$${f##*/}" "$$d/SKILL.md" "$$d"/references/*.md || { echo "$$f: not named in $$d/SKILL.md or $$d/references/*.md"; rc=1; }; \
	done; exit $$rc; }

test:
	@python3 -m unittest discover -s tests
