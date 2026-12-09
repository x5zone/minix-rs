//! KernelInfo — the in-process `kinfo_t` snapshot shared by the boot code
//! and `kmain`.
//!
//! Corresponds to Minix3's `kinfo_t` (minix/param.h, pre_init.c).
//! Stripped of multiboot-specific fields — UEFI provides the memory map directly.

use minix_types::{PhysBytes, ProcNr, VirBytes};

use crate::boot_storage::BootReport;
#[cfg(test)]
use crate::memmap_source::SourceAuditError;
use crate::memmap_source::{RamAuthority, SourceRecord};
use crate::platform::PlatformDescSource;

// ── Data structures ──

// `KernelInfo` is an in-process value, not a cross-image ABI: after handoff
// v1 the sender writes `BootReport` into the wire and the receiver
// reconstructs this struct in its own `.bss`; neither image reads this struct
// from the other's memory. Deliberately no `#[repr(C)]`: field order is not a
// contract, and the `&'static [T]` fields' internal (ptr, len) order is
// toolchain-defined anyway.
///
/// @semantic Receiver-side in-process boot snapshot (memmap/reserved/modules/params + kernel location).
/// @c-anchor `minix3/minix/include/minix/param.h:kinfo_t` (layout/field semantics; Rust is not ABI-identical)
/// @owner Kernel image `.bss` owns reconstructed slices after decode; producers emit `BootReport`/wire.
/// @failure Invalid/incoherent handoff is rejected by validators before consumption; empty slices mean no entries.
/// @test `os/libs/minix-boot/src/kernel_info.rs` and handoff decode/store tests under `os/libs/minix-boot/src/`
#[derive(Clone, Copy)]
pub struct KernelInfo {
    /// Free physical memory regions — raw, unfiltered by the consumer;
    /// the plugin's own exclusion list decides what is allocatable.
    /// What lands here per leg: the kernel image is in this list on the
    /// self-boot and U-Boot shim legs (its LMAs are carved from conventional
    /// RAM) and absent on UEFI legs, where `reserve_kernel_span` claims its
    /// span as `LOADER_DATA` before any other allocation. Module blobs are
    /// in it on the U-Boot / direct-core legs (bump pages) but absent on UEFI
    /// legs (`LOADER_DATA`). Each consumer deducts the occupied ranges it must
    /// not touch (see `vm_handoff::classify` and `vm_boot_exclusions` for the
    /// per-consumer split).
    /// C: kinfo.memmap[] — pg_utils.c add_memmap/cut_memmap
    ///
    /// @c-anchor [ARCH: memmap keeps kernel/module occupancy per leg; each consumer deducts its own span]
    /// @c-anchor [ARCH: C's add_memmap truncates usable RAM at 4 GiB on both 32-bit
    /// ports (i386/earm, pg_utils.c LIMIT 0xFFFFF000); the 64-bit legs keep RAM above 4 GiB]

    /// Memory the classifier marked `ReservedMapped` — non-conventional,
    /// firmware-retained, usable through the Direct Map but not allocatable.
    /// Uses:
    ///
    /// 1. Firmware allocations the kernel may reach through the Direct Map
    ///    (loader data, kernel stack, ACPI tables, LOADER_DATA allocations
    ///    including the bump region and module blobs). Consumed as DM coverage
    ///    source 4 (`dm_coverage.rs`).
    ///
    /// What each boot leg passes here:
    ///
    /// - UEFI legs: non-empty — the pairing loop's five-step classification
    ///   routes `ReservedMapped` descriptors (LOADER_*/BOOT_SERVICES_*/
    ///   ACPI_RECLAIM with write-back) into this list; it is serialized as the
    ///   arena's reserved partition and decoded on the receive side.
    /// - U-Boot shim leg and riscv64 direct-core leg: non-empty — the DTB
    ///   collector is built with `firmware_reserve_end = KERN_PHYS_BASE`, so
    ///   the firmware prefix up to `KERN_PHYS_BASE` is carved out here, plus
    ///   any DTB `/reserved-memory` entries. An unaligned `/memory` base leaves
    ///   its low partial page in neither table (`push_span` rounds inward).
    /// - aarch64 direct-core leg: built with `firmware_reserve_end = 0`, so
    ///   the prefix is empty; DTB `/reserved-memory` entries would still
    ///   appear, and the current test DTB has none.
    /// - Host tests: `&[]`.

    /// Provenance records behind [`Self::memmap`] / [`Self::reserved_regions`]:
    /// one record per input declaration (or derived firmware prefix), naming
    /// the object and the offset inside it. The three file legs and the two
    /// direct-core legs all carry them across three writer sites (the two
    /// UEFI legs share the pairing loop's per-descriptor records, the U-Boot
    /// shim has one site, and the two direct-core faces share
    /// `run_self_boot`'s single site). A non-empty list is re-audited by
    /// [`BootReport::validate_before_tables`], so the consumer boundary
    /// refuses to boot on a projected span that no record explains; surfaces
    /// that know the wire contract was in force call
    /// [`Self::validate_requiring_sources`], which also refuses an empty
    /// partition. Hand-built test kernels construct this field as `&[]` and
    /// use the lenient gate.

    /// Kernel virtual base address.
    /// C: kinfo.vir_kern_start = &_kern_vir_base — pre_init.c

    /// Kernel physical base address.
    /// C: kern_phys_start = &_kern_phys_base — pg_utils.c linker symbol

    /// Kernel total size in bytes.
    /// C: kern_kernlen = &_kern_size — pg_utils.c linker symbol
    /// Uses u64 instead of usize to avoid truncation on 32-bit targets.

    /// Boot process images (PM, VM, VFS, RS etc.).
    /// C: kinfo.module_list[] — pre_init.c memcpy from GRUB

    /// Platform descriptor sources — opaque handles carrying firmware table
    /// pointers (DTB, RSDP, or both). Ordered by boot-shim's preference;
    /// the kernel takes the first source that parses successfully.
    ///
    /// Empty slice means boot-shim did not provide any — kernel falls back
    /// to `QemuVirtDesc` (dev) or panics (release). See 04-platform-discovery.md §4.6.
    ///
    /// # Cross-binary safety
    ///
    /// Each `PlatformDescSource` is pure data `(u32 kind, u32 len, u64 phys_addr)`
    /// — safe to pass from boot-shim to kernel even when they are separate
    /// ELF binaries. No function pointers cross the boundary. `len = 0`
    /// means the producer did not record the blob extent; the window builder
    /// then falls back to one 2 MiB piece.
    ///
    /// # DTB + RSDP coexistence
    ///
    /// Real-world ARM64 servers (SBBR) may provide both DTB and ACPI. The
    /// list supports this: boot-shim passes `[dtb_source, rsdp_source]` (or
    /// `[rsdp_source, dtb_source]` if ACPI preferred). The kernel tries
    /// each in order, using the first that parses successfully — matching
    /// Linux's `acpi=on/off/force` model.

