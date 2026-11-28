.PHONY: validate test eval

validate: test eval

test:
	python3 -m unittest discover -s tests

eval:
	python3 -m ablate fixtures/prompt.md fixtures/cases.jsonl
