SHELL := /bin/bash
.SHELLFLAGS := -eu -o pipefail -c
.PHONY: test-review build harness test-fast test-h-cross test-hdd test-menu test-copy test-recovery test-recalc test-recalc-opt test-shared-mbr test-root-policy test-codec test-native-init test-preserve test-after-manager test-full
build:
	python3 build-image.py
harness: build
	bash build-tests.sh
test-review: harness
	python3 test-review-fixes.py
	python3 test-recover.py
	python3 test-recover-h.py
test-fast: harness
	python3 test-delete.py | tee delete.log
	python3 test-cross-root.py | tee cross-root.log
test-h-cross: harness
	python3 test-h-cross.py | tee h-cross.log
	python3 test-recover-h.py | tee recover-h.log
test-hdd: test-fast test-h-cross
	d=$$(mktemp -d); MFS_RESULTS=$$d python3 test-gap.py | tee gap.log; echo "HDI test logs $$d"
test-menu: harness
	d=$$(mktemp -d); MFS_UI_RESULTS=$$d python3 test-ui.py H-cross gap-cross menu-1-delete-cross | tee ui.log; echo "UI test logs $$d"
test-copy: harness
	MFS_COPY_FLUSH=1 python3 ../test-native-copy.py | tee finalcopy.log
	python3 ../test-native-copy-faults.py copy-dir-cancel copy-cancel copy-stale copy-protected copy-legacy-cancel copy-missing copy-bootdisk copy-stock | tee copy-faults.log
test-recovery:
	python3 test-recover-h.py | tee recover-h.log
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
test-native-init: harness
	python3 ../test-native-init.py create-zero | tee native-init.log
test-preserve: harness
	bash ../build-preserve.sh
	python3 ../test-preserve.py | tee preserve.log
test-after-manager: harness
	bash ../build-preserve.sh
	python3 ../test-after-manager.py | tee after-manager.log
test-full: test-review test-native-init test-hdd test-menu test-copy test-recovery test-recalc test-shared-mbr test-root-policy test-codec

.PHONY: test-lab80
test-lab80: harness
	python3 test-format80.py
	python3 test-repair80.py
	python3 test-service80.py
	d=$$(mktemp -d); MFS_UI_RESULTS=$$d python3 test-ui.py format-confirm format-cancel menu-3-repair-confirm menu-3-repair-cancel