    /// Boot monitor parameter buffer — `key=value\0` pairs passed by the
    /// boot loader (multiboot command line, UEFI load options, or SBI
    /// boot hart argument). Returned to user space by `GET_INFO` with
    /// `info_type = GET_MONPARAMS` (`do_getinfo.c`).
    ///
    /// C: `char kinfo.param_buf[MULTIBOOT_PARAM_BUF_SIZE]` (param.h,
    /// `MULTIBOOT_PARAM_BUF_SIZE = 1024` — earm/multiboot.h).
    ///
    /// In Minix3 the buffer is populated by `mb_set_param()` in
    /// `arch/i386/pre_init.c` / `arch/earm/pre_init.c`, parsing the
    /// multiboot info structure's `cmdline` field into `key=value` pairs
    /// (e.g. `bootopts=...`, `memory=...`, `ht=...`).
    ///
    /// The Rust boot legs fill this slice from their real parameter source
    /// through [`crate::normalize_param_buf`]: the UEFI leg reads
    /// `EFI_LOADED_IMAGE_PROTOCOL.LoadOptions`, the OpenSBI/direct legs read
    /// DTB `/chosen/bootargs`. A leg with no source passes `&[]`, which the
    /// kernel's `do_getinfo` MonParams handler treats as "no boot parameters"
    /// and still copies the fixed 1024-byte buffer, zero-filled: C copies
    /// `sizeof(kinfo.param_buf)` whatever the string holds.
    ///
    /// # Validation
    ///
    /// The validation entry points assert `param_buf.len() <= 1024` to
    /// match C's `MULTIBOOT_PARAM_BUF_SIZE`. Boot-shims that pass larger
    /// buffers violate the contract and trigger a fail-fast panic.

    /// The nine handoff fields, defined once in `BootReport`. Access via
    /// `Deref` keeps existing read sites unchanged; only constructors need
    /// to build the nested report.
    pub report: crate::boot_storage::BootReport<'static>,
    /// The input object declared as this boot's RAM authority.
    ///
    /// Bound at construction, not at validation: the wire decoder copies
    /// `BootHandoffV1::ram_authority`, the direct-core legs pass
    /// [`RamAuthority::DTB`], and the UEFI legs pass [`RamAuthority::UEFI`].
    /// The strict gate reads this field instead of taking a caller-supplied
    /// parameter, so projection and authority cannot be paired by a second argument.
    pub authority: RamAuthority,
}

impl core::ops::Deref for KernelInfo {
    type Target = crate::boot_storage::BootReport<'static>;
    fn deref(&self) -> &Self::Target {
        &self.report
    }
}

impl core::ops::DerefMut for KernelInfo {
    fn deref_mut(&mut self) -> &mut Self::Target {
        &mut self.report
    }
}

/// Whether `records` contains at least one record from `authority`'s input
/// object.
///
/// The direct-core legs pass the report and the RAM authority as two separate
/// arguments; `arch_boot_finish` uses this predicate to bind them before the
/// authority is published into the stored `KernelInfo`.
pub fn authority_has_source_record(records: &[SourceRecord], authority: RamAuthority) -> bool {
    records
        .iter()
        .any(|record| record.input_object == authority.input_object())
}

impl KernelInfo {
    /// The kernel's initial stack top, derived from the image span.
    ///
    /// Neither the wire nor this struct carries `kern_stack_top`: every
    /// producing leg computes it as `kern_virt_base + kern_size`
    /// (the loader places the boot stack at the image tail; `bootface`'s `.ld`
    /// pins `KERN_STACK_TOP` to the same expression), so carrying it across
    /// the hop would restate an arithmetic identity on both ends.
    ///
    /// # Panics
    ///
    /// Panics on overflow — a `kern_virt_base + kern_size` that wraps u64
    /// means the image span itself is corrupt, and every consumer below
    /// would otherwise work with a bogus stack pointer.
    pub fn kern_stack_top(&self) -> VirBytes {
        VirBytes(
            self.kern_virt_base
                .0
                .checked_add(self.kern_size)
                .expect("KernelInfo: kern_virt_base + kern_size overflows u64"),
        )
    }

    /// Production handoff gate: layout invariants (ordering, alignment,
    /// non-empty tables) **plus** the strict coverage audit — the kernel
    /// span must be covered by a memmap or reserved span, module
    /// names/positions must match, and source records are filtered by
    /// `RamAuthority`. It also requires that the boot leg actually carried
    /// provenance records.
    ///
    /// Every production leg writes one record per projected input unit, so an
    /// empty partition means a producer regression. Hand-built test kernels
    /// (`os/qemu-tests` fixtures) use `validate_before_tables` on the sender's
    /// `BootReport` or call `arch_boot_impl` directly; the strict gate is for
    /// surfaces that know the wire contract was in force.
    ///
    /// Strict production gate: the leg's declared RAM authority must have
    /// records, and those records must explain the projection. A missing
    /// authority is a fail-stop — never a fallback to the other input.
    pub fn validate_requiring_sources(&self) {
        KernelInfo::validate_view(&self.as_report(), Some(self.authority));
    }

