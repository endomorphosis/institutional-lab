PYTHON ?= python3

.PHONY: test python-test native-test lean-test examples

test: python-test native-test lean-test

python-test:
	$(PYTHON) -m unittest discover -s tests -v
	$(PYTHON) -m unittest discover -s empirical/tests -v
	$(PYTHON) -m unittest discover -s empirical/v18_exit_validation -v
	$(PYTHON) -m unittest discover -s native -p test_training.py -v

native-test:
	bash native/check.sh

lean-test:
	bash lean/check.sh
	bash formal_boundaries/check.sh

examples:
	$(PYTHON) -m institutional_lab.cli portfolio --output examples/portfolio_certificate.json
	$(PYTHON) -m institutional_lab.cli verify examples/portfolio_certificate.json
