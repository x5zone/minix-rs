#!/bin/bash
# check-layout.sh — static layout assertions for production kernel images
#
# The script checks the fields the boot-shim's `compute_kernel_layout` /
# `load_segments_into_phys_memory` (os/boot-shim/src/loader.rs) read:
# ELF type, machine, segment layout, entry, boot stack, and C segment
# attribution. It runs on the host against built images.
#
# Assertion list (each is a real contract, not decoration):
#   L0  expected bases in this script's table == the bases declared in the
#       linker script (prevents hand-copy drift; see arch_expect() below)
#   L1  ELF type = EXEC (the kernel image has no relocation processor)
#   L2  ELF machine matches the expected tuple (catches wrong-arch artifacts)
#   L3  first PT_LOAD count and bases, split into three checks:
#       L3a PT_LOAD count >= 1; L3b first VMA; L3c first LMA
#       (x86_64: vaddr = high base + paddr; aarch64/riscv64: vaddr = high base
#        + (paddr - physical base). Both satisfy the boot-shim's
#        min(vaddr)/min(paddr) contract; see each .ld header.)
#   L4  every PT_LOAD has the same (vaddr - paddr) translation
#       (the premise of one kern_virt_base <-> kern_phys_base mapping)
#   L5  image span (last VMA+memsz minus first VMA) is 2 MiB aligned
#       (the huge-page tier in boot_validate_and_prepare)
#   L6  entry == ENTRY(_start) == symbol `_start`, inside the first segment
#   L7  boot stack symbols exist, span 64 KiB downward, inside last segment
#   L8  kernel bootstrap graph was not garbage-collected:
#       `minix_kernel::arch_boot` is present in the image
#   L9  image span matches bootface_common's KERN_SIZE literal (0x40_0000)
#   L10 C two-half segment attribution: mpx.o is not in the unpaged list and
#       k_initial_stktop lands in the high half
#
# Usage: bash os/kernel-image/check-layout.sh [x86_64|aarch64|riscv64|all]
#        SKIP_BUILD=1 reuses existing artifacts (default rebuilds each arch)
# Exit: 0 = all assertions pass; 1 = any assertion fails; 2 = usage/env error
set -uo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS_ROOT="$(dirname "$SCRIPT_DIR")"
WHICH="${1:-all}"
case "$WHICH" in
    x86_64|aarch64|riscv64|all) ;;
    *) echo "usage: $0 [x86_64|aarch64|riscv64|all]" >&2; exit 2 ;;
esac
command -v readelf >/dev/null || { echo "missing readelf" >&2; exit 2; }
command -v nm >/dev/null || { echo "missing nm" >&2; exit 2; }