    /// The handoff fields as the borrowed validation input. `KernelInfo`
    /// stores a `BootReport<'static>` directly, so this is one struct copy;
    /// the authority stays on the receiver side and is passed separately
    /// to the validation entry points.
    pub fn as_report(&self) -> BootReport<'_> {
        self.report
    }

    /// The validation entry points differ only in whether the leg has
    /// declared its RAM authority: `Some(authority)` is the production gate
    /// that audits provenance; `None` is the pre-table gate used by
    /// module-less bootstrap test kernels. The authority parameter is the
    /// whole distinction — boot-module and kernel-span coverage checks are
    /// strict exactly when an authority is declared.
    fn validate_view(view: &BootReport<'_>, authority: Option<RamAuthority>) {
        let strict = authority.is_some();
        // 1. Kernel size must be non-zero.
        assert!(
            view.kern_size > 0,
            "KernelInfo: kern_size must be non-zero (boot-shim did not load kernel?)"
        );

        // 2. At least one free memory region.
        assert!(
            !view.memmap.is_empty(),
            "KernelInfo: memmap must not be empty (no free memory?)"
        );

        // Platform sources are physical pointers the kernel will dereference
        // before the Direct Map exists: reject null addresses, a zero kind
        // tag, and a blob span that overflows instead of letting the parser
        // fault on forged boot input.
        for (i, source) in view.platform_sources.iter().enumerate() {
            assert!(
                source.phys_addr().0 != 0,
                "KernelInfo: platform_sources[{i}] has a null physical address"
            );
            assert!(
                source.kind().raw() != 0,
                "KernelInfo: platform_sources[{i}] has kind 0 (not a registered source)"
            );
            source
                .phys_addr()
                .0
                .checked_add(source.len().map_or(0, |n| n.get()) as u64)
                .unwrap_or_else(|| panic!("KernelInfo: platform_sources[{i}] span overflows u64"));
        }

        // Ordered & pairwise disjoint. The input assumption
        // is explicit: UEFI GetMemoryMap publishes descriptors
        // in address order; DTB /memory's ordering is *not* spec-guaranteed,
        // so this repository accepts only the sorted subset — an unordered
        // (legal but pathological) DTB fails closed here rather than being
        // silently absorbed by one consumer and not another.
        for (list_name, list) in [
            ("memmap", view.memmap),
            ("reserved_regions", view.reserved_regions),
        ] {
            for w in list.windows(2) {
                assert!(
                    w[0].base.0 < w[1].base.0,
                    "KernelInfo: {list_name} is not ascending by base (0x{:x} >= 0x{:x})",
                    w[0].base.0,
                    w[1].base.0
                );
                let w_end = w[0]
                    .base
                    .0
                    .checked_add(w[0].len as u64)
                    .expect("KernelInfo: memory region span overflows u64");
                assert!(
                    w_end <= w[1].base.0,
                    "KernelInfo: {list_name} has overlapping ranges ([0x{:x}, 0x{:x}) vs starting at 0x{:x})",
                    w[0].base.0,
                    w_end,
                    w[1].base.0
                );
            }
        }

        // Cross-table disjointness: a page that appears in
        // both the allocatable list and the never-reallocate list is a
        // producer bug that would let the PMM hand out a reserved frame.
        // Both lists are sorted (checked above), so a merge-walk suffices.
        {
            let (mut mi, mut ri) = (0usize, 0usize);
            while mi < view.memmap.len() && ri < view.reserved_regions.len() {
                let m_end = view.memmap[mi]
                    .base
                    .0
                    .checked_add(view.memmap[mi].len as u64)
                    .expect("KernelInfo: memmap span overflows u64");
                let r_end = view.reserved_regions[ri]
                    .base
                    .0
                    .checked_add(view.reserved_regions[ri].len as u64)
                    .expect("KernelInfo: reserved span overflows u64");
                if m_end <= view.reserved_regions[ri].base.0 {
                    mi += 1;
                } else if r_end <= view.memmap[mi].base.0 {
                    ri += 1;
                } else {
                    panic!(
                        "KernelInfo: memmap[{}] ([0x{:x},+0x{:x})) overlaps reserved_regions[{}] ([0x{:x},+0x{:x})) — producer bug",
                        mi,
                        view.memmap[mi].base.0,
                        view.memmap[mi].len,
                        ri,
                        view.reserved_regions[ri].base.0,
                        view.reserved_regions[ri].len,
                    );
                }
            }
        }

        // Kernel image vs module spans, and module-vs-module spans.
        // The producer asserts this before copying, but the
        // receive side re-checks the same half-open predicate: a hand-crafted
        // wire payload must not be able to place a module over the kernel it is
        // about to run. Touching is legal (`[a,b)` and `[b,c)`).
        {
            let kbase = view.kern_phys_base.0;
            // Release builds do not enable overflow checks; a forged
            // `kern_size` must fail here rather than wrap the end below the
            // base and turn the predicate into a tautology.
            let kend = kbase
                .checked_add(view.kern_size)
                .expect("KernelInfo: kernel span overflows u64");
            for (i, m) in view.boot_modules.iter().enumerate() {
                let mb = m.start.0;
                let me = mb
                    .checked_add(m.len as u64)
                    .expect("KernelInfo: boot module span overflows u64");
                assert!(
                    me <= kbase || mb >= kend,
                    "KernelInfo: boot_modules[{}] ({}) [0x{:x},0x{:x}) overlaps the kernel image [0x{:x},0x{:x})",
                    i,
                    m.name,
                    mb,
                    me,
                    kbase,
                    kend
                );
                for (j, prev) in view.boot_modules[..i].iter().enumerate() {
                    let pb = prev.start.0;
                    let pe = pb
                        .checked_add(prev.len as u64)
                        .expect("KernelInfo: boot module span overflows u64");
                    assert!(
                        me <= pb || mb >= pe,
                        "KernelInfo: boot_modules[{}] ({}) [0x{:x},0x{:x}) overlaps boot_modules[{}] ({}) [0x{:x},0x{:x})",
                        i,
                        m.name,
                        mb,
                        me,
                        j,
                        prev.name,
                        pb,
                        pe
                    );
                }
            }
        }

        // 4a. All memory regions must be non-empty and page-aligned.
        //     zero-length or unaligned entries would be
        //     silently skipped by consumers, hiding boot-shim bugs.
        for (list_name, list) in [
            ("memmap", view.memmap),
            ("reserved_regions", view.reserved_regions),
        ] {
            for (i, r) in list.iter().enumerate() {
                r.base.0.checked_add(r.len as u64).unwrap_or_else(|| {
                    panic!("KernelInfo: {list_name}[{i}] span overflows u64")
                });
                assert!(r.len > 0, "KernelInfo: {list_name}[{i}] has zero length");
                assert!(
                    r.base.0 % 0x1000 == 0,
                    "KernelInfo: {list_name}[{i}] base {:#x} is not page-aligned",
                    r.base.0
                );
                assert!(
                    r.len % 0x1000 == 0,
                    "KernelInfo: {list_name}[{i}] length {:#x} is not page-aligned",
                    r.len
                );
            }
        }

        // 3. At least one boot module (PM/VM/VFS/RS). Production-only:
        //    bootstrap test kernels hand over no init-server image.
        if strict {
            assert!(
                !view.boot_modules.is_empty(),
                "KernelInfo: boot_modules must not be empty (no init servers?)"
            );
        }

        // 4. Boot parameter buffer must fit in MULTIBOOT_PARAM_BUF_SIZE.
        //    C: `char kinfo.param_buf[MULTIBOOT_PARAM_BUF_SIZE]` where
        //    MULTIBOOT_PARAM_BUF_SIZE = 1024 (earm/multiboot.h).
        //    The Rust variant uses a borrowed slice (`&'static [u8]`) so
        //    we enforce the same upper bound at validation time.
        const MULTIBOOT_PARAM_BUF_SIZE: usize = 1024;
        assert!(
            view.param_buf.len() <= MULTIBOOT_PARAM_BUF_SIZE,
            "KernelInfo: param_buf length {} exceeds MULTIBOOT_PARAM_BUF_SIZE ({})",
            view.param_buf.len(),
            MULTIBOOT_PARAM_BUF_SIZE
        );

        // 5. Source records: the strict (production) gate declares the leg's
        //    RAM authority and requires records from *that* input; a missing
        //    authority is a fail-stop, never a fallback to the other input.
        //    The lenient gate audits whatever records are present.
        if strict {
            let authority =
                authority.expect("KernelInfo: strict validation requires a declared RAM authority");
            // The wire carries no derived-value equalities to check: the
            // receiver derives `user_sp`, `syscall_entry` and
            // `kern_stack_top` from `USER_STACK_TOP` / `kern_virt_base` /
            // `kern_virt_base + kern_size`, so there is no wire value left to
            // forge.
            // The module name is positional identity, not a display label:
            // a forged wire must not pair position 6's image with position 7's
            // name.
            for (i, module) in view.boot_modules.iter().enumerate() {
                assert!(
                    i < MODULE_NAMES.len() && module.name == MODULE_NAMES[i],
                    "KernelInfo: boot_modules[{i}] name {:?} does not match the canonical position {:?}",
                    module.name,
                    MODULE_NAMES.get(i)
                );
            }
            assert!(
                !view.source_records.is_empty(),
                "KernelInfo: production handoff carries no memory-map source records"
            );
            assert!(
                view.source_records
                    .iter()
                    .any(|r| r.input_object == authority.input_object()),
                "KernelInfo: declared RAM authority {authority:?} has no source records — refusing to fall back to another input"
            );
            match crate::memmap_source::audit_source_coverage_for(
                view.memmap,
                view.reserved_regions,
                view.source_records,
                Some(authority.input_object()),
            ) {
                Ok(()) => {}
                Err(error) => panic!(
                    "KernelInfo: declared RAM authority {authority:?} does not cover the projected map: {error:?}"
                ),
            }
        } else if !view.source_records.is_empty() {
            match crate::memmap_source::audit_source_coverage(
                view.memmap,
                view.reserved_regions,
                view.source_records,
            ) {
                Ok(()) => {}
                Err(error) => {
                    panic!("KernelInfo: source records do not cover the projected map: {error:?}")
                }
            }
        }

        // Kernel-image coverage: at least one record must cover the kernel
        // image's physical span. Every production leg writes
        // it; a missing record means a producer regression, not an empty-list
        // corner case.
        if strict {
            // The kernel span must be covered by a `memmap` or
            // `reserved_regions` span. All five legs satisfy this (UEFI legs
            // claim the span as `ReservedMapped`; the U-Boot shim and the two
            // direct-core legs get it from the DTB `/memory` projection).
            let kern_lo = view.kern_phys_base.0;
            let kern_hi = kern_lo
                .checked_add(view.kern_size)
                .expect("KernelInfo: kernel span overflows u64");
            let covered = |spans: &[MemoryRegion]| union_covers(spans, kern_lo, kern_hi);
            assert!(
                covered(view.memmap) || covered(view.reserved_regions),
                "KernelInfo: the kernel image span [{kern_lo:#x}, {kern_hi:#x}) must lie in a memmap or reserved_regions span"
            );
        }
    }

    /// One-line description of the audit failure for diagnostics, or `None`
    /// when the records cover both projections. Test-only: production uses
    /// `validate_view`'s strict or conditional audit.
    #[cfg(test)]
    pub fn source_audit(&self) -> Option<SourceAuditError> {
        if self.source_records.is_empty() {
            return None;
        }
        crate::memmap_source::audit_source_coverage(
            self.memmap,
            self.reserved_regions,
            self.source_records,
        )
        .err()
    }

    /// **Boot-postcondition check shared by every boot form.**
    ///
    /// The five boot forms each produce `KernelInfo` from a
    /// different firmware surface, so their absolute addresses differ; what
    /// can be checked in one place is the relation every form must satisfy.
    /// That relation is the coarse lower bound `kern_virt_base > u32::MAX`
    /// (the kernel must not sit below 4 GiB). The derived scalars `user_sp` /
    /// `syscall_entry` / `kern_stack_top` are not wire fields, so there is no
    /// equality to check; the per-architecture user/kernel split is carried
    /// by the layout constants, not by this gate.
    ///
    /// Complementary to [`BootReport::validate_before_tables`]: that gate
    /// checks non-address invariants (kern_size/alignment/non-empty/param_buf
    /// bound), while this method checks the image's address lower bound, so
    /// every form's construction site calls both in order.
    ///
    /// # Panics
    ///
    /// Any failing postcondition fails fast (there is no recovery surface
    /// during boot; same weight as `validate`).
    pub fn check_boot_postconditions(&self) {
        check_boot_postconditions_view(&self.as_report());
    }
}

