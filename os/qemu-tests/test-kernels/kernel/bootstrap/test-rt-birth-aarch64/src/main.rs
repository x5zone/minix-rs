//! Test: first minix-rt freestanding user binary on aarch64 (the
//! aarch64 leg of the three-arch CPL3 birth chain; AAVMF carrier).
//!
//! Mirrors the x86 `test-rt-birth` and riscv64 carriers: the kernel loads
//! the embedded `rt-birth` ELF through the production boot path
//! (`init_proc_and_boot`'s VM branch: `load_vm_elf` segments + stack +
//! ps_strings + `build_cpu_context`), publishes the MINIX_KERNINFO page
//! (`init_kerninfo`), and hands the CPU over via `switch_to_user`. The
//! birth chain (aarch64 `_start` → `rt_birth`) parses the descriptor,
//! queries kerninfo through the real `svc` trap, emits its evidence on the
//! kernel console through SYS_DIAGCTL, and finally forces a panic whose
//! render routes through the same diagnostic channel.
//!
//! # aarch64 trap leg
//!
//! The production aarch64 `VBAR_EL1` vector is a diagnostic-only stub
//! — no EL0 syscall entry exists in the production kernel yet. This carrier
//! supplies the missing leg itself: after `init_protection` it re-points
//! `VBAR_EL1` at a carrier vector table whose EL0-sync slot handles SVC:
//! save the EL0 register file → Rust dispatch → `eret` (ELR_EL1 already
//! holds the instruction AFTER `svc`, so no PC fix-up) implementing the two
//! calls the birth chain needs:
//!   - `MINIX_KERNINFO` (6): OK + kerninfo page VA in x1,
//!   - KERNEL_CALL leg (0): the message rides at x0 (`m_type` = call);
//!     SYS_DIAGCTL code 1 renders the user buffer on the kernel console.
//! Everything else answers `-ENOSYS`. The register ABI is documented in
//! `minix-sys/src/arch_trap.rs` (x8 = call number, x0/x1 operands and
//! return pair).
//!
//! # Boot flow
//!
//! AAVMF (QEMU virt UEFI firmware) → this .efi → hand-built
//! `KernelInfo` → production phases in kmain order. Deviations from
//! the x86 sibling, each bounded: clock init skipped (a no-tick,
//! single-process story), `smp_init` skipped (one core runs everything; SMP
//! parity is deferred). The platform global is installed through
//! `init_from_kinfo` (aarch64 uses ACPI/UEFI handoff, not a raw DTB pointer).
//!
//! PASS = the run script (qemu-tests/test-rt-birth-aarch64.sh) finds the
//! birth chain's serial markers (descriptor parse, kerninfo ready +
//! user_sp, `RT-BIRTH MAIN OK`, panic render check).

#![no_std]
#![no_main]

extern crate alloc;

use core::arch::asm;
use core::panic::PanicInfo;
use core::alloc::{GlobalAlloc, Layout};

use minix_arch::arm64::paging::AArch64Paging;
use minix_arch::pt_alloc;
use minix_types::{PhysBytes, VirBytes};
use minix_plat::arm64::early_console;
use minix_kernel::boot_alloc;
use minix_platform;
use minix_boot::{BootReport, KernelInfo, BootModule, MemoryRegion};
use boot_shim::uefi_helpers;
use uefi::prelude::*;

// ── Hybrid allocator: UEFI boot services → bump after exit ──
#[unsafe(link_section = ".bss")]
static mut HEAP: [u8; 0x200000] = [0u8; 0x200000]; // 2 MiB

static mut BOOT_SERVICES_EXITED: bool = false;

struct HybridAllocator;

unsafe impl GlobalAlloc for HybridAllocator {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        unsafe {
            if !BOOT_SERVICES_EXITED {
                let size = if layout.align() > 8 { layout.size() + layout.align() } else { layout.size() };
                match uefi::boot::allocate_pool(uefi::mem::memory_map::MemoryType::LOADER_DATA, size) {
                    Ok(ptr) => ptr.as_ptr() as *mut u8,
                    Err(_) => core::ptr::null_mut(),
                }
            } else {
                static mut HEAP_PTR: usize = 0;
                let align = layout.align();
                let size = layout.size();
                let base = core::ptr::addr_of_mut!(HEAP) as usize;
                let heap_len = 0x200000;
                let current = HEAP_PTR;
                let aligned = (current + align - 1) & !(align - 1);
                let next = aligned + size;
                if next > heap_len || aligned < current {
                    return core::ptr::null_mut();
                }
                // Advance the bump cursor (see test-sysboot: a missing store
                // aliases every live post-EBS allocation).
                HEAP_PTR = next;
                (base + aligned) as *mut u8
            }
        }
    }
    unsafe fn dealloc(&self, _ptr: *mut u8, _layout: Layout) {}
}

