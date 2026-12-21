/*
 * Production kernel image linker script for aarch64.
 *
 * Layout contract (consumer: os/boot-shim/src/loader.rs):
 *   - PT_LOAD LMA (p_paddr) is the physical load address; the boot-shim
 *     copies segment bodies there and zeroes BSS.
 *   - PT_LOAD VMA (p_vaddr) is the kernel virtual address; the boot-shim
 *     fills KernelInfo.kern_virt_base / kern_phys_base from
 *     min(vaddr)/min(paddr), and the kernel page table maps
 *     [kern_virt_base, +kern_size) to [kern_phys_base, +kern_size).
 *
 * Differences from x86_64.ld: base constants, VMA convention (x86_64's first
 * segment VMA includes the physical base; aarch64/riscv64 do not), section
 * collection/discard lists, and `OUTPUT_ARCH`. vaddr - paddr is
 * KERNEL_VIRT_BASE - KERNEL_PHYS_BASE, and AT() uses that expression so every
 * segment keeps the same translation.
 *
 * Bases come from existing aarch64 constants:
 *   - KERN_VIRT_BASE = 0xFFFF800000000000: os/arch/src/arm64/paging.rs pins
 *     TTBR0/TTBR1 to one 512-entry L0 root; T1SZ=16 puts the high half at L0
 *     slots 256..512, and the kernel image window starts at
 *     0xFFFF800000000000 (L0 slot 256). The kernel Direct Map starts
 *     separately at 0xFFFF808000000000 (L0 slot 257).
 *   - KERN_PHYS_BASE = 0x40200000: QEMU virt DRAM starts at 0x40000000;
 *     +2 MiB and 2 MiB aligned. Same value as the aarch64 link scripts and
 *     carriers in the tree. x86_64's 0x200000 is not RAM on QEMU virt arm64.
 *
 * Entry: _start (.text.boot, see global_asm in src/main.rs).
 * C counterpart: same as x86_64.ld.
 */

OUTPUT_ARCH(aarch64)
ENTRY(_start)

KERNEL_VIRT_BASE = 0xFFFF800000000000;
KERNEL_PHYS_BASE = 0x40200000;

SECTIONS
{
    . = KERNEL_VIRT_BASE;

    .text ALIGN(4K) : AT(ADDR(.text) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        KEEP(*(.text.boot))
        *(.text .text.*)
        /* Kernel-text W^X: end of the text segment (link VMA space), same
           shape and comment as riscv64.ld — the executable region is the
           image's contiguous prefix, one symbol suffices for
           kern_text_pages (rounded up to 4 KiB pages). Consumer:
           os/kernel/src/vm_handoff.rs. */
        PROVIDE(__text_end = .);
    }

    .rodata ALIGN(4K) : AT(ADDR(.rodata) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* Kernel bootstrap-graph anchor (src/main.rs KERNEL_ENTRY_ANCHOR):
           KEEP prevents --gc-sections from dropping the unreferenced static
           and the whole boot graph with it. */
        KEEP(*(.rodata.kernel_anchor))
        *(.rodata .rodata.* .lrodata .lrodata.*)
    }

    .data ALIGN(4K) : AT(ADDR(.data) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* .ldata = rustc split large-data section; leaving it unmatched
           makes it an orphan after ALIGN and breaks the image span
           alignment. */
        *(.data .data.* .ldata .ldata.*)
        *(.got .got.*)
    }

    .bss ALIGN(4K) : AT(ADDR(.bss) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* Entry asm's .bss zeroing loop needs segment-boundary symbols;
           same shape as riscv64.ld. The loader already zeroes memsz-filesz,
           but direct-load entries must not depend on the loader's
           behaviour. */
        __bss_start = .;
        /* .lbss = rustc split large-BSS section (PANIC_DIAGNOSTIC_HOOK
           etc.); it must be collected here to stay inside the 2 MiB
           closure. */
        *(.bss .bss.* .lbss .lbss.*)
        *(COMMON)

        . = ALIGN(16);
        kernel_boot_stack_bottom = .;
        . += 0x10000;    /* 64 KiB boot stack for _start */
        kernel_boot_stack_top = .;

        __bss_end = .;

        /* 2 MiB image-span closure: the boot page-size policy
           (plan_boot_pages / plan_kernel_mapping) rejects a kern_size that
           is not 2 MiB aligned with NoKernelPageSize; boot_validate_and_prepare
           separately asserts that kern_stack_top (image tail) is 16-byte
           aligned. The closure is part of the last segment's memsz; boot-shim
           BSS zeroing and kern_size both use that endpoint. */
        . = ALIGN(0x200000);
        __image_end = .;
    }

    /DISCARD/ :
    {
        *(.eh_frame .eh_frame.*)
        *(.comment)
        *(.note .note.*)
    }
}

/* The self-boot form hands the fixed KERN_SIZE = 0x40_0000 to KernelInfo
   (src/bootface*.rs); classification deducts the kernel image by this
   literal and DM coverage uses the same window. If the image span exceeds
   it, the tail of .bss (source records, module table, param landing pad)
   falls outside the reserved window and the VM boot allocator could hand
   those pages out. Fail at link time. The check compares the closed
   __image_end directly with KERN_SIZE. */
ASSERT(__image_end - KERNEL_VIRT_BASE <= 0x400000,
       "kernel-image memsz exceeds KERN_SIZE (0x400000) — update KERN_SIZE in src/bootface_common.rs")
ASSERT((__image_end - KERNEL_VIRT_BASE) % 0x200000 == 0,
       "kernel image span is not 2 MiB aligned — the .bss ALIGN(0x200000) closure is missing")
