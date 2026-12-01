//! Production kernel image binary (multi-arch: x86_64, aarch64, riscv64):
//! links minix-kernel into a kernel ELF at the boot-shim contract location.
//! boot-shim reads it from `/EFI/minix/kernel.elf`
//! (`os/boot-shim/src/loader.rs` `KERNEL_PATH`) and does two things:
//! `compute_kernel_layout` reads the layout into `KernelInfo`
//! (kern_virt_base / kern_phys_base / kern_size), and
//! `load_segments_into_phys_memory` copies segment bodies to their PT_LOAD
//! physical addresses and zeroes BSS. The layout contract is fixed by the
//! per-arch script in this directory (high VMA + low physical LMA, consistent
//! inter-segment offsets): `x86_64.ld` for x86_64, `aarch64.ld` for aarch64,
//! `riscv64.ld` for riscv64, selected by `build.rs` from `--target`. The Rust
//! surface is architecture-independent; only the entry instruction sequence
//! and the early console split by `target_arch`.
//!
//! The consumer differs per architecture: x86_64 / aarch64 go through the UEFI
//! install path (xtask image → boot-shim reads the contract location and jumps
//! into `_start` with a v1 handoff arena in `rbx`/`x0`); riscv64 has two
//! products: the default self-boot image (OpenSBI `-kernel`) and the
//! `fw-riscv64-uboot` receiver image (U-Boot `bootelf` + v1 arena). The UEFI
//! disk layout still bails honestly for riscv64 (`os/xtask/src/image.rs`),
//! because that arch is not a UEFI disk image.
//!
//! ## Delivery boundary
//!
//! `_start` clears `.bss`, sets up the boot stack, and calls `rust_image_main`.
//! The boot-shim → kernel image handoff is v1: the shim writes the arena
//! (payloads + runtime scalars) before ExitBootServices, then
//! `enter_kernel_image_v1` builds the bootstrap root, patches the runtime
//! fields, and jumps to the image's high-half `_start`; the receiver
//! (`arch_boot_resume_v1`) decodes the payloads, lands them in this image's
//! `.bss`, records the active root, adds Direct Map coverage, and enters
//! `kmain`. Direct-boot faces (`bootface`/`bootface_a64`) go through
//! `arch_boot`/`arch_boot_impl` instead. The historical "inlined kernel,
//! in-process arch_boot" path remains only in the test carriers.
//!
//! ## Link retention (anti-strip)
//!
//! The point of the image is "contains the kernel body". `KERNEL_ENTRY_ANCHOR`
//! holds a fn pointer to `minix_kernel::arch_boot`: the link script `KEEP`s
//! that section and `rust_image_main` touches it on the run path — redundant
//! protection against `--gc-sections` or archive-member granularity stripping
//! the entire kernel boot graph out of the image.
//!
//! C counterpart: the Minix3 C kernel image is produced by the kernel Makefile
//! plus link script (`minix3/minix/kernel/`), and the boot module (bootx64.efi)
//! loads it — this bin is the Rust-side expression of the same shape
//! (Rewrite, not Translate).

#![no_std]
#![no_main]

// aarch64 kernel NEON/FP ban gate: the lazy-FPU model's "the kernel never uses
// the FPU" premise is enforced by build flags (xtask/src/image.rs injects
// `-C target-feature=-neon,-fp-armv8` for this package's aarch64 build). A
// direct cargo build that bypasses xtask would silently produce a kernel that
// clobbers user Q registers — reject it at compile time here. minix-arch's
// explicit FPSIMD primitives (fpu.rs) survive via per-function
// target_feature and do not trip this gate; boot-shim's UEFI carrier build does
// not compile this package (and the carrier context has no user processes, so
// there is no clobber surface), while host tests and other architectures are
// unaffected.
#[cfg(all(target_arch = "aarch64", target_feature = "neon"))]
compile_error!(
    "aarch64 kernel image must be built with -C target-feature=-neon,-fp-armv8 \
     (the lazy-FPU model requires a kernel that never touches Q0-Q31; \
     see xtask/src/image.rs)"
);

