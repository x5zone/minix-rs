/*
 * Production kernel image linker script for riscv64.
 *
 * Layout contract (consumer: os/boot-shim/src/loader.rs):
 *   - PT_LOAD LMA (p_paddr) is the physical load address; the boot-shim
 *     copies segment bodies there and zeroes BSS.
 *   - PT_LOAD VMA (p_vaddr) is the kernel virtual address; the boot-shim
 *     fills KernelInfo.kern_virt_base / kern_phys_base from
 *     min(vaddr)/min(paddr), and the kernel page table maps
 *     [kern_virt_base, +kern_size) to [kern_phys_base, +kern_size).
 *
 * Segment order, KEEP list, boot-stack reservation and 2 MiB closure follow
 * aarch64.ld; the RISC-V base constants, section collection/discard lists and
 * `OUTPUT_ARCH` differ. The VMA convention matches aarch64 (no physical base
 * in the first segment VMA), unlike x86_64.
 *
 * Bases:
 *   - KERNEL_VIRT_BASE = 0xFFFFFFC000000000: Sv39 canonical high-half start
 *     (VPN[2] = 256 after sign-extending bit 38). 0xFFFFC00000000000 and
 *     0xFFFFFC0000000000 are NOT valid Sv39 canonical high addresses (VPN[2]
 *     = 0); do not use them.
 *   - KERNEL_PHYS_BASE = 0x80200000: QEMU virt DRAM starts at 0x80000000;
 *     +2 MiB and 2 MiB aligned. x86_64's 0x200000 is not RAM on QEMU virt
 *     riscv64.
 *
 * Entry: _start (.text.boot, see global_asm in src/main.rs). OpenSBI enters
 * in S-mode with a0 = hartid and a1 = DTB physical pointer; handing a1 into
 * KernelInfo is part of the boot-shim <-> kernel handoff protocol.
 * C counterpart: same as x86_64.ld / aarch64.ld.
 */

OUTPUT_ARCH(riscv)
ENTRY(_start)

KERNEL_VIRT_BASE = 0xFFFFFFC000000000;
KERNEL_PHYS_BASE = 0x80200000;

SECTIONS
{
    . = KERNEL_VIRT_BASE;

    .text ALIGN(4K) : AT(ADDR(.text) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        KEEP(*(.text.boot))
        *(.text .text.*)
        /* Kernel-text W^X: end of the text segment (link VMA space). The
           executable region is the image's contiguous prefix
           [KERNEL_VIRT_BASE, __text_end) — .text is the first output
           section and only rodata/data/bss follow — so one symbol is
           enough to derive kern_text_pages (rounded up to 4 KiB pages).
           Consumer: os/kernel/src/vm_handoff.rs. */
        PROVIDE(__text_end = .);
    }

    .rodata ALIGN(4K) : AT(ADDR(.rodata) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* Kernel bootstrap-graph anchor (src/main.rs KERNEL_ENTRY_ANCHOR):
           KEEP prevents --gc-sections from dropping the unreferenced static
           and the whole boot graph with it. */
        KEEP(*(.rodata.kernel_anchor))
        /* .srodata/.sdata2 = read-only half of the RISC-V small-data
           optimization (gp-relative); they must stay in a read-only
           PROGBITS section or their file contents are lost in .bss. */
        *(.rodata .rodata.* .lrodata .lrodata.* .srodata .srodata.* .sdata2 .sdata2.*)
    }

    .data ALIGN(4K) : AT(ADDR(.data) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* .ldata = rustc split large-data section; leaving it unmatched
           makes it an orphan after ALIGN and breaks the image span
           alignment. .sdata = RISC-V small writable data, also not matched
           by `.data.*`. */
        *(.data .data.* .ldata .ldata.* .sdata .sdata.*)
        *(.got .got.*)
    }

    .bss ALIGN(4K) : AT(ADDR(.bss) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE)
    {
        /* OpenSBI/U-Boot write only filesz and do not clear NOBITS; entry
           asm's .bss zeroing loop needs segment-boundary symbols, same names
           as the riscv carriers' link scripts. */
        __bss_start = .;
        /* .lbss = rustc split large-BSS section (PANIC_DIAGNOSTIC_HOOK
           etc.), .sbss = RISC-V small zero-initialized data; both must be
           collected here to stay inside the 2 MiB closure. */
        *(.bss .bss.* .lbss .lbss.* .sbss .sbss.*)
        *(COMMON)

        . = ALIGN(16);
        kernel_boot_stack_bottom = .;
        . += 0x10000;    /* 64 KiB boot stack for _start */
        kernel_boot_stack_top = .;

        __bss_end = .;

        /* 2 MiB image-span closure (the Sv39 huge-page tier is a 2 MiB
           leaf): the boot page-size policy (plan_boot_pages /
           plan_kernel_mapping) rejects a kern_size that is not 2 MiB aligned
           with NoKernelPageSize; boot_validate_and_prepare separately asserts
           that kern_stack_top (image tail) is 16-byte aligned. The closure is
           part of the last segment's memsz; boot-shim BSS zeroing and
           kern_size both use that endpoint. */
        . = ALIGN(0x200000);
        __image_end = .;
    }

    /DISCARD/ :
    {
        *(.eh_frame .eh_frame.*)
        *(.comment)
        *(.note .note.*)
        *(.riscv.attributes)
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
