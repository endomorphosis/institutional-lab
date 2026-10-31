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

# Byte verification only: never launches frozen scientific/recovery harnesses.
.PHONY: verify-history historical-tools-test check
verify-history:
	$(PYTHON) tools/verify_v15_reference.py
	$(PYTHON) tools/verify_snapshot.py
	$(PYTHON) tools/verify_v18_snapshot.py

historical-tools-test:
	cd history/frozen/institutional_lab_v15 && PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -B -m unittest discover -s tests -v
	cd history/frozen/institutional_lab_v15 && PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -B -m unittest validation.v15_resource_audit.check_preflight validation.v15_execution.test_dispatch -v

check: verify-history test historical-tools-test
