//! Full boot-chain test kernel — exercises the real AArch64Paging trait via UEFI.
//!
//! Uses the same boot path as the real kernel:
//!   UEFI boot helpers → arch_boot_impl (paging setup) → test output
//!
//! See hello-boot/main.rs for why we use individual helpers instead of
//! the UEFI production entry (`prepare_and_enter_kernel_image`).

#![no_std]
#![no_main]

use boot_shim::uefi_helpers;
use core::arch::asm;
use core::panic::PanicInfo;
use minix_arch::arm64::paging::AArch64Paging;
use minix_arch::pt_alloc;
use minix_boot::{BootReport, KernelInfo};
use minix_kernel::boot_alloc;
use minix_plat::arm64::early_console;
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
    // I-43 二层修复：UEFI 固件把 PE 加载到运行期地址——内核的恒等窗口
    // 必须覆盖真实镜像而非硬编码基址（BOOT-SCOPE 2a 之后窗口是最小的）。
    let (image_lo, image_hi) = uefi_helpers::shim_image_window();
    let image_base = image_lo & !0x001F_FFFF;
    let image_end = (image_hi + 0x001F_FFFF) & !0x001F_FFFF;

    early_console::write_str("### Booting Minix-RS hello-boot (aarch64, Paging trait)...\n");

    // 1. UEFI boot preparation — use individual helpers (no kernel.elf needed)
    let root_page = uefi_helpers::alloc_root_page();
    let (bump_base, bump_end) = uefi_helpers::alloc_bump_region(64);

    // --- Below this point, UEFI boot services are gone ---
    // I-29-impl 门④（路径 A）：保留退出函数返回的最终内存图并立即分类——
    // 分类所依据的图 = 退出所用的图（设计文档 §2.7）。
    let (memmap, _reserved_regions) = uefi_helpers::exit_boot_services_and_classify();
    let kernel_info = KernelInfo {
        report: BootReport {
            memmap,
            kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
            kern_phys_base: PhysBytes(image_base),
            // QEMU virt RAM starts at 0x4000_0000
            kern_size: image_end - image_base,
            boot_modules: &[],
            platform_sources: &[],
            param_buf: &[],
            reserved_regions: &[],
            source_records: &[],
        },
        authority: minix_boot::RamAuthority::UEFI,
    };

    // 2. Register boot-stage page table allocator
    boot_alloc::init_boot_pt_alloc(bump_base, bump_end);
    pt_alloc::register(boot_alloc::boot_pt_alloc);

    // 3. Run arch_boot_impl — identity map + enable MMU
    let _info = minix_kernel::arch_boot_impl::<minix_arch::arch::boot_arch::AArch64BootArch>(
        &kernel_info,
        root_page,
    );

    // If we reach here, paging is enabled and the CPU can still execute.
    early_console::write_str("Hello, World!\n");
    early_console::write_str("  arch:           aarch64\n");
    early_console::write_str("  paging:         AArch64Paging (Paging trait)\n");
    early_console::write_str("  identity_map:   via arch_boot_impl\n");
    early_console::write_str("### TEST_RESULT: PASS hello-boot-aarch64 ###\n");

    loop {
        unsafe {
            asm!("wfe", options(nomem, nostack));
        }
    }
}

#[panic_handler]
fn panic(_info: &PanicInfo) -> ! {
    early_console::write_str("### PANIC ###\n");
    loop {
        unsafe {
            asm!("wfe", options(nomem, nostack));
        }
    }
}