FAIL=0
hex2dec() { echo $((16#$1)); }   # bash 64-bit arithmetic, no gawk needed
REPO_ROOT="$(dirname "$OS_ROOT")"

# L10: C two-half segment attribution. Checks the Makefile.inc
# `.for unpaged_obj` list against kernel.lds's `unpaged_*.o` collection:
# head.o/pre_init.o are in the list, mpx.o is not, so mpx.o lands in the
# high-half .text/.bss and `k_initial_stktop` (defined in mpx.S, used by
# head.S) lands in the high half. The `__k_unpaged_` prefix is a hand-written
# label here and is not attribution evidence.
check_c_unpaged() {
    local mk="$REPO_ROOT/minix3/minix/kernel/arch/i386/Makefile.inc"
    local lds="$REPO_ROOT/minix3/minix/kernel/arch/i386/kernel.lds"
    local mpx="$REPO_ROOT/minix3/minix/kernel/arch/i386/mpx.S"
    local head="$REPO_ROOT/minix3/minix/kernel/arch/i386/head.S"
    local block ok=1 why=""
    block="$(sed -n '/^\.for unpaged_obj in /,/^$/p' "$mk")"
    if [ -z "$block" ]; then ok=0; why+=" missing list"; fi
    for obj in head.o pre_init.o pg_utils.o klib.o; do
        grep -qE "(^|[[:space:]\\\\])${obj//./\\.}([[:space:]\\\\]|$)" <<<"$block" \
            || { ok=0; why+=" missing ${obj}"; }
    done
    if grep -qE '(^|[[:space:]\\])mpx\.o([[:space:]\\]|$)' <<<"$block"; then
        ok=0; why+=" mpx.o wrongly in list"
    fi
    for sec in '.unpaged_text' '.unpaged_data' '.unpaged_bss'; do
        grep -qF "$sec" "$lds" || { ok=0; why+=" missing ${sec}"; }
    done
    grep -qE '\.unpaged_bss[[:space:]]+ALIGN\(4096\)[[:space:]]*:[[:space:]]*\{[[:space:]]*unpaged_\*\.o\(\.bss COMMON\)' "$lds" \
        || { ok=0; why+=" .unpaged_bss collection"; }
    local l_unpaged l_offset l_bss
    l_unpaged="$(grep -n '^[[:space:]]*\.unpaged_bss' "$lds" | head -1 | cut -d: -f1)"
    l_offset="$(grep -n '^[[:space:]]*\. += _kern_offset' "$lds" | head -1 | cut -d: -f1)"
    l_bss="$(grep -n '^[[:space:]]*\.bss[[:space:]]' "$lds" | head -1 | cut -d: -f1)"
    if [ -z "$l_unpaged" ] || [ -z "$l_offset" ] || [ -z "$l_bss" ] \
        || [ "$l_unpaged" -ge "$l_offset" ] || [ "$l_offset" -ge "$l_bss" ]; then
        ok=0; why+=" section order"
    fi
    grep -qF 'LABEL(__k_unpaged_k_initial_stktop)' "$mpx" \
        || { ok=0; why+=" missing stack-top label"; }
    grep -qE 'mov[[:space:]]+\$k_initial_stktop,[[:space:]]*%esp' "$head" \
        || { ok=0; why+=" head.S does not reference stack top"; }
    check L10 "C segment attribution: mpx.o is not in the unpaged list; k_initial_stktop lands high (${why:-list and collection rules agree})" "$ok"
}

# check <id> <description> <condition 0/1>
check() {
    local id="$1" desc="$2" ok="$3"
    if [ "$ok" = "1" ]; then
        echo "  [$id] PASS  $desc"
    else
        echo "  [$id] FAIL  $desc" >&2
        FAIL=1
    fi
}

# One row per architecture (addresses are compared in decimal, so the hex
# literals here are unaffected by readelf zero-padding):
#   triple | build feature | readelf Machine text | linker script name |
#   high-base symbol in script | physical-base symbol in script |
#   expected high base | expected physical base | first-VMA convention
# First-VMA convention: plus_phys = x86_64 `vaddr = high base + paddr`
# (first VMA includes physical base); virt = aarch64/riscv64
# `vaddr = high base + (paddr - physical base)` (first VMA is the high base).
# L0 reconciles the expected bases here with the .ld declarations: each base
# is written in both .ld and this table, so a one-sided edit fails L0 loudly
# instead of letting later segment checks compare against stale values.
arch_expect() {
    case "$1" in
        x86_64)  echo "x86_64-unknown-none|fw-x86-none|Advanced Micro Devices X86-64|x86_64.ld|KERNEL_HIGH_BASE|KERNEL_PHYS_BASE|ffff800000000000|200000|plus_phys" ;;
        aarch64) echo "aarch64-unknown-none|fw-aarch64-none|AArch64|aarch64.ld|KERNEL_VIRT_BASE|KERNEL_PHYS_BASE|ffff800000000000|40200000|virt" ;;
        riscv64) echo "riscv64gc-unknown-none-elf|fw-riscv64-none|RISC-V|riscv64.ld|KERNEL_VIRT_BASE|KERNEL_PHYS_BASE|ffffffc000000000|80200000|virt" ;;
    esac
}

# Extract ALL matches of `SYM = 0x...;` from a linker script (space-separated,
# lowercased for easy comparison with the expectation table; comparison uses
# hex2dec and is case-insensitive).
#
# Why not "delete comment lines first": extraction is line-based and does not
# understand block comments. Deleting lines containing `*` is neither safe
# (a block-comment body ` * SYM = 0x0;` is already blocked by the line-start
# anchor) nor reliable (a real declaration with a trailing comment
# `SYM = 0x..;  /* ... */` would be dropped and cause a false failure). The
# robust rule is: require exactly one match. Two or more matches (including a
# declaration-looking line inside a block comment) fail L0 and list the values
# instead of picking the first one by luck.
# Assumption (all three .ld files follow it): base declarations sit at the top
# of the file, at column 0, one per line, with no second declaration on the
# same line.
ld_values() {
    local file="$1" sym="$2"
    sed -n "s/^[[:space:]]*$sym[[:space:]]*=[[:space:]]*0x\([0-9a-fA-F]*\);.*/\1/p" "$file" \
        | tr 'A-F' 'a-f' | paste -sd' ' -
}

