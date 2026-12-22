SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.PHONY: build harness test-fast test-hdd test-menu test-copy test-recovery test-full release
build:
	python3 build-image.py
harness: build
	bash build-tests.sh
test-fast: harness
	python3 test-delete.py | tee delete.log
test-hdd: test-fast
	d=$$(mktemp -d); MFS_RESULTS=$$d python3 test-gap.py | tee gap.log; echo "HDI test logs $$d"
test-menu: harness
	d=$$(mktemp -d); MFS_UI_RESULTS=$$d python3 test-ui.py | tee ui.log; echo "UI test logs $$d"
test-copy: harness
	python3 test-copy.py | tee finalcopy.log
test-recovery:
	python3 test-recover.py | tee recovery.log
test-full: test-hdd test-menu test-copy test-recovery
release: test-full
	python3 -m zipfile -c Lab52.zip MFS-Pentagon-Lab-52.trd README.md image.json gap.log ui.log delete.log finalcopy.log recovery.log
	python3 -m zipfile -t Lab52.zip