#[global_allocator]
static ALLOCATOR: HybridAllocator = HybridAllocator;

/// QEMU virt DRAM window, sized to the `-m 256M` the run script passes.
/// A static window (not the UEFI map) is deliberate: the boot-DM coverage
/// and the page-table walk channel must span the LOADER_DATA pool our own
/// page-table pages come from, which `build_memmap()` (CONVENTIONAL only)
/// would leave out — live: walking the root page through the kernel DM
/// took an EL1 translation fault at far = DM + 0x4cb43000.
/// Placeholder module span: real RAM inside MEMMAP (name-only slots at
/// Phase C are DEFERRED; the span exists so the boot identity windows are
/// real `[start, end)` ranges, never empty).
const PLACEHOLDER_SPAN: u64 = 0x4100_0000;

static MEMMAP: [MemoryRegion; 1] = [MemoryRegion {
    base: PhysBytes(0x4000_0000),
    len: 0x1000_0000,
}];

// All 12 slots carry a real (non-empty) span: `arch_boot_impl`'s
// `push_module_windows` turns every entry into an identity window and
// `BootWindows::push` rejects empty `[0x0,0x0)` ranges, while
// `init_proc_and_boot` requires exactly 12 entries. Name-only slots are
// DEFERRED at Phase C; the vm slot is re-pointed at the real stub below.
static mut BOOT_MODULES: [BootModule; 12] = [
    BootModule {
        name: "ds",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "rs",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "pm",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "sched",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "vfs",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "memory",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "tty",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "mib",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "vm",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "pfs",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "mfs",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
    BootModule {
        name: "init",
        start: PhysBytes(PLACEHOLDER_SPAN),
        len: 64,
    },
];



/// The rt-birth user image, embedded at kernel build time (the run script
/// builds `rt-birth` for aarch64-unknown-none first and passes the artifact
/// path in `RT_BIRTH_ELF_PATH`). The kernel identity-maps its own image, so
/// the blob is readable through VA = PA during `load_vm_elf`.
/// Page-alignment wrapper (the vm_handoff deduction contract: the boot
/// module start must be page-aligned — this fixes the `deduction start
/// 0x4c42c43e must be page-aligned` failure in the run_all
/// rt-birth-aarch64 leg; the riscv sibling carrier has the same fix).
#[repr(C, align(4096))]
struct PageAlignedElf<const N: usize>([u8; N]);
static RT_BIRTH_ELF_BYTES: PageAlignedElf<{ include_bytes!(env!("RT_BIRTH_ELF_PATH")).len() }> =
    PageAlignedElf(*include_bytes!(env!("RT_BIRTH_ELF_PATH")));
static RT_BIRTH_ELF: &[u8] = &RT_BIRTH_ELF_BYTES.0;

// ── EL0 SVC vector table (the aarch64 trap leg) ──
//
// VBAR_EL1 must be 2 KiB aligned. Sixteen 128-byte slots; only the
// EL0-sync slot (index 8, offset 0x400) carries real work — the others
// branch to a halt loop (a fault from the wrong level is a carrier bug
// and should stop loudly rather than run on).
//
// Frame layout on the kernel stack (34 × 8 bytes): x0..x30 at indices
// 0..=30, elr at 31, spsr at 32. `sp` is saved/restored around the frame
// (the birth chain's own stack pointer travels in x-— actually the saved
// register file's sp is not in x0-x30; the EL0 sp comes from SP_EL0, which
// this carrier does not need to preserve because the birth chain never
// returns to EL0 from a trap it did not itself cause — it spins in its
// panic handler. The handler therefore only needs x0-x30 + elr + spsr.
/// Kernel stack for the EL0→EL1 vector (32 KiB). The vector loads its top
/// on entry (see the handler comment: SP_EL1 is not installable here).
static mut KSTACK: [u8; 0x8000] = [0u8; 0x8000];

core::arch::global_asm!(
    ".global rt_birth_kstack_top",
    ".set rt_birth_kstack_top, {top} + 0x8000",
    top = sym KSTACK,
);

core::arch::global_asm!(
    ".section .text.vec",
    ".globl rt_birth_vectors",
    ".align 11",              // 2 KiB alignment (VBAR_EL1 contract)
    "rt_birth_vectors:",
    // ── 0x000: Current EL with SP0 (sync) ──
    "b 1f",
    ".align 7",
    // ── 0x080: Current EL with SP0 (irq) ──
    "b 1f",
    ".align 7",
    // ── 0x100: Current EL with SP0 (fiq) ──
    "b 1f",
    ".align 7",
    // ── 0x180: Current EL with SP0 (serror) ──
    "b 1f",
    ".align 7",
    // ── 0x200: Current EL with SPx (sync) — kernel-side fault diag ──
    "b rt_birth_el1_sync",
    ".align 7",
    // ── 0x280: Current EL with SPx (irq) ──
    "b 1f",
    ".align 7",
    // ── 0x300: Current EL with SPx (fiq) ──
    "b 1f",
    ".align 7",
    // ── 0x380: Current EL with SPx (serror) ──
    "b 1f",
    ".align 7",
    // ── 0x400: Lower EL using AArch64 (sync) — the SVC entry ──
    "b rt_birth_el0_sync",
    ".align 7",
    // ── 0x480: Lower EL using AArch64 (irq) ──
    "b 1f",
    ".align 7",
    // ── 0x500: Lower EL using AArch64 (fiq) ──
    "b 1f",
    ".align 7",
    // ── 0x580: Lower EL using AArch64 (serror) ──
    "b 1f",
    ".align 7",
    // ── 0x600: Lower EL using AArch32 (sync) ──
    "b 1f",
    ".align 7",
    // ── 0x680: Lower EL using AArch32 (irq) ──
    "b 1f",
    ".align 7",
    // ── 0x700: Lower EL using AArch32 (fiq) ──
    "b 1f",
    ".align 7",
    // ── 0x780: Lower EL using AArch32 (serror) ──
    "b 1f",
    // 1: wrong-level halt (also the fall-through target of unused slots).
    "1:",
    "wfe",
    "b 1b",
);

// EL1-side fault diagnostic: without it a kernel-mode fault would enter
// the silent halt slot and the carrier would look hung (live-observed:
// the boot died after "kerninfo page published" with no firmware report
// because our own VBAR_EL1 was already installed).
core::arch::global_asm!(
    ".section .text.el1sync",
    ".globl rt_birth_el1_sync",
    ".align 2",
    "rt_birth_el1_sync:",
    "sub sp, sp, #(4*8)",
    "str x0, [sp, #0]",
    "str x1, [sp, #8]",
    "str x2, [sp, #16]",
    "str x30, [sp, #24]",
    "mrs x0, esr_el1",
    "mrs x1, elr_el1",
    "mrs x2, far_el1",
    "bl rt_birth_el1_fault_report",
    "ldr x30, [sp, #24]",
    "add sp, sp, #(4*8)",
    "1:",
    "wfe",
    "b 1b",
);

core::arch::global_asm!(
    ".section .text.el0sync",
    ".globl rt_birth_el0_sync",
    ".align 2",
    "rt_birth_el0_sync:",
    // Establish this handler's kernel stack FIRST: SP_EL1 (the stack the
    // CPU switches to on EL0→EL1 entry) is firmware-owned on AAVMF and
    // was never installable, so the vector loads its own .bss stack top.
    "adrp x9, rt_birth_kstack_top",
    "add x9, x9, :lo12:rt_birth_kstack_top",
    "mov sp, x9",
    "sub sp, sp, #(34*8)",
    "stp x0, x1, [sp, #0]",
    "stp x2, x3, [sp, #16]",
    "stp x4, x5, [sp, #32]",
    "stp x6, x7, [sp, #48]",
    "stp x8, x9, [sp, #64]",
    "stp x10, x11, [sp, #80]",
    "stp x12, x13, [sp, #96]",
    "stp x14, x15, [sp, #112]",
    "stp x16, x17, [sp, #128]",
    "stp x18, x19, [sp, #144]",
    "stp x20, x21, [sp, #160]",
    "stp x22, x23, [sp, #176]",
    "stp x24, x25, [sp, #192]",
    "stp x26, x27, [sp, #208]",
    "stp x28, x29, [sp, #224]",
    "str x30, [sp, #240]",
    "mrs x9, elr_el1",
    "str x9, [sp, #248]",
    "mrs x9, spsr_el1",
    "str x9, [sp, #256]",
    "mov x0, sp",
    "bl rt_birth_svc_dispatch",
    "ldr x9, [sp, #256]",
    "msr spsr_el1, x9",
    "ldr x9, [sp, #248]",
    "msr elr_el1, x9",
    "ldp x0, x1, [sp, #0]",
    "ldp x2, x3, [sp, #16]",
    "ldp x4, x5, [sp, #32]",
    "ldp x6, x7, [sp, #48]",
    "ldp x8, x9, [sp, #64]",
    "ldp x10, x11, [sp, #80]",
    "ldp x12, x13, [sp, #96]",
    "ldp x14, x15, [sp, #112]",
    "ldp x16, x17, [sp, #128]",
    "ldp x18, x19, [sp, #144]",
    "ldp x20, x21, [sp, #160]",
    "ldp x22, x23, [sp, #176]",
    "ldp x24, x25, [sp, #192]",
    "ldp x26, x27, [sp, #208]",
    "ldp x28, x29, [sp, #224]",
    "ldr x30, [sp, #240]",
    "add sp, sp, #(34*8)",
    "eret",
);

/// Frame indices for the registers the dispatch reads/writes.
const IDX_X0: usize = 0;
const IDX_X1: usize = 1;
const IDX_X8: usize = 8;
const IDX_ELR: usize = 31;
const IDX_SPSR: usize = 32;

/// MINIX_KERNINFO call number (C ipcconst.h:12).
const KERNINFO_NR: usize = 6;
/// KERNEL_CALL message-leg trap number.
const KERNEL_CALL_TRAP_NR: usize = 0;
/// -ENOSYS.
const ENOSYS: u64 = 38;
/// DIAGCTL code 1 = DIAG console output.
const DIAGCTL_CODE_DIAG: u64 = 1;
/// DIAGBUFSIZE cap.
const DIAGBUF_MAX: usize = 128;
/// ESR_EL1 EC field shift/mask (exception class at bits [31:26]).
const ESR_EC_SHIFT: u64 = 26;
const ESR_EC_MASK: u64 = 0x3F;
/// EC 0x15 = SVC instruction execution in AArch64 state.
const EC_SVC_AARCH64: u64 = 0x15;
/// EC=0b000111: SIMD/FP access trap (raised when FPEN gates it; the same
/// EC handled by `trap_dispatch.rs::aarch64_fpu_trap_body` in production).
const EC_FP_TRAP: u64 = 0x07;

static mut KMSG: [u8; 64] = [0u8; 64];
static mut DIAGBUF: [u8; DIAGBUF_MAX] = [0u8; DIAGBUF_MAX];

/// The svc dispatch — called from `rt_birth_el0_sync` with the frame base.
///
/// # Safety
///
/// `frame` points at the 34-slot frame the asm handler built on this CPU's
/// kernel stack; single-core carrier, no concurrent handlers.
#[unsafe(no_mangle)]
unsafe extern "C" fn rt_birth_svc_dispatch(frame: *mut u64) {
    let esr: u64;
    unsafe {
        asm!("mrs {}, esr_el1", out(reg) esr, options(nomem, nostack));
    }
    let ec = (esr >> ESR_EC_SHIFT) & ESR_EC_MASK;
    if ec == EC_FP_TRAP {
        // FPEN lazy-trap arm (single-process carrier shape): in the
        // production model user-class FPEN=0b01, and the kernel takes over
        // lazily after the first FP access traps (production arm =
        // `trap_dispatch.rs::aarch64_fpu_trap_body`, including ownership
        // switching). This carrier installs its own VBAR and bypasses the
        // production vector table, and it has only one user task — it
        // serves the trap by setting FPEN=0b11 and returning; the asm tail
        // restores the registers and eret-re-executes the trapping
        // instruction, so there is no ownership switch to speak of.
        // Previously this EC fell through to fatal (the third-layer
        // signature of the red rt-birth-aarch64 leg).
        unsafe {
            let mut cpacr: u64;
            core::arch::asm!("mrs {}, cpacr_el1", out(reg) cpacr, options(nomem, nostack));
            cpacr |= 0x0030_0000; // FPEN = 0b11
            core::arch::asm!("msr cpacr_el1, {}", in(reg) cpacr, options(nomem, nostack));
        }
        return;
    }
    if ec != EC_SVC_AARCH64 {
        let far: u64;
        unsafe {
            asm!("mrs {}, far_el1", out(reg) far, options(nomem, nostack));
        }
        early_console::write_str("  [svc] fatal: not an SVC ec=");
        early_console::write_hex(ec);
        early_console::write_str(" esr=");
        early_console::write_hex(esr);
        early_console::write_str(" elr=");
        early_console::write_hex(*frame.add(IDX_ELR));
        early_console::write_str(" far=");
        early_console::write_hex(far);
        early_console::write_str(" spsr=");
        early_console::write_hex(*frame.add(IDX_SPSR));
        early_console::write_str(" lr=");
        early_console::write_hex(*frame.add(30));
        let sp0: u64;
        unsafe {
            core::arch::asm!("mrs {}, sp_el0", out(reg) sp0, options(nomem, nostack));
        }
        early_console::write_str(" sp0=");
        early_console::write_hex(sp0);
        early_console::write_str(" x9=");
        early_console::write_hex(*frame.add(9));
        early_console::write_str(" x10=");
        early_console::write_hex(*frame.add(10));
        early_console::write_str(" x8=");
        early_console::write_hex(*frame.add(8));
        early_console::write_str("\n");
        // A2 forensics (hook authorized): the frame-offset reads above are
        // suspect (elr/lr did not match gdb), so ALSO print the hardware
        // elr_el1/far_el1 directly plus the elr offset relative to the user
        // image base (0x140000000 = USER_CODE_VA) — offline `nm rt-birth`
        // maps that offset to the exact symbol.
        {
            let hw_elr: u64;
            let hw_far: u64;
            unsafe {
                asm!("mrs {}, elr_el1", out(reg) hw_elr, options(nomem, nostack));
                asm!("mrs {}, far_el1", out(reg) hw_far, options(nomem, nostack));
            }
            early_console::write_str("  [a2] hw-elr=");
            early_console::write_hex(hw_elr);
            early_console::write_str(" hw-elr-off=0x");
            early_console::write_hex(hw_elr.wrapping_sub(0x140000000));
            early_console::write_str(" hw-far=");
            early_console::write_hex(hw_far);
            early_console::write_str("\n");
        }
        {
            let sctlr: u64;
            let ttbr0: u64;
            unsafe {
                asm!("mrs {}, sctlr_el1", out(reg) sctlr, options(nomem, nostack));
                asm!("mrs {}, ttbr0_el1", out(reg) ttbr0, options(nomem, nostack));
            }
            early_console::write_str("  [svc] sctlr=");
            early_console::write_hex(sctlr);
            early_console::write_str(" ttbr0=");
            early_console::write_hex(ttbr0);
            early_console::write_str("\n");
        }
        loop {
            unsafe { asm!("wfe", options(nomem, nostack)); }
        }
    }

    // `svc` sets ELR_EL1 to the NEXT instruction (AArch64 exception
    // semantics), so no PC fix-up is needed — the eret resumes past it.
    let call_nr = *frame.add(IDX_X8) as usize;
    match call_nr {
        KERNINFO_NR => {
            *frame.add(IDX_X0) = 0;
            *frame.add(IDX_X1) = minix_kernel::kerninfo::KERNINFO_USER_VA;
        }
        KERNEL_CALL_TRAP_NR => {
            // User memory (the message struct and the DIAGCTL buffer) is
            // accessible from EL1 with the PAN-safe read/write path: set
            // SPSR/CurrentEL PAN clear for the window via PSTATE.PAN.
            // PAN (Privileged Access Never) blocks EL1 access to EL0 pages;
            // the birth chain's message and DIAGCTL buffer live in user
            // memory, so clear it for the window and restore after. PAN is
            // SPSR_EL1 bit 22 (PSTATE.PAN); the mnemonic `msr pan, #imm`
            // is not accepted by the integrated assembler, so the bit is
            // flipped through a register.
            unsafe {
                asm!(
                    "mrs {t}, spsr_el1",
                    "bic {t}, {t}, #(1 << 22)",
                    "msr spsr_el1, {t}",
                    t = out(reg) _,
                    options(nomem, nostack),
                );
            }
            let ret = kernel_call_leg(*frame.add(IDX_X0), &raw mut KMSG, &raw mut DIAGBUF);
            unsafe {
                asm!(
                    "mrs {t}, spsr_el1",
                    "orr {t}, {t}, #(1 << 22)",
                    "msr spsr_el1, {t}",
                    t = out(reg) _,
                    options(nomem, nostack),
                );
            }
            *frame.add(IDX_X0) = ret;
        }
        _ => {
            *frame.add(IDX_X0) = ENOSYS;
            *frame.add(IDX_X1) = 0;
        }
    }
}

unsafe fn kernel_call_leg(msg_user: u64, kmsg: *mut [u8; 64], diagbuf: *mut [u8; DIAGBUF_MAX]) -> u64 {
    if msg_user == 0 {
        return minix_types::EINVAL as u64;
    }
    unsafe {
        core::ptr::copy_nonoverlapping(msg_user as *const u8, kmsg.cast(), 64);
    }
    let m_type = i32::from_le_bytes([(*kmsg)[4], (*kmsg)[5], (*kmsg)[6], (*kmsg)[7]]);
    if m_type != minix_types::SYS_DIAGCTL {
        return ENOSYS;
    }
    let code = u32::from_le_bytes([(*kmsg)[8], (*kmsg)[9], (*kmsg)[10], (*kmsg)[11]]) as u64;
    if code != DIAGCTL_CODE_DIAG {
        return ENOSYS;
    }
    let buf = u64::from_le_bytes([
        (*kmsg)[16], (*kmsg)[17], (*kmsg)[18], (*kmsg)[19],
        (*kmsg)[20], (*kmsg)[21], (*kmsg)[22], (*kmsg)[23],
    ]);
    let len = u64::from_le_bytes([
        (*kmsg)[24], (*kmsg)[25], (*kmsg)[26], (*kmsg)[27],
        (*kmsg)[28], (*kmsg)[29], (*kmsg)[30], (*kmsg)[31],
    ]) as usize;
    let n = len.min(DIAGBUF_MAX);
    if buf == 0 || n == 0 {
        return 0;
    }
    unsafe {
        core::ptr::copy_nonoverlapping(buf as *const u8, diagbuf as *mut u8, n);
    }
    let bytes: &[u8] = &*diagbuf;
    let end = bytes.iter().position(|&b| b == 0).unwrap_or(n);
    match core::str::from_utf8(&bytes[..end]) {
        Ok(s) => early_console::write_str(s),
        Err(_) => early_console::write_str("(non-utf8 diag)\n"),
    }
    0
}

/// Kernel-mode (EL1) fault reporter — see the `rt_birth_el1_sync` stub.
#[unsafe(no_mangle)]
extern "C" fn rt_birth_el1_fault_report(esr: u64, elr: u64, far: u64) {
    early_console::write_str("  [el1] fault esr=");
    early_console::write_hex(esr);
    early_console::write_str(" elr=");
    early_console::write_hex(elr);
    early_console::write_str(" far=");
    early_console::write_hex(far);
    early_console::write_str("\n");
}

/// The carrier vector-table symbol (asm-defined).
unsafe extern "C" {
    static rt_birth_vectors: u8;
}

#[entry]
fn main() -> Status {
    early_console::write_str("### test_rt_birth (aarch64): first minix-rt user binary on AAVMF\n");

    // 1. UEFI boot preparation (test-user-trap shape).
    let root_page = uefi_helpers::alloc_root_page();
    let (bump_base, bump_end) = uefi_helpers::alloc_bump_region(512);
    // SAFETY: single-threaded boot; BOOT_MODULES is read-only afterwards.
    let boot_modules: &'static [BootModule] = unsafe {
        let mods = &mut *core::ptr::addr_of_mut!(BOOT_MODULES);
        mods[8] = BootModule {
            name: "vm",
            start: PhysBytes(RT_BIRTH_ELF.as_ptr() as usize as u64),
            len: RT_BIRTH_ELF.len(),
        };
        // Publish the whole 12-slot array (D-081-A): the name-only slots carry
        // `PLACEHOLDER_SPAN` (real RAM, never `[0x0,0x0)`), and
        // `init_proc_and_boot` asserts the production `NR_BOOT_MODULES == 12`
        // contract (main.c:160-162) — a `[8..9]` prefix cannot ever satisfy it.
        &mods[..]
    };

    static mut PLATFORM_SOURCES: [minix_boot::PlatformDescSource; 4] = [
        minix_boot::PlatformDescSource::new(minix_boot::RSDP, PhysBytes(0));
        4
    ];
    // SAFETY: single-threaded boot; the array is filled once here and the
    // slice is read for the rest of the run.
    let platform_sources: &'static [minix_boot::PlatformDescSource] = unsafe {
        let sources = &mut *core::ptr::addr_of_mut!(PLATFORM_SOURCES);
        let n = uefi_helpers::find_platform_sources_into(sources);
        &sources[..n]
    };

    let memmap: &'static [MemoryRegion] = &MEMMAP;

    // Kernel image range, computed from the live image address: UEFI
    // relocates the .efi anywhere in DRAM, and both the boot-DM exclusion
    // and the VM bootstrap region selector key off `kern_phys_base`. The
    // hello-boot-aarch64 constant (0x4020_0000) was wrong for this image
    // and left the running image eligible for bootstrap allocations.
    let (image_lo, image_hi) = uefi_helpers::shim_image_window();
    let image_base = image_lo & !0x001F_FFFF;
    let image_end = (image_hi + 0x001F_FFFF) & !0x001F_FFFF;

    let kernel_info = KernelInfo {
            report: BootReport {
    kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
    kern_phys_base: PhysBytes(image_base),
    kern_size: image_end - image_base,
    param_buf: &[],
    reserved_regions: &[],
    source_records: &[],
            memmap,
            },
        // Kernel-stack TOP for SP_EL1. The carrier does not install SP_EL1
        // (AAVMF rejects the write — see the protection-phase note); its
        // vector loads `rt_birth_kstack_top` itself,
        so `KernelInfo` no longer
        // carries that value (wire v10 / D-062): the derived image-tail top
        // only feeds the 16-byte-alignment gate,
        and the trap leg's real
        // stack top lives in `rt_birth_kstack_top`.
        boot_modules,
        platform_sources,
        authority: minix_boot::RamAuthority::UEFI,
    };


    uefi_helpers::exit_boot_services();
    unsafe { BOOT_SERVICES_EXITED = true; }

    // 2. Paging (Phase A).
    boot_alloc::init_boot_pt_alloc(bump_base, bump_end);
    pt_alloc::register(boot_alloc::boot_pt_alloc);
    let _info = minix_kernel::arch_boot_impl::<minix_arch::arch::boot_arch::AArch64BootArch>(&kernel_info, root_page);
    early_console::write_str("  paging enabled\n");

    // Phase A.5: platform discovery FIRST (kmain order).
    unsafe { minix_platform::init_from_kinfo(&kernel_info) };
    early_console::write_str("  platform desc installed\n");

    // 3. Protection + trap entry.
    //
    // DEVIATION from the x86/riscv64 siblings (platform constraint, live
    // probed): the earlier production `init_protection` drove
    // `AArch64Protection::init`, whose body then was a single `msr SP_EL1`
    // write. On AAVMF that instruction takes a Synchronous Exception from
    // the firmware's EL1 context — the UEFI firmware owns SP_EL1 (it runs
    // with SPSel=1 on its own EL1 stack) and the write is rejected; the
    // probe bracketing pinned the fault to exactly that instruction
    // (fault PC == the `msr`, no output between the two markers). This is
    // the same root cause fixed in the production tree:
    // `AArch64Protection::init` is now a no-op under the EL1h model, since
    // `msr SP_EL1` is architecturally UNDEFINED when SPSel=1.
    //
    // The carrier therefore skips the production call and performs the
    // one thing the trap leg actually needs: install its own vector
    // table. The kernel stack for EL0→EL1 entry is established INSIDE
    // the vector (the handler loads it on entry), so no SP_EL1 write is
    // required at all. The production SP_EL1 hand-over belongs to the
    // real `jump_to_kmain` path, not to this bootstrap carrier.
    early_console::write_str("  protection: skipped (SP_EL1 is firmware-owned on AAVMF)\n");
    // The carrier's EL0-sync vector takes over VBAR_EL1 (the production
    // diagnostic table keeps no state).
    // SAFETY: the vector table is 2-KiB aligned (asm .align 11); VBAR_EL1
    // takes the base address with the low 11 bits ignored.
    unsafe {
        let vbar = &rt_birth_vectors as *const u8 as u64;
        asm!("msr vbar_el1, {}", in(reg) vbar, options(nomem, nostack));
    }
    early_console::write_str("  protection live; carrier vectors on VBAR_EL1\n");

    // 4. Kernel information page (Phase B.5).
    minix_kernel::init_kerninfo(&kernel_info);
    early_console::write_str("  kerninfo page published\n");

    // 5. Process table (Phase C) — the VM branch loads the embedded
    //    rt-birth ELF.
    minix_kernel::init_proc_and_boot(&kernel_info);
    minix_kernel::init_smp_state();
    early_console::write_str("  proc table + smp state initialized\n");

    // 6. BKL held; make the VM boot process (rt-birth) runnable.
    minix_kernel::smp::bkl_lock().transfer();
    {
        let table = unsafe { minix_kernel::proc_table_boot_unchecked() };
        {
            let vm = table
                .get_mut(minix_kernel::proc::proc_nr::VM_PROC_NR)
                .expect("VM boot proc exists");
            vm.trap_style = minix_kernel::PublicTrapStyle::FullContext;
        }
        table.rts_unset(
            minix_kernel::proc::proc_nr::VM_PROC_NR,
            minix_kernel::proc::RtsFlagsBits::PROC_STOP,
        );
    }
    early_console::write_str("  VM boot proc (rt-birth): runnable\n");

    // 7. Hand the CPU over — eret into the ELF entry at 5 GiB, EL0.
    //
    // CPACR_EL1.FPEN = 0b11 (the production code uses the same semantics,
    // not new semantics): this carrier's minimal bring-up does not call
    // `arch_init` (CPACR is written in `arch_init::init`, see
    // arch/src/arm64/arch_init.rs:41), while rt-birth's crt0 prologue
    // `stp d8-d15` (AArch64 ABI FP callee-saves) and the NEON memset
    // residue of the precompiled core (a build-std item still pending;
    // observed as elr=memset+0xe0, EC=0x7) both raise EC=0x7 under FPEN
    // gating — the production face is covered by arch_init, and this face
    // adds the same write before the handoff. The lazy gate
    // (FPEN=0b01 + trap arm) remains future work.
    unsafe {
        let mut cpacr: u64;
        core::arch::asm!("mrs {}, cpacr_el1", out(reg) cpacr, options(nomem, nostack));
        cpacr |= 0x0030_0000; // FPEN = 0b11
        core::arch::asm!("msr cpacr_el1, {}", in(reg) cpacr, options(nomem, nostack));
    }
    early_console::write_str("  entering scheduler (switch_to_user)\n");
    minix_kernel::switch_to_user();
}

#[allow(dead_code)]
fn fail() -> ! {
    early_console::write_str("### TEST_RESULT: FAIL test-rt-birth-aarch64 ###\n");
    loop { unsafe { asm!("wfe", options(nomem, nostack)); } }
}

#[panic_handler]
fn panic(info: &PanicInfo) -> ! {
    early_console::write_str("### PANIC in test-rt-birth-aarch64: ");
    if let Some(loc) = info.location() {
        early_console::write_str(loc.file());
        early_console::write_str(":");
        early_console::write_hex(loc.line() as u64);
    }
    early_console::write_str(" ");
    struct Console;
    impl core::fmt::Write for Console {
        fn write_str(&mut self, s: &str) -> core::fmt::Result {
            early_console::write_str(s);
            Ok(())
        }
    }
    let _ = core::fmt::write(&mut Console, format_args!("{}\n", info.message()));
    early_console::write_str(" ###\n");
    loop { unsafe { asm!("wfe", options(nomem, nostack)); } }
}