// riscv64 sibling gate: sstatus.FS=Off gating has no per-mode split — any FP
// execution in the kernel (including precompiled core residue) traps itself,
// so the kernel must be truly FP-free.
#[cfg(all(target_arch = "riscv64", target_feature = "f"))]
compile_error!(
    "riscv64 kernel image must be built with -C target-feature=-f,-d \
     (the lazy-FPU model requires a kernel that never touches f0-f31; \
     see xtask/src/image.rs)"
);

extern crate alloc;

use core::arch::asm;
// The riscv64 leg's anchor touch lives in `bootface`; this entry does not use
// black_box.
#[cfg(not(target_arch = "riscv64"))]
use core::hint::black_box;
use core::panic::PanicInfo;
use core::sync::atomic::{AtomicUsize, Ordering};

use alloc::alloc::{GlobalAlloc, Layout};

use minix_boot::{BootReport, RamAuthority};
use minix_types::PhysBytes;

// The early console picks a board implementation per architecture (all three
// expose a same-named `write_str`, so the Rust surface needs no branching):
// x86_64 = COM1 serial, aarch64 = PL011, riscv64 = the QEMU virt 16550 UART
// (`os/plat/src/riscv64/early_console.rs`).
#[cfg(target_arch = "aarch64")]
use minix_plat::arm64::early_console;
#[cfg(target_arch = "riscv64")]
use minix_plat::riscv64::early_console;
#[cfg(target_arch = "x86_64")]
use minix_plat::x86_64::early_console;

// ── Kernel boot graph anchor ──────────────────────────────────────
//
// The type is the contract: `arch_boot(&BootReport<'_>, RamAuthority,
// PhysBytes) -> !` is the kernel boot surface shared by the v1 send/receive
// production path, the direct-boot faces (`bootface`/`bootface_a64`), and the
// test carriers. The anchor is pinned by the link script's
// `KEEP(*(.rodata.kernel_anchor))`.

