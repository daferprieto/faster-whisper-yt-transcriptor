PY := $(shell scripts/env.sh 2>/dev/null)
CHECK = @test -n "$(PY)" || { printf 'no environment, run: make env\n' >&2; exit 1; }

.PHONY: env test doctor clean

env:
	scripts/env.sh --create

test:
	$(CHECK)
	$(PY) -m pytest

doctor:
	$(CHECK)
	$(PY) -m ytvtrans.cli doctor

clean:
	rm -rf .pytest_cache out
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
