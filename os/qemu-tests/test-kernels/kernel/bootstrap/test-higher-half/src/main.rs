//! Test: higher-half kernel transition (x86_64).
//!
//! Verifies that after paging is enabled and the HigherHalf trait performs
//! the stack/PC switch, execution reaches kmain at a high virtual address
//! with correct stack alignment and frame pointer.
//!
//! Boot flow: UEFI → identity mapping → kernel mapping → enable paging →
//!   HigherHalf::jump_to_kmain → kmain (qemu_test) → verify SP/PC/FP

#![no_std]
#![no_main]

use boot_shim::uefi_helpers;
use core::arch::asm;
use core::panic::PanicInfo;
use minix_arch::pt_alloc;
use minix_boot::{BootReport, RamAuthority};
use minix_kernel::boot_alloc;
use minix_plat::x86_64::early_console;
use minix_types::{PhysBytes, VirBytes};
use uefi::prelude::*;

// UEFI test kernels allocate only while boot services are alive (build_memmap
// etc.); boot-shim's pool allocator covers exactly that window. See
// uefi_helpers::UefiPoolAllocator for why the registration lives here and not
// in boot-shim itself.
#[global_allocator]
static ALLOCATOR: boot_shim::uefi_helpers::UefiPoolAllocator =
    boot_shim::uefi_helpers::UefiPoolAllocator;

#[entry]
fn main() -> Status {
    // UEFI firmware loads the PE at its runtime address: the kernel's
    // identity window must cover the real image, not a hard-coded base
    // (after BOOT-SCOPE 2a the window is minimal).
    let (image_lo, image_hi) = uefi_helpers::shim_image_window();
    let image_base = image_lo & !0x001F_FFFF;
    let image_end = (image_hi + 0x001F_FFFF) & !0x001F_FFFF;

    early_console::write_str(
        "### test_higher_half (x86_64): verifying higher-half transition...\n",
    );

    // 1. UEFI boot preparation — use individual helpers (no kernel.elf needed)
    let root_page = uefi_helpers::alloc_root_page();
    let (bump_base, bump_end) = uefi_helpers::alloc_bump_region(64);

    // --- Below this point, UEFI boot services are gone ---
    // Gate 4 (path A): keep the final map returned by the exit function and
    // classify it immediately — the map used for classification is the map
    // used for exit (design doc §2.7).
    let (memmap, reserved_regions) = uefi_helpers::exit_boot_services_and_classify();
    let report = BootReport {
        memmap,
        reserved_regions,
        kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
        kern_phys_base: PhysBytes(image_base),
        kern_size: image_end - image_base,
        boot_modules: &[],
        platform_sources: &[],
        param_buf: &[],
        source_records: &[],
    };

    // 2. Register boot-stage page table allocator
    boot_alloc::init_boot_pt_alloc(bump_base, bump_end);
    pt_alloc::register(boot_alloc::boot_pt_alloc);

    // 3. arch_boot performs identity map + kernel map + enable paging,
    //    then calls HigherHalf::jump_to_kmain which switches to high
    //    address and calls kmain. kmain (qemu_test) verifies SP/PC/FP
    //    invariants and prints TEST_RESULT.
    //    This function never returns.
    minix_kernel::arch_boot(&report, RamAuthority::UEFI, root_page);
}

#[panic_handler]
fn panic(_info: &PanicInfo) -> ! {
    early_console::write_str("### PANIC in test-higher-half ###\n");
    loop {
        unsafe {
            asm!("hlt", options(nomem, nostack));
        }
    }
}