#[used]
#[unsafe(link_section = ".rodata.kernel_anchor")]
static KERNEL_ENTRY_ANCHOR: fn(&BootReport<'_>, RamAuthority, PhysBytes) -> ! = minix_kernel::arch_boot;

// ── Entry (global_asm: set up the stack first, then enter the Rust surface) ──
//
// The stack area is reserved in .bss by the link script
// (kernel_boot_stack_bottom/top, 64 KiB) — same shape as the Linux kernel
// init_stack. The `.text.boot` section is placed in the image's first
// executable page (link script KEEP + first position).
//
// `kernel_boot_stack_top` is a link-script symbol: it has no Rust declaration
// here, leaving resolution to the linker (a missing symbol fails at link time,
// which is the fail-fast we want).
//
// Each architecture has its own instruction sequence with a one-to-one
// semantic correspondence: load stack top → clear frame pointer → call the
// Rust surface → halt and park. The aarch64 `adrp` + `add :lo12:` symbol
// addressing copies an existing carrier in the repo
// (`test-rt-birth-aarch64`'s `global_asm!` block, the `adrp`+`add` pair);
// riscv64 uses `la` (relaxed by the linker to PC-relative `auipc` + `addi`) so
// the stack-top symbol resolves under both low-half and high-half execution
// views.

#[cfg(target_arch = "x86_64")]
core::arch::global_asm!(
    r#"
    .section .text.boot, "ax"
    .globl _start
    _start:
        // Entry contract: machine entry, not a called function. No return
        // address is pushed and no caller guarantees the flags/stack state.
        // `cli` before the first memory write; `cld` because the SysV ABI
        // (and the Rust code below) assumes DF=0.
        cli
        cld
        // Defensive .bss clear: the UEFI boot-shim loader already clears
        // memsz-filesz, but this loop is the entry's own safeguard for the
        // multi-entry form — a future direct-load entry must not depend on
        // the loader.
        // RIP-relative addressing yields the runtime address: under both
        // paging views (high-half and identity) it lands on the correct
        // physical page. rdi (cursor) and rcx (limit) hold no live value at
        // entry; the clear touches only rdi/rcx, and `rbx` (arena physical
        // address) stays intact throughout.
        lea rdi, [rip + __bss_start]
        lea rcx, [rip + __bss_end]
    1:  cmp rdi, rcx
        jae 2f
        mov qword ptr [rdi], 0
        add rdi, 8
        jmp 1b
    2:
        lea rsp, [rip + kernel_boot_stack_top]
        and rsp, -16
        xor ebp, ebp
        mov rdi, rbx
        call {rust_image_main}
    3:  cli
        hlt
        jmp 3b
    "#,
    rust_image_main = sym rust_image_main,
);

#[cfg(target_arch = "aarch64")]
core::arch::global_asm!(
    r#"
    .section .text.boot, "ax"
    .globl _start
    _start:
        // ── Early hart election (reserved slot): store MPIDR+1 in the
        // election slot (LD/EXCL exclusive semantics); losers park
        // locally. The UEFI/boot-shim chain admits only one CPU here, so
        // the election always picks it; direct-core gate readings
        // (test-smp-aps-aarch64, ap-arrived=1) confirm PSCI CPU_ON is the
        // only secondary-core delivery channel and that no loser exists
        // on that chain — the slot degrades to an identity record and the
        // loser arm is defensive only.
        mrs x8, mpidr_el1
        and x8, x8, #0xffffff        // Aff2:1:0
        add x10, x8, #1              // store hartid+1: distinguishable from "not elected" 0
        adrp x9, BOOT_HART_ELECTED
        add x9, x9, :lo12:BOOT_HART_ELECTED
    1:  ldaxr w11, [x9]
        cbnz w11, park               // old value nonzero ⇒ a BSP exists ⇒ park as loser
        stlxr w12, w10, [x9]
        cbnz w12, 1b
        b 4f
    park:
        // Loser core parks locally: secondary-core delivery is the kernel's
        // PSCI CPU_ON, which only affects cores still held by firmware.
        // A loser that has entered the payload has no delivery channel:
        // permanent wfi is observably identical to the old "AP_GO mailbox
        // that nobody publishes", minus the never-fulfilled GO contract.
    2:  wfi
        b 2b
    4:
        // Defensive .bss clear (same rationale as x86_64): the loader's
        // clear is a UEFI-path fact, while this entry covers the
        // multi-entry form. adrp yields the runtime page address (under
        // either identity or high-half mapping it lands on the correct
        // physical page). x9 (cursor) / x10 (limit) hold no live value.
        adrp x9, __bss_start
        add x9, x9, :lo12:__bss_start
        adrp x10, __bss_end
        add x10, x10, :lo12:__bss_end
    5:  cmp x9, x10
        b.hs 6f
        str xzr, [x9], #8
        b 5b
    6:
        adrp x9, kernel_boot_stack_top
        add x9, x9, :lo12:kernel_boot_stack_top
        mov sp, x9
        mov x29, xzr
        bl {rust_image_main}
    3:  wfi
        b 3b
    "#,
    rust_image_main = sym rust_image_main,
);

#[cfg(target_arch = "riscv64")]
#[cfg(all(target_arch = "riscv64", not(feature = "fw-riscv64-uboot")))]
core::arch::global_asm!(
    r#"
    .attribute arch, "rv64gc"
    .section .text.boot, "ax"
    .globl _start
    _start:
        # ── Early hart election: every hart entering _start carries its
        # hartid in a0; the first one wins and stores hartid+1; losers park
        # locally. Secondary cores are delivered through the kernel's
        # smp_init SBI HSM hart_start (which only reaches harts still in
        # OpenSBI); the gate (test-smp-aps-riscv64, ap-arrived=1) proves
        # the chain has no losers, so the election is an identity record and
        # the loser arm is defensive only. The election word lives in .data
        # (the loader writes its zero filesz initializer; it is not NOBITS).
        # amoswap.aq gives the winner acquire ordering.
        la t0, BOOT_HART_ELECTED
        addi t5, a0, 1          # store hartid+1: hart 0 stores 1, distinct from "not elected (0)"
        amoswap.d.aq t2, t5, (t0)
        bnez t2, park           # t2=old value != 0 => BSP already elected => loser parks

        # ── Elected BSP: zero .bss. OpenSBI hands over bare RAM (NOBITS is
        # not written), and the image's bump cursor / platform-frozen globals
        # live in .bss; non-zero garbage would make the first allocation
        # return a bogus address. Clear .bss before establishing the stack
        # (unsigned bounds via bgeu, 8-byte steps). The loop uses PC-relative
        # references after `la` relaxation: the execution view is the physical
        # base (medany), and the stack-top symbol resolves at the running
        # address too, so the clear only scans the image region below the stack.
        la t0, __bss_start
        la t1, __bss_end
    1:  bgeu t0, t1, 2f
        sd zero, 0(t0)
        addi t0, t0, 8
        j 1b
    2:
        la sp, kernel_boot_stack_top
        li ra, 0
        li fp, 0
        # Handoff: OpenSBI passes a0 = boot hartid, a1 = DTB physical
        # pointer; the a2 BootFileTable fallback channel has no producer and
        # is gone. The U-Boot shim is another binary and receives
        # (extra_argc, extra_argv) in a0/a1. This boot face reads DTB
        # /chosen/opensbi,boot-file-table. `call` is PC-relative and leaves
        # a0-a2 intact, so the first two arguments land in the Rust entry.
        call {rust_image_main}
    3:  wfi
        j 3b

    # ── Loser hart local park: secondary delivery is SBI HSM hart_start,
    # which only reaches harts still in OpenSBI; a loser that entered the
    # payload has no delivery channel. Permanent wfi matches the old
    # unresolvable AP_GO mailbox in observable behavior, without the
    # contract that was never fulfilled.
    .align 2
park:
    wfi
    j park
    "#,
    rust_image_main = sym rust_image_main,
);

/// Receiver product: `_start` takes `a0` = v1 handoff arena PA from the
/// boot-shim's `fence.i; jr` and runs the additive-only resume. No hart
/// election (the U-Boot gate runs single-hart), no bootface fallback, no
/// runtime product guessing — this product's only entry semantic is
/// "resume from arena".
#[cfg(all(target_arch = "riscv64", feature = "fw-riscv64-uboot"))]
core::arch::global_asm!(
    r#"
    .attribute arch, "rv64gc"
    .section .text.boot, "ax"
    .globl _start
    _start:
        # a0 = arena PA (shim contract); the bss clear loop leaves a0 intact
        # (it uses t0/t1). Zero .bss: OpenSBI/U-Boot hand over bare RAM
        # (NOBITS is not written); the bump cursor and platform-frozen globals
        # live in .bss. Clear before establishing the stack (same shape as the
        # direct face).
        la t0, __bss_start
        la t1, __bss_end
    1:  bgeu t0, t1, 2f
        sd zero, 0(t0)
        addi t0, t0, 8
        j 1b
    2:
        la sp, kernel_boot_stack_top
        li ra, 0
        li fp, 0
        call {rust_image_main}
    3:  wfi
        j 3b
    "#,
    rust_image_main = sym rust_image_main,
);

// The shared self-bootstrap helpers are used only by the two direct-boot faces
// (`bootface` on riscv64, `bootface_a64` on aarch64). The aarch64 v1 receiver
// product (`fw-aarch64-uefi-recv`) does not boot itself, so neither the
// helpers nor `bootface_a64` are reachable there — leaving them compiled in
// would produce eight `never used` warnings for code that cannot run.
#[cfg(any(
    target_arch = "riscv64",
    all(target_arch = "aarch64", not(feature = "fw-aarch64-uefi-recv"))
))]
mod bootface_common;