/// Whether the union of `spans` covers `[lo, hi)`.
///
/// Firmware may describe RAM as several adjacent `/memory` nodes, so a kernel
/// span that straddles a node boundary is still covered — by the union, not by
/// one node. `no_std` + no heap here: walk greedily from `lo`, repeatedly
/// taking the span that starts at or before the cursor and extends furthest.
/// An unsorted input is fine; the walk simply re-scans until it cannot advance.
fn union_covers(spans: &[MemoryRegion], lo: u64, hi: u64) -> bool {
    let mut cursor = lo;
    while cursor < hi {
        let mut best = cursor;
        for r in spans {
            let end = r.base.0.saturating_add(r.len as u64);
            if r.base.0 <= cursor && end > best {
                best = end;
            }
        }
        if best == cursor {
            return false;
        }
        cursor = best;
    }
    true
}

fn check_boot_postconditions_view(view: &BootReport<'_>) {
    // Only the lower bound is checked here. A check on
    // `kern_virt_base + kern_size` would recompute the same expression as
    // a tautology, and a `USER_STACK_TOP` check would compare a
    // compile-time constant with itself. The kernel image must sit above
    // 4 GiB (u32::MAX): a coarse lower bound, not the
    // per-architecture user/kernel split (the layout constants carry
    // the latter).
    //
    // The syscall-entry placement check has one authority:
    // `syscall_entry_va()`.
    assert!(
        view.kern_virt_base.0 > u64::from(u32::MAX),
        "KernelInfo postcond: kern_virt_base (0x{:x}) is not above u32::MAX (the 4 GiB floor)",
        view.kern_virt_base.0
    );
}

impl BootReport<'_> {
    /// Pre-table gate for the sender's borrowed view: no RAM authority is
    /// consulted. The strict entry below takes the authority explicitly
    /// because the report carries no authority field.
    pub fn validate_before_tables(&self) {
        KernelInfo::validate_view(self, None);
    }

    pub fn validate_requiring_sources(&self, authority: RamAuthority) {
        KernelInfo::validate_view(self, Some(authority));
    }

    pub fn check_boot_postconditions(&self) {
        check_boot_postconditions_view(self);
    }
}

/// Boot wire / semantic-table entry for one physical region.
///
/// This is the external representation shared by `KernelInfo`, the v1
/// handoff wire, VM classification and DM coverage. Its `base + len`
/// shape, wire width and zero-length/overflow handling are protocol
/// contract; do not replace it with the internal `PhysRange` type.
#[derive(Debug, Clone, Copy)]
pub struct MemoryRegion {
    pub base: PhysBytes,
    pub len: usize,
}

/// Number of user-space boot modules the kernel expects the boot-shim to
/// deliver, in the `KernelInfo::boot_modules` field.
///
/// This is the **shared boot-module count contract** between the two
/// independent consumers, both of which depend on this crate:
/// - boot-shim `MODULE_NAMES` must have exactly this many entries
///   (`os/boot-shim/src/loader.rs` asserts it at compile time).
/// - the kernel's `BOOT_MODULE_PROC_NRS` map is typed
///   `&[ProcNr; NR_BOOT_MODULES]`, so its length is structurally pinned here
///   (`os/kernel/src/proc.rs`).
///
/// Housing the count in this crate makes a drift a compile error in *both*
/// crates at once. It locks the **count** only — the *order* remains a positional
/// contract that boot-shim's `MODULE_NAMES` must match against the kernel's
/// `BOOT_MODULE_PROC_NRS` (authoritative C source:
/// `minix3/minix/kernel/table.c` `image[]` user-space section).
///
/// C: `NR_BOOT_MODULES` — the user-module tail of `image[NR_BOOT_PROCS]`.
pub const NR_BOOT_MODULES: usize = 12;

