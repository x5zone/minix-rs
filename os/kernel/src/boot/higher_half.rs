//! Higher-half kernel transition abstraction.
//!
//! After paging is enabled, the CPU still executes at low addresses
//! (identity-mapped). This trait provides the architecture-specific
//! mechanism to switch the stack pointer and jump to the kernel's
//! high virtual address entry point (kmain).
//!
//! Corresponds to Minix3 `head.S` `multiboot_init` (i386) and `earm/mpx.S` /
//! `earm/head.S` entry transition.
//!
//! See 02-higher-half-kernel.md §3.4 and §4.3 for design rationale.

use minix_boot::KernelInfo;
use minix_types::VirBytes;

/// Abstraction for the higher-half kernel transition.
///
/// Each architecture implements this trait to provide the low-level
/// mechanism for switching from identity-mapped execution to the
/// kernel's high virtual address space.
///
/// # Why a trait instead of `#[cfg(target_arch)]`?
///
/// 1. **Architecture isolation**: Each arch's implementation is completely
///    different (x86-64 uses `mov rsp + call`, aarch64 uses `mov sp + br`,
///    riscv64 uses `mv sp + jalr`). The trait encapsulates these differences.
/// 2. **Uniform call site**: the boot tail (`arch_boot_finish`) calls
///    `HigherHalf::jump_to_kmain()` without `#[cfg]` conditionals.
/// 3. **Testability**: Mock implementations verify the signature only; the
///    `-> !` return makes call sequencing unobservable. Entry SP/PC/FP
///    contracts are verified by the QEMU carrier's `kmain_verify`.
/// Derive and validate the high kernel stack top once for all three
/// architectures. The `-> !` jump is arch-specific; this guard is not.
pub(crate) fn checked_kern_stack_top(kinfo: &KernelInfo) -> VirBytes {
    let stack_top = kinfo.kern_stack_top();
    assert_eq!(
        stack_top.0 & 0xF,
        0,
        "jump_to_kmain: kern_stack_top must be 16-byte aligned"
    );
    stack_top
}

pub trait HigherHalf {
    /// Perform the higher-half transition: switch stack to high address
    /// and jump to kmain.
    ///
    /// # Arguments
    ///
    /// - `kinfo`: Pointer to KernelInfo, passed as the first argument to kmain
    ///
    /// # Safety
    ///
    /// Caller must ensure:
    /// - Paging is enabled with both identity and kernel high mappings
    /// - `kinfo` pointer is valid and accessible in the current execution view
    ///   (high-half address, or the direct-core leg's identity-mapped alias)
    /// - This is called exactly once, from the boot CPU; the stack top is
    ///   derived from `kinfo.kern_stack_top()` inside the implementation
    unsafe fn jump_to_kmain(kinfo: &KernelInfo) -> !;
}

#[cfg(test)]
mod tests {
    use super::checked_kern_stack_top;
    use minix_boot::{BootReport, KernelInfo, RamAuthority};
    use minix_types::{PhysBytes, VirBytes};

    #[test]
    #[should_panic(expected = "16-byte aligned")]
    fn checked_stack_top_rejects_unaligned_derived_value() {
        let info = KernelInfo {
            report: BootReport {
                memmap: &[],
                reserved_regions: &[],
                source_records: &[],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0001),
                kern_phys_base: PhysBytes(0x20_0000),
                kern_size: 0x20_0000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
            },
            authority: RamAuthority::DTB,
        };
        let _ = checked_kern_stack_top(&info);
    }
}