#[cfg(target_arch = "riscv64")]
mod bootface;

#[cfg(all(target_arch = "aarch64", not(feature = "fw-aarch64-uefi-recv")))]
mod bootface_a64;

/// Rust-surface entry (x86_64 shape; aarch64/riscv64 have their own wiring
/// below): banner + x86-64 image entry: boot-shim builds the tables, enables
/// paging, then jumps absolutely into this image's high-half `_start` with
/// handoff register `rbx` = physical address of the handoff arena. After
/// clearing `.bss`, `_start`'s entry trampoline moves `rbx` into the SysV first
/// argument `rdi`, so the Rust surface receives it like an ordinary function
/// argument; `arena_pa == 0` only means the jumper did not hand off (x86 has no
/// direct-boot self-bootstrap face), in which case we halt honestly instead of
/// dereferencing a null pointer.
///
/// Before the handoff protocol was wired up this used to be an "print one line
/// and park" observation point; it now calls `arch_boot_resume_v1`, sharing the
/// same v1 decoding and additive resume with aarch64.
#[cfg(target_arch = "x86_64")]
fn rust_image_main(arena_pa: usize) -> ! {
    // Touch the anchor: reference it once on the run path so the anchor static
    // and the kernel boot graph it points to are pulled into the link even at
    // archive-member granularity (KEEP is the second, link-time safeguard).
    let _kernel_entry: usize = black_box(KERNEL_ENTRY_ANCHOR as usize);

    if arena_pa == 0 {
        early_console::write_str(
            "### minix-rs kernel-image: no handoff arena (x86 has no direct-boot face); halting\n",
        );
        return halt();
    }
    early_console::write_str(
        "### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, x86_64)\n",
    );
    minix_kernel::arch_boot_resume_v1(arena_pa as u64)
}