/// One boot-module identity: install name plus the C process number it must
/// receive. This is the single authoritative table.
#[derive(Debug, Clone, Copy)]
pub struct BootModuleIdentity {
    pub name: &'static str,
    pub proc_nr: ProcNr,
}

/// Canonical boot-module order, names and C proc numbers.
///
/// This is the shared positional contract: boot-shim loads files in this
/// order, the kernel binds positions to the same table, and the strict gate
/// compares each `BootModule.name` against [`MODULE_NAMES`]. The array length
/// pins the count at compile time. Authoritative C source:
/// `minix3/minix/kernel/table.c` `image[]` user-space section; proc
/// numbers from `minix3/minix/include/minix/com.h`.
pub const BOOT_MODULE_IDENTITIES: [BootModuleIdentity; NR_BOOT_MODULES] = [
    BootModuleIdentity {
        name: "ds",
        proc_nr: ProcNr(6),
    },
    BootModuleIdentity {
        name: "rs",
        proc_nr: ProcNr(2),
    },
    BootModuleIdentity {
        name: "pm",
        proc_nr: ProcNr(0),
    },
    BootModuleIdentity {
        name: "sched",
        proc_nr: ProcNr(4),
    },
    BootModuleIdentity {
        name: "vfs",
        proc_nr: ProcNr(1),
    },
    BootModuleIdentity {
        name: "memory",
        proc_nr: ProcNr(3),
    },
    BootModuleIdentity {
        name: "tty",
        proc_nr: ProcNr(5),
    },
    BootModuleIdentity {
        name: "mib",
        proc_nr: ProcNr(7),
    },
    BootModuleIdentity {
        name: "vm",
        proc_nr: ProcNr(8),
    },
    BootModuleIdentity {
        name: "pfs",
        proc_nr: ProcNr(9),
    },
    BootModuleIdentity {
        name: "mfs",
        proc_nr: ProcNr(10),
    },
    BootModuleIdentity {
        name: "init",
        proc_nr: ProcNr(11),
    },
];

/// Derived name view of [`BOOT_MODULE_IDENTITIES`]. Kept as a separate const
/// so existing consumers do not change.
pub const MODULE_NAMES: [&str; NR_BOOT_MODULES] = [
    BOOT_MODULE_IDENTITIES[0].name,
    BOOT_MODULE_IDENTITIES[1].name,
    BOOT_MODULE_IDENTITIES[2].name,
    BOOT_MODULE_IDENTITIES[3].name,
    BOOT_MODULE_IDENTITIES[4].name,
    BOOT_MODULE_IDENTITIES[5].name,
    BOOT_MODULE_IDENTITIES[6].name,
    BOOT_MODULE_IDENTITIES[7].name,
    BOOT_MODULE_IDENTITIES[8].name,
    BOOT_MODULE_IDENTITIES[9].name,
    BOOT_MODULE_IDENTITIES[10].name,
    BOOT_MODULE_IDENTITIES[11].name,
];

/// Derived process-number view of [`BOOT_MODULE_IDENTITIES`]. The kernel
/// re-exports this table; no second copy of the numbers exists.
pub const BOOT_MODULE_PROC_NRS: [ProcNr; NR_BOOT_MODULES] = [
    BOOT_MODULE_IDENTITIES[0].proc_nr,
    BOOT_MODULE_IDENTITIES[1].proc_nr,
    BOOT_MODULE_IDENTITIES[2].proc_nr,
    BOOT_MODULE_IDENTITIES[3].proc_nr,
    BOOT_MODULE_IDENTITIES[4].proc_nr,
    BOOT_MODULE_IDENTITIES[5].proc_nr,
    BOOT_MODULE_IDENTITIES[6].proc_nr,
    BOOT_MODULE_IDENTITIES[7].proc_nr,
    BOOT_MODULE_IDENTITIES[8].proc_nr,
    BOOT_MODULE_IDENTITIES[9].proc_nr,
    BOOT_MODULE_IDENTITIES[10].proc_nr,
    BOOT_MODULE_IDENTITIES[11].proc_nr,
];

