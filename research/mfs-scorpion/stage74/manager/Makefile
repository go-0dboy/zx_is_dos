SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.PHONY: build harness test-fast test-hdd test-menu test-copy test-recovery test-recalc test-recalc-opt test-shared-mbr test-root-policy test-codec test-native-init test-preserve test-after-manager test-full
build:
	python3 build-image.py
harness: build
	bash build-tests.sh
test-fast: harness
	python3 test-delete.py | tee delete.log
	python3 test-cross-root.py | tee cross-root.log
test-hdd: test-fast
	d=$$(mktemp -d); MFS_RESULTS=$$d python3 test-gap.py | tee gap.log; echo "HDI test logs $$d"
test-recovery:
	python3 test-recover.py | tee recovery.log
test-recalc: harness
	python3 test-recalc.py | tee recalc.log
	python3 test-recalc-children.py | tee recalc-children.log
test-recalc-opt: harness
	python3 test-recalc-optimization.py ../../stage65/manager | tee recalc-optimization.log
test-shared-mbr: harness
	python3 test-shared-mbr.py | tee shared-mbr.log
test-root-policy: harness
	python3 test-root-policy.py | tee root-policy.log
test-codec: harness
	python3 test-zxpack.py | tee codec.log
# Native integration is intentionally blocked until the manager fits checked ROM areas.
test-menu test-copy test-native-init test-preserve test-after-manager:
	@echo "Lab74: no native candidate; use Lab72 for previous native regression"; exit 2
test-full: test-hdd test-recovery test-recalc test-shared-mbr test-root-policy test-codec