/// aarch64 image entry (v1 receiver product, `fw-aarch64-uefi-recv`): boot-shim
/// builds the tables + enables translation, then jumps absolutely into this
/// image's high-half `_start` with `x0` = physical address of the handoff
/// arena (identity reachable). `_start`'s `bl` leaves `x0` untouched, so it
/// arrives as the first argument.
///
/// This image links at the high half (`aarch64.ld`'s `KERN_VIRT_BASE`) and
/// hands over to `minix_kernel::arch_boot_resume_v1`: it decodes the seven
/// payload partitions from the arena, copies them into the landing area
/// inside this image's `.bss`, validates `KernelInfo`, then runs the
/// additive-only high-half resume (record root, build DM, jump to kmain) and
/// **never rebuilds the root** — the root was built by boot-shim and is active
/// right now; zeroing it via `new_from_page` would immediately destroy our own
/// instruction-fetch mapping.
///
/// The direct-`-kernel` form is a **different build product**
/// (`fw-aarch64-none`, whose entry is `bootface_a64::bootface_a64`);
/// replaced the old `x0 == 0` run-time election because no firmware promises
/// `x0` is zero on a direct boot. A stray zero here means the shim failed to
/// hand off, not that another boot form was requested, so this halts honestly.
#[cfg(all(target_arch = "aarch64", feature = "fw-aarch64-uefi-recv"))]
fn rust_image_main(arena_pa: usize) -> ! {
    let _kernel_entry: usize = black_box(KERNEL_ENTRY_ANCHOR as usize);
    if arena_pa == 0 {
        early_console::write_str(
            "### minix-rs kernel-image: no handoff arena (x0 == 0), halting\n",
        );
        return halt();
    }
    // Use the TTBR1 high-half MMIO alias (this image's own HIGH_MMIO_LIVE
    // global) to prove the cross-image high-half console works; the resume
    // path sets it again internally (idempotent).
    early_console::use_high_mmio_window();
    early_console::write_str(
        "### minix-rs kernel-image: resuming high-half boot (handoff v1 arena)\n",
    );
    minix_kernel::arch_boot_resume_v1(arena_pa as u64)
}

/// aarch64 image entry (direct `-kernel` product, `fw-aarch64-none`): QEMU
/// passes no handoff arena, so the image is its own bootstrapper through the
/// `bootface_a64` self-bootstrap face. Built as a separate product —
/// the entry form is decided at build time, never guessed from a register.
#[cfg(all(target_arch = "aarch64", not(feature = "fw-aarch64-uefi-recv")))]
fn rust_image_main(_arena_pa: usize) -> ! {
    let _kernel_entry: usize = black_box(KERNEL_ENTRY_ANCHOR as usize);
    bootface_a64::bootface_a64()
}