#[derive(Debug, Clone, Copy)]
pub struct BootModule {
    pub name: &'static str,
    pub start: PhysBytes,
    pub len: usize,
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Helper to build a valid KernelInfo for testing.
    fn make_valid_info() -> KernelInfo {
        KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0x100000),
                    len: 0x1000000,
                }],
                reserved_regions: &[MemoryRegion {
                    base: PhysBytes(0x1da00000),
                    len: 0x1000,
                }],
                source_records: &[],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200000),
                kern_size: 0x200000,
                boot_modules: &[BootModule {
                    name: "ds",
                    start: PhysBytes(0x400000),
                    len: 0x100000,
                }],
                platform_sources: &[],
                param_buf: &[],
            },
            authority: RamAuthority::DTB,
        }
    }

    static NULL_PLATFORM_SOURCE: [PlatformDescSource; 1] =
        [PlatformDescSource::new(crate::platform::RSDP, PhysBytes(0))];
    static ZERO_KIND_PLATFORM_SOURCE: [PlatformDescSource; 1] = [PlatformDescSource::new(
        crate::platform::PlatformDescKind::new(0),
        PhysBytes(0x1000),
    )];

    #[test]
    #[should_panic(expected = "null physical address")]
    fn platform_source_null_address_rejected() {
        let mut info = make_valid_info();
        info.platform_sources = &NULL_PLATFORM_SOURCE;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kind 0")]
    fn platform_source_zero_kind_rejected() {
        let mut info = make_valid_info();
        info.platform_sources = &ZERO_KIND_PLATFORM_SOURCE;
        info.as_report().validate_before_tables();
    }

    /// Records that explain both projections: one `/memory` record for the
    /// conventional span and one `reserved-memory` record for the reserved
    /// span.
    static COVERING_RECORDS: [SourceRecord; 2] = [
        SourceRecord {
            input_object: crate::memmap_source::InputObjectId::DtbBootInput,
            address_domain: crate::memmap_source::AddressDomain::Physical,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            id: 0,
            raw_type: 0,
            kind: crate::memmap_source::SourceKind::Memory,
            origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 0 },
            range: crate::memmap_source::SourceRange::new(0x100000, 0x1100000),
        },
        SourceRecord {
            input_object: crate::memmap_source::InputObjectId::DtbBootInput,
            address_domain: crate::memmap_source::AddressDomain::Physical,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            id: 1,
            raw_type: 0,
            kind: crate::memmap_source::SourceKind::ReservedOrdinary,
            origin: crate::memmap_source::SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
            range: crate::memmap_source::SourceRange::new(0x1da00000, 0x1da01000),
        },
    ];

    #[test]
    fn test_validate_accepts_covering_source_records() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS;
        info.as_report().validate_before_tables();
        assert!(info.source_audit().is_none());
    }

    /// The consumer-boundary audit is fail-closed: dropping the only record
    /// of the reserved span leaves it unexplained, and validation refuses to
    /// proceed instead of carrying a span with no provenance.
    #[test]
    #[should_panic(expected = "source records do not cover the projected map")]
    fn test_validate_rejects_span_without_source_record() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS[..1];
        info.as_report().validate_before_tables();
    }

    /// The strict gate turns "no records" into a boot refusal: an empty
    /// partition would otherwise skip the coverage audit silently.
    #[test]
    #[should_panic(expected = "carries no memory-map source records")]
    fn test_validate_requiring_sources_rejects_an_empty_partition() {
        make_valid_info().validate_requiring_sources();
    }

    /// A record set that explains the projected map but belongs to the *other*
    /// input is not coverage for the declared authority. Without this, the
    /// strict gate's authority filter could be dropped and every existing test
    /// would still pass.
    #[test]
    #[should_panic(expected = "has no source records")]
    fn test_validate_requiring_sources_rejects_records_from_the_other_input() {
        static UEFI_RECORDS: [SourceRecord; 2] = [
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::UefiMemoryMap,
                ..COVERING_RECORDS[0]
            },
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::UefiMemoryMap,
                ..COVERING_RECORDS[1]
            },
        ];
        let mut info = make_valid_info();
        info.source_records = &UEFI_RECORDS;
        info.validate_requiring_sources();
    }

    /// Records from the declared authority that do not cover the projected
    /// map hit the strict branch's own `Err` arm — the one the lenient
    /// negative test above does not reach.
    #[test]
    #[should_panic(expected = "does not cover the projected map")]
    fn test_validate_requiring_sources_rejects_undercovering_authority_records() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS[..1];
        info.validate_requiring_sources();
    }

    /// The authority filter is what makes "declared authority" mean something:
    /// when another input's records would cover the projection but the
    /// authority's own records do not, the strict gate must still refuse.
    /// Dropping the filter (passing `None`) would accept this payload.
    #[test]
    #[should_panic(expected = "does not cover the projected map")]
    fn test_validate_requiring_sources_does_not_borrow_another_inputs_coverage() {
        static MIXED_RECORDS: [SourceRecord; 3] = [
            // The authority's own record explains only the kernel span.
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                kind: crate::memmap_source::SourceKind::Memory,
                range: crate::memmap_source::SourceRange::new(0x200000, 0x400000),
                ..COVERING_RECORDS[0]
            },
            // Another input's records would cover both projections, but that
            // input is not this boot's RAM authority.
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::UefiMemoryMap,
                ..COVERING_RECORDS[0]
            },
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::UefiMemoryMap,
                ..COVERING_RECORDS[1]
            },
        ];
        let mut info = make_valid_info();
        info.source_records = &MIXED_RECORDS[..3];
        info.validate_requiring_sources();
    }

    #[test]
    fn test_validate_requiring_sources_accepts_covering_records() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS;
        // The strict gate requires the kernel span to lie in a memmap or
        // reserved span; the kernel span itself is not part of the criterion.
        // `make_valid_info`'s map already covers [0x100000, 0x1100000) +
        // [0x1da00000, +0x1000), and kern_phys_base 0x200000 + 0x200000 lands
        // inside the first one, so the call below passes on the map tables
        // alone.
        info.validate_requiring_sources();
    }

    /// The coverage audit accepts either projection: a boot face where the
    /// kernel span appears only in `reserved_regions` (UEFI legs claim it as
    /// LOADER_DATA) must pass too. Dropping the `|| covered(reserved)` arm
    /// fails this test.
    #[test]
    fn test_validate_requiring_sources_accepts_reserved_only_coverage() {
        // The kernel span sits in a reserved span whose own source record is
        // a *reserved* declaration (the UEFI shape). Only the
        // `|| covered(reserved_regions)` arm can accept this face.
        static RESERVED_ONLY: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da00000),
            len: 0x1000,
        }];
        static RECORDS: [SourceRecord; 2] = [
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                id: 0,
                raw_type: 0,
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x100000, 0x1100000),
            },
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                id: 1,
                raw_type: 0,
                kind: crate::memmap_source::SourceKind::ReservedOrdinary,
                origin: crate::memmap_source::SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x1da00000, 0x1da01000),
            },
        ];
        let mut info = make_valid_info();
        info.reserved_regions = &RESERVED_ONLY;
        info.kern_phys_base = PhysBytes(0x1da00000);
        info.kern_size = 0x1000;
        info.source_records = &RECORDS;
        info.validate_requiring_sources();
    }

    /// Adjacent `/memory` nodes are a legal description of one RAM range, so
    /// a kernel span that straddles the node boundary is covered by the
    /// *union*, not by any single node. Judging per-span rejects this face.
    #[test]
    fn test_validate_requiring_sources_accepts_adjacent_memmap_union() {
        static ADJACENT: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x100000),
                len: 0x700000,
            },
            MemoryRegion {
                base: PhysBytes(0x800000),
                len: 0x800000,
            },
        ];
        static RECORDS: [SourceRecord; 2] = [
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                id: 0,
                raw_type: 0,
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x100000, 0x800000),
            },
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                id: 1,
                raw_type: 0,
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 1, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x800000, 0x1000000),
            },
        ];
        let mut info = make_valid_info();
        info.memmap = &ADJACENT;
        // The reserved span is not part of this face: drop it so the audit
        // only has to explain the two memmap nodes.
        info.reserved_regions = &[];
        // Kernel span [0x700000, 0x900000): neither node alone covers it.
        info.kern_phys_base = PhysBytes(0x700000);
        info.kern_size = 0x200000;
        info.source_records = &RECORDS;
        info.validate_requiring_sources();
    }

    #[test]
    #[should_panic(expected = "memmap[0] base")]
    fn test_validate_rejects_unaligned_memmap_base() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1001),
            len: 0x1000,
        }];
        let mut info = make_valid_info();
        info.memmap = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] base")]
    fn test_validate_rejects_unaligned_reserved_base() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da0_0001),
            len: 0x1000,
        }];
        let mut info = make_valid_info();
        info.reserved_regions = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] length")]
    fn test_validate_rejects_unaligned_reserved_length() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da0_0000),
            len: 0x1001,
        }];
        let mut info = make_valid_info();
        info.reserved_regions = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kern_virt_base + kern_size overflows u64")]
    fn kernel_stack_top_rejects_overflow() {
        // A forged wire envelope can carry a virtual base near u64::MAX.
        let mut info = make_valid_info();
        info.kern_virt_base = VirBytes(u64::MAX - 0x10);
        info.kern_size = 0x100;
        let _ = info.kern_stack_top();
    }

    #[test]
    #[should_panic(expected = "memmap[0] has zero length")]
    fn test_validate_rejects_zero_length_memmap() {
        // A forged wire descriptor with len 0 is reachable input; the guard
        // must stay and be pinned.
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x100000),
            len: 0,
        }];
        let mut info = make_valid_info();
        info.memmap = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    fn test_validate_before_tables_accepts_touching_free_and_reserved() {
        // Half-open spans that merely touch share no page: [0x1000,0x2000)
        // followed by [0x2000,0x3000) is legal. Changing the merge-walk's
        // `<=` to `<` must fail here instead of panicking on a valid layout.
        static FREE: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1000),
            len: 0x1000,
        }];
        static TAKEN: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x2000),
            len: 0x1000,
        }];
        let mut info = make_valid_info();
        info.report.memmap = &FREE;
        info.report.reserved_regions = &TAKEN;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] has zero length")]
    fn test_validate_rejects_zero_length_reserved() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da00000),
            len: 0,
        }];
        let mut info = make_valid_info();
        info.reserved_regions = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "platform_sources[0] span overflows u64")]
    fn test_validate_rejects_overflowing_platform_source_span() {
        // A blob descriptor whose address+length wraps must be refused, not
        // silently accepted: the overflow arm is the only guard.
        static BAD: [PlatformDescSource; 1] = [PlatformDescSource::with_len(
            crate::platform::RSDP,
            PhysBytes(u64::MAX - 1),
            core::num::NonZeroU32::new(4).unwrap(),
        )];
        let mut info = make_valid_info();
        info.platform_sources = &BAD;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "span overflows u64")]
    fn test_validate_rejects_overflowing_memmap_span() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0xffff_ffff_ffff_f000),
            len: 0x2000,
        }];
        let mut info = make_valid_info();
        info.memmap = &BAD;
        info.as_report().validate_before_tables();
    }

    // The postcondition set has no derived `kern_stack_top` relation; its
    // negative control is `test_boot_postconditions_reject_low_virtual_base`
    // below.

    /// An out-of-order memmap violates the firmware delivery
    /// contract and must fail fast at validate.
    #[test]
    #[should_panic(expected = "not ascending by base")]
    fn test_validate_rejects_unordered_memmap() {
        static UNORDERED: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x200_000),
                len: 0x10_000,
            },
            MemoryRegion {
                base: PhysBytes(0x100_000),
                len: 0x10_000,
            },
        ];
        let mut info = make_valid_info();
        info.memmap = &UNORDERED;
        info.as_report().validate_before_tables();
    }

    /// Overlapping memmap entries are equally impossible.
    #[test]
    #[should_panic(expected = "overlapping ranges")]
    fn test_validate_rejects_overlapping_memmap() {
        static OVERLAP: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x100_000),
                len: 0x20_000,
            },
            MemoryRegion {
                base: PhysBytes(0x110_000),
                len: 0x10_000,
            },
        ];
        let mut info = make_valid_info();
        info.memmap = &OVERLAP;
        info.as_report().validate_before_tables();
    }

    /// The same ordering/overlap rules apply to `reserved_regions`. The loop
    /// covers both tables; narrowing it to memmap-only left the suite green.
    #[test]
    #[should_panic(expected = "not ascending by base")]
    fn test_validate_rejects_unordered_reserved() {
        static UNORDERED: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x1da0_1000),
                len: 0x1000,
            },
            MemoryRegion {
                base: PhysBytes(0x1da0_0000),
                len: 0x1000,
            },
        ];
        let mut info = make_valid_info();
        info.reserved_regions = &UNORDERED;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "overlapping ranges")]
    fn test_validate_rejects_overlapping_reserved() {
        static OVERLAP: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x1da0_0000),
                len: 0x2000,
            },
            MemoryRegion {
                base: PhysBytes(0x1da0_1000),
                len: 0x1000,
            },
        ];
        let mut info = make_valid_info();
        info.reserved_regions = &OVERLAP;
        info.as_report().validate_before_tables();
    }

    /// A page that appears in both memmap and reserved_regions
    /// would let the PMM hand out a reserved frame. The cross-table check
    /// must catch it.
    #[test]
    #[should_panic(expected = "overlaps reserved_regions")]
    fn test_validate_rejects_memmap_reserved_overlap() {
        static CONV: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x100_000),
            len: 0x20_000,
        }];
        static RES: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x110_000),
            len: 0x4_000,
        }];
        let mut info = make_valid_info();
        info.memmap = &CONV;
        info.reserved_regions = &RES;
        info.as_report().validate_before_tables();
    }

    /// The merge-walk advances whichever list ends first. The `r_end <=
    /// memmap[mi].base` arm (reserved entirely below the current memmap entry)
    /// had no positive case, so making that condition constant-false left the
    /// suite green while a legal layout panicked.
    #[test]
    fn test_validate_accepts_reserved_below_memmap() {
        static CONV: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x8020_0000),
            len: 0x2000,
        }];
        static RES: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x8000_0000),
            len: 0x20_0000,
        }];
        let mut info = make_valid_info();
        info.memmap = &CONV;
        info.reserved_regions = &RES;
        info.kern_phys_base = PhysBytes(0x8020_0000);
        info.kern_size = 0x1000;
        info.as_report().validate_before_tables();
    }

    /// The receive side re-checks kernel-vs-module spans so
    /// a forged payload cannot hand the kernel a module over its own image.
    #[test]
    #[should_panic(expected = "overlaps the kernel image")]
    fn test_validate_rejects_module_overlapping_kernel_image() {
        static OVER_KERNEL: [BootModule; 1] = [BootModule {
            name: "vm",
            start: PhysBytes(0x300_000),
            len: 0x20_000,
        }];
        let mut info = make_valid_info();
        info.boot_modules = &OVER_KERNEL;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "overlaps boot_modules")]
    fn test_validate_rejects_modules_overlapping_each_other() {
        static OVERLAP: [BootModule; 2] = [
            BootModule {
                name: "vm",
                start: PhysBytes(0x400_000),
                len: 0x20_000,
            },
            BootModule {
                name: "pm",
                start: PhysBytes(0x410_000),
                len: 0x20_000,
            },
        ];
        let mut info = make_valid_info();
        info.boot_modules = &OVERLAP;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "length 0x1001 is not page-aligned")]
    fn test_validate_rejects_unaligned_memmap_len() {
        static UNALIGNED: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1000),
            len: 0x1001,
        }];
        let mut info = make_valid_info();
        info.memmap = &UNALIGNED;
        info.reserved_regions = &[];
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved span overflows")]
    fn test_validate_rejects_reserved_span_overflow() {
        static OVERFLOW: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.reserved_regions = &OVERFLOW;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "memmap[0] span overflows")]
    fn test_validate_rejects_memmap_span_overflow() {
        static OVERFLOW: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.memmap = &OVERFLOW;
        info.reserved_regions = &[];
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kernel span overflows")]
    fn test_validate_rejects_kernel_span_overflow() {
        let mut info = make_valid_info();
        info.kern_size = u64::MAX;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "boot module span overflows")]
    fn test_validate_rejects_module_span_overflow() {
        static OVERFLOW: [BootModule; 1] = [BootModule {
            name: "vm",
            start: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.boot_modules = &OVERFLOW;
        info.as_report().validate_before_tables();
    }

    /// The kernel span must lie in a memmap or reserved span, so a map
    /// that covers neither must fail the strict gate.
    #[test]
    #[should_panic(expected = "must lie in a memmap or reserved_regions span")]
    fn test_validate_requiring_sources_rejects_kernel_span_outside_map() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS;
        // Point the kernel outside both tables (base 0x40000000, size 0x200000).
        info.kern_phys_base = PhysBytes(0x4000_0000);
        info.validate_requiring_sources();
    }

    /// A declared authority with no records is a fail-stop; it must not fall
    /// back to the other input even when that input's records are present.
    #[test]
    #[should_panic(expected = "declared RAM authority")]
    fn test_validate_requiring_sources_refuses_missing_authority() {
        let mut info = make_valid_info();
        info.source_records = &COVERING_RECORDS; // all DtbBootInput
        info.authority = RamAuthority::UEFI;
        info.validate_requiring_sources();
    }

    #[test]
    #[should_panic(expected = "does not match the canonical position")]
    fn test_validate_requiring_sources_rejects_misnamed_module_position() {
        static WRONG_NAME: [BootModule; 1] = [BootModule {
            name: "mib",
            start: PhysBytes(0x400000),
            len: 0x100000,
        }];
        let mut info = make_valid_info();
        info.boot_modules = &WRONG_NAME;
        info.validate_requiring_sources();
    }

    #[test]
    fn test_validate_accepts_valid_info() {
        // A valid layout passes the pre-table gate without panic.
        make_valid_info().as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kern_size must be non-zero")]
    fn test_validate_rejects_zero_kern_size() {
        let mut info = make_valid_info();
        info.kern_size = 0;
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "memmap must not be empty")]
    fn test_validate_rejects_empty_memmap() {
        let mut info = make_valid_info();
        info.memmap = &[];
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "boot_modules must not be empty")]
    fn test_validate_rejects_empty_boot_modules() {
        let mut info = make_valid_info();
        info.boot_modules = &[];
        // The strict gate keeps the non-empty module requirement; the
        // pre-table gate intentionally drops it for module-less test
        // kernels, so it cannot pin this invariant.
        info.source_records = &COVERING_RECORDS;
        info.validate_requiring_sources();
    }

    #[test]
    #[should_panic(expected = "exceeds MULTIBOOT_PARAM_BUF_SIZE")]
    fn test_validate_rejects_oversized_param_buf() {
        // param_buf length must not exceed MULTIBOOT_PARAM_BUF_SIZE (1024).
        // We cannot construct a `&'static [u8]` of length 1025 at compile time
        // without a `const` slice; instead we use a static buffer and slice it.
        static OVERFLOW_BUF: [u8; 1025] = [0; 1025];
        let mut info = make_valid_info();
        info.param_buf = &OVERFLOW_BUF[..];
        info.as_report().validate_before_tables();
    }

    #[test]
    fn test_validate_accepts_max_param_buf() {
        // param_buf length == 1024 (exactly MULTIBOOT_PARAM_BUF_SIZE) is OK.
        static MAX_BUF: [u8; 1024] = [0; 1024];
        let mut info = make_valid_info();
        info.param_buf = &MAX_BUF[..];
        info.as_report().validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "not above u32::MAX")]
    fn test_boot_postconditions_reject_low_virtual_base() {
        // The gate asserts `kern_virt_base > u32::MAX`.
        // This is its negative control (the positive side is exercised by
        // every boot path and by `make_valid_info`).
        let mut info = make_valid_info();
        info.kern_virt_base = VirBytes(0x1000_0000);
        info.check_boot_postconditions();
    }

    #[test]
    #[should_panic(expected = "not above u32::MAX")]
    fn test_boot_postconditions_reject_virtual_base_exactly_u32_max() {
        // The floor is strict: exactly u32::MAX (4 GiB - 1) is still below
        // it. A `>=` typo would accept this value while the distant
        // 0x1000_0000 negative control stays green.
        let mut info = make_valid_info();
        info.kern_virt_base = VirBytes(u64::from(u32::MAX));
        info.check_boot_postconditions();
    }

    #[test]
    fn test_boot_postconditions_accept_virtual_base_just_above_u32_max() {
        // Positive control at the exact boundary: u32::MAX + 1 is the
        // smallest admitted virtual base.
        let mut info = make_valid_info();
        info.kern_virt_base = VirBytes(u64::from(u32::MAX) + 1);
        info.check_boot_postconditions();
    }

    #[test]
    fn authority_binding_requires_a_record_from_the_declared_input() {
        use crate::memmap_source::{AddressDomain, SourceKind, SourceOrigin, SourceRange};

        let dtb_record = SourceRecord {
            id: 0,
            kind: SourceKind::Memory,
            origin: SourceOrigin::MemoryNode { node: 0, reg: 0 },
            range: SourceRange::new(0, 0x1000),
            input_object: crate::memmap_source::InputObjectId::DtbBootInput,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            address_domain: AddressDomain::Physical,
            raw_type: 0,
        };

        assert!(authority_has_source_record(
            &[dtb_record],
            RamAuthority::DTB
        ));
        assert!(!authority_has_source_record(
            &[dtb_record],
            RamAuthority::UEFI
        ));
        assert!(!authority_has_source_record(&[], RamAuthority::DTB));
        let mut uefi_record = dtb_record;
        uefi_record.input_object = crate::memmap_source::InputObjectId::UefiMemoryMap;
        assert!(authority_has_source_record(
            &[dtb_record, uefi_record],
            RamAuthority::UEFI
        ));
    }

    fn make_valid_report() -> crate::boot_storage::BootReport<'static> {
        let info = make_valid_info();
        crate::boot_storage::BootReport {
            memmap: info.memmap,
            reserved_regions: info.reserved_regions,
            boot_modules: info.boot_modules,
            platform_sources: info.platform_sources,
            param_buf: info.param_buf,
            source_records: &[],
            kern_virt_base: info.kern_virt_base,
            kern_phys_base: info.kern_phys_base,
            kern_size: info.kern_size,
        }
    }

    #[test]
    fn boot_report_before_tables_accepts_layout_without_sources() {
        // BeforeTables checks layout/overlap, not source coverage — and
        // that is also the only level that tolerates a *module-less* report.
        // The QEMU self-boot test kernels boot without boot modules, so the
        // level must not demand them; `requires_boot_modules` returning a
        // constant `true` would refuse that image at the pre-table gate.
        let mut report = make_valid_report();
        report.boot_modules = &[];
        report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "carries no memory-map source records")]
    fn boot_report_strict_rejects_same_layout_without_sources() {
        // Strict validation requires source coverage for the same
        // projection; the panic text is part of the contract.
        let info = make_valid_info();
        make_valid_report().validate_requiring_sources(info.authority);
    }
}
