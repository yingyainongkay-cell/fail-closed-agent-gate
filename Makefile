.PHONY: verify
verify:
	pytest tests/ -v --tb=short