check_arch() {
    local arch="$1" triple feature machine ld ld_vsym ld_psym virt_base phys_base vma_mode
    local spec
    spec="$(arch_expect "$arch")"
    if [ -z "$spec" ]; then
        # Extension point: a new arch added below without a row here fails
        # hard instead of reporting a missing artifact with an empty triple.
        echo "  no expectation row for $arch (add one in arch_expect())" >&2
        FAIL=1; return
    fi
    IFS='|' read -r triple feature machine ld ld_vsym ld_psym virt_base phys_base vma_mode <<< "$spec"
    local elf="$OS_ROOT/target/$triple/release/kernel"
    local want_vma entry_want
    case "$vma_mode" in
        plus_phys) want_vma=$(( $(hex2dec "$virt_base") + $(hex2dec "$phys_base") )) ;;
        virt)      want_vma=$(hex2dec "$virt_base") ;;
        *)
            # An unknown convention must fail: silently defaulting to `virt`
            # would compute L3b/L6a expectations wrong without warning.
            echo "  unknown first-VMA convention: $vma_mode (expected plus_phys|virt)" >&2
            FAIL=1; return ;;
    esac
    want_vma="$(printf '%x' "$want_vma")"
    entry_want="$want_vma"   # entry is the first image byte on all three arches (.text.boot is first)

    echo "== $arch: $elf"

    # L0: reconcile expected bases with the linker-script declarations
    # (exactly one match, value equal).
    local script="$SCRIPT_DIR/$ld" got_v got_p n_v n_p ok0
    if [ ! -f "$script" ]; then
        check L0 "linker script exists: $ld" 0
    else
        got_v="$(ld_values "$script" "$ld_vsym")"
        got_p="$(ld_values "$script" "$ld_psym")"
        n_v=$(printf '%s\n' "$got_v" | wc -w); n_p=$(printf '%s\n' "$got_p" | wc -w)
        ok0=1
        if [ "$n_v" = 1 ] && [ "$n_p" = 1 ]; then
            # Compare values only when the match is unique (a multi-hit string cannot enter hex2dec).
            [ "$(hex2dec "${got_v%% *}")" = "$(hex2dec "$virt_base")" ] || ok0=0
            [ "$(hex2dec "${got_p%% *}")" = "$(hex2dec "$phys_base")" ] || ok0=0
        else
            ok0=0   # zero or multiple hits: declaration is ambiguous
        fi
        check L0 "$ld declares $ld_vsym/$ld_psym exactly once each and equals \
$(printf 0x%x "$(hex2dec "$virt_base")")/$(printf 0x%x "$(hex2dec "$phys_base")") (hits $n_v/$n_p: ${got_v:-none} | ${got_p:-none})" "$ok0"
    fi

    if [ "${SKIP_BUILD:-0}" != "1" ]; then
        # Same build command shape as the xtask image path (different
        # target/feature); ulimit caps host memory because large links can
        # OOM in CI. Build logs are echoed only on failure.
        # aarch64 disables NEON/FP (lazy-FPU premise; main.rs's
        # compile_error! gate requires the flags).
        local flags_env=()
        if [ "$arch" = "aarch64" ]; then
            flags_env=(env RUSTFLAGS="-C target-feature=-neon,-fp-armv8")
        elif [ "$arch" = "riscv64" ]; then
            flags_env=(env RUSTFLAGS="-C target-feature=-f,-d")
        fi
        local blog
        blog="$(mktemp /tmp/check-layout-build.XXXXXX.log)"
        ( cd "$OS_ROOT" && (ulimit -v 3145728; \
            "${flags_env[@]}" cargo build -q -p kernel-image --target "$triple" \
                --features "$feature" --release) ) > "$blog" 2>&1 || {
            echo "  build failed ($arch): $blog" >&2; tail -40 "$blog" >&2; FAIL=1; return; }
        rm -f "$blog"
    fi
    [ -f "$elf" ] || { echo "  missing artifact: $elf" >&2; FAIL=1; return; }
    # nm must parse the target ELF; otherwise L6b/L7/L8 look like layout
    # failures when the tool is actually missing.
    if ! nm "$elf" >/dev/null 2>&1; then
        echo "  nm cannot parse $elf (need binutils-multiarch or llvm-nm)" >&2
        FAIL=1; return
    fi

    # L1 / L2
    local hdr etype amachine
    hdr="$(readelf -h "$elf")"
    etype="$(echo "$hdr" | sed -n 's/^ *Type:  *\(.*\)$/\1/p' | sed 's/ .*//')"
    amachine="$(echo "$hdr" | sed -n 's/^ *Machine:  *\(.*\)$/\1/p')"
    check L1 "ELF type = EXEC (got $etype)" "$([ "$etype" = "EXEC" ] && echo 1 || echo 0)"
    check L2 "machine contains \"$machine\" (got $amachine)" \
        "$(echo "$amachine" | grep -qi -- "$machine" && echo 1 || echo 0)"

    # PT_LOAD table: vaddr paddr filesz memsz (readelf -lW columns 3/4/5/6)
    local loads
    loads="$(readelf -lW "$elf" | awk '$1=="LOAD"{print $3,$4,$5,$6}')"
    local nload
    nload="$(echo "$loads" | grep -c . )"
    check "L3a" "PT_LOAD count >= 1 (got $nload)" "$([ "$nload" -ge 1 ] && echo 1 || echo 0)"

    local first_vaddr first_paddr first_memsz
    first_vaddr="$(echo "$loads" | head -1 | awk '{print $1}')"
    first_paddr="$(echo "$loads" | head -1 | awk '{print $2}')"
    first_memsz="$(echo "$loads" | head -1 | awk '{print $4}')"
    first_vaddr="${first_vaddr#0x}"; first_paddr="${first_paddr#0x}"; first_memsz="${first_memsz#0x}"
    check "L3b" "first VMA = 0x$want_vma (got 0x$first_vaddr)" \
        "$([ "$(hex2dec "$first_vaddr")" = "$(hex2dec "$want_vma")" ] && echo 1 || echo 0)"
    check "L3c" "first LMA = 0x$phys_base (got 0x$first_paddr)" \
        "$([ "$(hex2dec "$first_paddr")" = "$(hex2dec "$phys_base")" ] && echo 1 || echo 0)"

    # L4: every segment's vaddr-paddr translation matches the first
    local delta_want bad=0 line v p d
    delta_want=$(( $(hex2dec "$first_vaddr") - $(hex2dec "$first_paddr") ))
    while read -r v p _; do
        [ -z "${v:-}" ] && continue
        v="${v#0x}"; p="${p#0x}"
        d=$(( $(hex2dec "$v") - $(hex2dec "$p") ))
        [ "$d" -ne "$delta_want" ] && bad=$((bad + 1))
    done <<< "$loads"
    check L4 "all PT_LOAD vaddr-paddr translations equal ($(printf 0x%x "$delta_want"), $bad violations)" \
        "$([ "$bad" = 0 ] && echo 1 || echo 0)"

    # L5: span is 2 MiB aligned (last VMA+memsz minus first VMA)
    local last_vaddr last_memsz span
    last_vaddr="$(echo "$loads" | tail -1 | awk '{print $1}')"; last_vaddr="${last_vaddr#0x}"
    last_memsz="$(echo "$loads" | tail -1 | awk '{print $4}')"; last_memsz="${last_memsz#0x}"
    span=$(( $(hex2dec "$last_vaddr") + $(hex2dec "$last_memsz") - $(hex2dec "$first_vaddr") ))
    check L5 "image span $((span / 1024 / 1024)) MiB and 2 MiB aligned (remainder $((span % 0x200000)) bytes)" \
        "$([ $((span % 0x200000)) = 0 ] && echo 1 || echo 0)"

    # L6: entry == ENTRY(_start) == _start symbol, inside the first segment
    local entry got_start
    entry="$(echo "$hdr" | sed -n 's/^ *Entry point address:  *0x\([0-9a-fA-F]*\)$/\1/p')"
    got_start="$(nm "$elf" | awk '$3=="_start"{print $1}')"
    check "L6a" "entry = 0x$entry_want (got 0x$entry)" \
        "$([ "$(hex2dec "$entry")" = "$(hex2dec "$entry_want")" ] && echo 1 || echo 0)"
    check "L6b" "symbol _start = entry (got ${got_start:-none})" \
        "$([ "${got_start,,}" = "$entry" ] && echo 1 || echo 0)"
    local e_dec fv_dec fs_dec
    e_dec=$(hex2dec "$entry"); fv_dec=$(hex2dec "$first_vaddr"); fs_dec=$(hex2dec "$first_memsz")
    check "L6c" "entry $(printf 0x%x "$e_dec") is inside first segment [$(printf 0x%x "$fv_dec"), +$(printf 0x%x "$fs_dec"))" \
        "$([ "$e_dec" -ge "$fv_dec" ] && [ "$e_dec" -lt "$((fv_dec + fs_dec))" ] && echo 1 || echo 0)"

    # L7: boot stack symbols (64 KiB, inside last segment, top at __bss_end)
    local sb st bss_end
    sb="$(nm "$elf" | awk '$3=="kernel_boot_stack_bottom"{print $1}')"
    st="$(nm "$elf" | awk '$3=="kernel_boot_stack_top"{print $1}')"
    bss_end="$(nm "$elf" | awk '$3=="__bss_end"{print $1}')"
    if [ -z "$sb" ] || [ -z "$st" ] || [ -z "$bss_end" ]; then
        check L7 "boot stack symbols exist (bottom=${sb:-none} top=${st:-none} bss_end=${bss_end:-none})" 0
    else
        local span_want last_lo last_hi ok7
        span_want=$(( $(hex2dec "$st") - $(hex2dec "$sb") ))
        last_lo=$(hex2dec "$last_vaddr"); last_hi=$((last_lo + $(hex2dec "$last_memsz")))
        ok7=0
        [ "$span_want" = "$((0x10000))" ] \
            && [ $(hex2dec "$sb") -ge "$last_lo" ] && [ $(hex2dec "$st") -le "$last_hi" ] \
            && [ "${st,,}" = "${bss_end,,}" ] && ok7=1
        check L7 "boot stack 64 KiB (got $span_want bytes), top == __bss_end, inside last segment [$(printf 0x%x "$last_lo"), +$(printf 0x%x "$last_hi")) (bottom=$(printf 0x%x "$(( $(hex2dec "$sb") ))") )" "$ok7"
    fi

    # L8: kernel bootstrap graph is present in the image
    local n_anchor
    n_anchor="$(nm "$elf" | grep -c "minix_kernel9arch_boot" || true)"
    check L8 "minix_kernel::arch_boot is in the image ($n_anchor symbols)" \
        "$([ "$n_anchor" -ge 1 ] && echo 1 || echo 0)"

    # L9: reconcile the measured ELF span (last VMA+memsz minus first VMA)
    # with the shared KERN_SIZE literal in bootface_common.rs. The 2 MiB
    # closure is architecture-neutral: all three .ld files assert the same
    # upper bound. Segment additions/removals move the span; a hard-coded
    # constant must be updated with them.
    local face="src/bootface_common.rs" span_rs span_dec ok9
    span_rs="$(grep -oE 'const KERN_SIZE: u64 = 0x[0-9a-fA-F_]+;' \
        "$SCRIPT_DIR/$face" 2>/dev/null | head -1 | \
        sed 's/.*= 0x\(.*\);$/\1/' | tr -d '_')"
    span_dec="$(printf '%x' "$span")"
    ok9=0
    if [ -n "$span_rs" ] && [ "$((16#$span_rs))" = "$((span))" ]; then ok9=1; fi
    check L9 "span check ($face): measured 0x$span_dec = KERN_SIZE 0x${span_rs:-none}" "$ok9"
}

# L10 checks C x86-32 source, independent of WHICH; run only for x86_64 or
# all to avoid duplicate lines on single-arch aarch64/riscv64 runs.
case "$WHICH" in
    x86_64)  check_c_unpaged; check_arch x86_64 ;;
    aarch64) check_arch aarch64 ;;
    riscv64) check_arch riscv64 ;;
    all)     check_c_unpaged; check_arch x86_64; check_arch aarch64; check_arch riscv64 ;;
esac

if [ "$FAIL" = 0 ]; then
    echo "CHECK-LAYOUT=PASS ($WHICH)"
else
    echo "CHECK-LAYOUT=FAIL ($WHICH)" >&2
fi
exit "$FAIL"
