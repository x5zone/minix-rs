#!/usr/bin/env bash
# test-d01-boot-matrix.sh — §5.4 门① 的 D01 子集：四类内核 × 三架构。
# 委托 run_all.sh 的 QEMU_TESTS_ONLY 过滤；全量矩阵仍由 CI 的 qemu-tests.yml 跑。
# 过滤名未跑到按 FAIL（run_all.sh 末尾对账），名字写错或某架构 QEMU 缺失都不会静默通过。
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
QEMU_TESTS_ONLY="hello-boot test-memmap test-paging-enable test-kernel-map \
hello-boot-aarch64 test-memmap-aarch64 test-paging-enable-aarch64 test-kernel-map-aarch64 \
hello-boot-riscv64 test-memmap-riscv64 test-paging-enable-riscv64 test-kernel-map-riscv64" \
    exec bash "$HERE/run_all.sh"