/// riscv64 image entry: kernel-image is its own bootstrapper (no cross-image
/// handoff, no BootHandoff). The entry asm has already cleared `.bss` (the
/// common precondition), and a0/a1 land as two arguments; the real work is
/// in `bootface`: decode the DTB memmap from a1 → BootFileTable (DTB /chosen,
/// gated by magic) → load 12 modules → `minix_kernel::arch_boot` passes the
/// validation gate. The spare `a2` channel was retired (no in-repo producer).
#[cfg(all(target_arch = "riscv64", not(feature = "fw-riscv64-uboot")))]
fn rust_image_main(boot_hart: u64, dtb_phys: u64) -> ! {
    bootface::bootface(boot_hart, dtb_phys)
}

/// Receiver product: `a0` = v1 handoff arena PA from the boot-shim's
/// `enter_kernel_image_v1` jump (`fence.i; jr` with `a0` = arena). Same v1
/// decoding and additive resume as x86_64/aarch64; the bootstrap root built
/// by the boot-shim is already live and must never be rebuilt.
#[cfg(all(target_arch = "riscv64", feature = "fw-riscv64-uboot"))]
fn rust_image_main(arena_pa: usize) -> ! {
    if arena_pa == 0 {
        early_console::write_str(
            "### minix-rs kernel-image: no handoff arena (a0 == 0), halting\n",
        );
        halt();
    }
    let _kernel_entry: usize = core::hint::black_box(KERNEL_ENTRY_ANCHOR as usize);
    early_console::write_str(
        "### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, riscv64)\n",
    );
    minix_kernel::arch_boot_resume_v1(arena_pa as u64)
}

fn halt() -> ! {
    loop {
        // Halt and park with interrupts disabled. No memory writes, no stack
        // use.
        // - x86_64: `cli` + `hlt`;
        // - aarch64: `wfi` (this image does not enable WFI trap control, and
        //   the entry state will be defined by the future handoff protocol;
        //   here we only need to guarantee parking);
        // - riscv64: the same-named `wfi` (usable in S-mode; whether
        //   `mstatus.TW` traps it depends on the OpenSBI configuration, the
        //   same unwired entry-state boundary).
        #[cfg(target_arch = "x86_64")]
        unsafe {
            asm!("cli", "hlt", options(nomem, nostack))
        }
        #[cfg(target_arch = "aarch64")]
        unsafe {
            asm!("wfi", options(nomem, nostack))
        }
        #[cfg(target_arch = "riscv64")]
        unsafe {
            asm!("wfi", options(nomem, nostack))
        }
    }
}

#[panic_handler]
fn panic(info: &PanicInfo) -> ! {
    // The image-time panic surface cannot reach the formatting machinery (no
    // heap dependency): write the panic message + location into the early
    // console through a fixed-size stack buffer, then park (debugging need: a
    // bare "PANIC" line cannot locate anything, the payload is mandatory).
    early_console::write_str("### minix-rs kernel image: PANIC — ");
    struct StackWriter<'a> {
        buf: &'a mut [u8],
        pos: usize,
    }
    impl core::fmt::Write for StackWriter<'_> {
        fn write_str(&mut self, s: &str) -> core::fmt::Result {
            for &b in s.as_bytes() {
                if self.pos >= self.buf.len() {
                    break;
                }
                self.buf[self.pos] = b;
                self.pos += 1;
            }
            Ok(())
        }
    }
    let mut buf = [0u8; 200];
    let mut w = StackWriter { buf: &mut buf, pos: 0 };
    // `write_fmt` on `PanicInfo` renders the message; append the location.
    let _ = core::fmt::write(&mut w, format_args!("{info}"));
    let n = w.pos;
    // The 200-byte cap can truncate mid-`char`, so validate rather than
    // assume ASCII: a non-UTF-8 tail falls back to a shorter valid prefix
    // (`utf8::floor`-style loop) instead of UB via `from_utf8_unchecked`.
    let mut end = n;
    while end > 0 && core::str::from_utf8(&buf[..end]).is_err() {
        end -= 1;
    }
    let text = core::str::from_utf8(&buf[..end]).unwrap_or("");
    early_console::write_str(text);
    early_console::write_str(" — halting\n");
    halt()
}

