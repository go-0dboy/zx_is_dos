SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.PHONY: build harness test-fast test-hdd test-menu test-full release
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
test-full: test-hdd test-menu
release: test-full
	python3 -m zipfile -c Lab51.zip MFS-Pentagon-Lab-51-guard.trd README.md image.json gap.log ui.log delete.log
	python3 -m zipfile -t Lab51.zip