// ── Minimal image-time bump allocator ──────────────────────────────
//
// Once the kernel boot graph is pulled into the link through the anchor, the
// alloc-surface symbols (__rust_alloc etc.) enter the link requirements, and
// the bin must supply a global_allocator. This one only satisfies the "image
// link surface": a one-shot bump over a static region, never reclaimed
// (dealloc is a contract-safe no-op). The real heap initialization for the
// running kernel (C counterpart: the kmalloc/mempool init half) belongs to the
// entry-wiring work and is not decided here.

/// 1 MiB: sized for the link surface and minimal early boot, not a runtime
/// quota promise. Raised from 128 KiB to 1 MiB: `.bss` is zeroed by the entry
/// asm (so the cursor is trustworthy), and any boot leg that uses the heap
/// (including panic diagnostics) needs module-scale headroom; module copying
/// itself goes through physical bump scratch pages and does not consume the
/// heap (see `bootface`). Note that heap width moves the image span:
/// `check-layout.sh` L9 measures the ELF span with readelf (last segment
/// VMA+memsz − first segment VMA) and reconciles it against the `KERN_SIZE`
/// literal in `bootface.rs` (wider heap → wider span → L9 fails immediately);
/// do not open a symbol section in `.ld` (one more PT_LOAD pushes the span off
/// a 2 MiB multiple and breaks L5/L7 — tried and reverted).
const IMAGE_HEAP_LEN: usize = 1024 * 1024;

/// The image heap body. Confirmed issue: `static IMAGE_HEAP = [0; N]` that is
/// only addressed via `as_ptr()` is treated by rustc as a read-only constant
/// placed in `.rodata` — and the bump allocator writes into it! Use
/// `static mut` instead (no safe references, only `&raw` address arithmetic);
/// the zero-initialized object lands in `.bss`, matching "writable heap"
/// semantics and removing the latent misbehavior of writing a read-only
/// section once page protection is active (all three architectures benefit:
/// x86/aarch64 currently go through boot-shim and do not expose it — latent
/// debt).
static mut IMAGE_HEAP: [u8; IMAGE_HEAP_LEN] = [0; IMAGE_HEAP_LEN];

struct ImageBump {
    cursor: AtomicUsize,
}

impl ImageBump {
    const fn new() -> Self {
        Self {
            cursor: AtomicUsize::new(0),
        }
    }
}

unsafe impl GlobalAlloc for ImageBump {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        // SAFETY: image-time single-threaded phase with no prior concurrency
        // contract (the boot CPU is exclusive); the atomic cursor only
        // satisfies GlobalAlloc's &self contract; all bounds are checked
        // explicitly.
        let old = self
            .cursor
            .fetch_update(Ordering::Relaxed, Ordering::Relaxed, |cur| {
                let aligned = cur.checked_add(layout.align() - 1)? & !(layout.align() - 1);
                let end = aligned.checked_add(layout.size())?;
                (end <= IMAGE_HEAP_LEN).then_some(end)
            });
        match old {
            // SAFETY: `IMAGE_HEAP` is the exclusive image-time heap region,
            // written only by this allocator through address arithmetic (no
            // concurrent references); the offset is explicitly bounded by
            // `end <= IMAGE_HEAP_LEN` above.
            //
            // `fetch_update` returns the PREVIOUS cursor, not the new end
            // (a previous revision subtracted `layout.size()` from it and
            // handed out blocks *behind* the cursor: the first allocation
            // underflowed to `-size`, and every later block overlapped its
            // predecessor, so any two live allocations aliased — the
            // test-shim bootmarks DM pass died on a corrupted candidate
            // vector because of it).
            Ok(prev) => unsafe {
                let aligned = (prev + layout.align() - 1) & !(layout.align() - 1);
                (&raw const IMAGE_HEAP).cast::<u8>().add(aligned) as *mut u8
            },
            // Arena exhausted: hand back null, which the `GlobalAlloc` contract
            // turns into the caller's allocation failure.
            Err(_) => core::ptr::null_mut(),
        }
    }

    unsafe fn dealloc(&self, _ptr: *mut u8, _layout: Layout) {
        // The image-time bump never reclaims: the one-shot phase has no
        // paired-free need; the real reclamation surface lands with the heap
        // design (at which point this allocator retires entirely).
    }
}

#[global_allocator]
static IMAGE_ALLOCATOR: ImageBump = ImageBump::new();
