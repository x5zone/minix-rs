//! KernelInfo — the in-process `kinfo_t` snapshot shared by the boot code
//! and `kmain`.
//!
//! Corresponds to Minix3's `kinfo_t` (minix/param.h, pre_init.c).
//! Stripped of multiboot-specific fields — UEFI provides the memory map directly.

use minix_types::{PhysBytes, ProcNr, VirBytes};

use crate::boot_storage::BootReport;
use crate::memmap_source::{RamAuthority, SourceRecord};
#[cfg(test)]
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
    /// The nine handoff fields, defined once in `BootReport`; field
    /// documentation lives there. Validation callers pass `&report`, and only
    /// constructors build the nested report.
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

/// Derive the image-tail stack top from the image span.
///
/// Both [`KernelInfo::kern_stack_top`] and the boot-side preflight
/// (`minix_kernel::boot_validate_and_prepare`) call this one definition, so
/// the accessor and the preflight cannot drift.
pub fn derive_kern_stack_top(kern_virt_base: VirBytes, kern_size: u64) -> VirBytes {
    VirBytes(
        kern_virt_base
            .0
            .checked_add(kern_size)
            .expect("kern_virt_base + kern_size overflows u64"),
    )
}

impl KernelInfo {
    /// The kernel's initial stack top, derived from the image span.
    ///
    /// Neither the wire nor this struct carries `kern_stack_top`: every
    /// producing leg computes it as `kern_virt_base + kern_size`, and the
    /// kernel-side jump uses this accessor. The boot entry's own stack is a
    /// different symbol: the link scripts pin `kernel_boot_stack_top` at
    /// `__bss_end` (64 KiB above `kernel_boot_stack_bottom`), while the 2 MiB
    /// `__image_end` rounding happens later, so the two tops are not the same
    /// address. Carrying `kern_stack_top` across the hop would restate an
    /// arithmetic identity on both ends.
    ///
    /// # Panics
    ///
    /// Panics on overflow — a `kern_virt_base + kern_size` that wraps u64
    /// means the image span itself is corrupt, and every consumer below
    /// would otherwise work with a bogus stack pointer.
    pub fn kern_stack_top(&self) -> VirBytes {
        derive_kern_stack_top(self.report.kern_virt_base, self.report.kern_size)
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
        Self::validate_view(&self.report, Some(self.authority));
    }

    /// The validation entry points differ only in whether the leg has
    /// declared its RAM authority: `Some(authority)` is the production gate
    /// that audits provenance; `None` is the pre-table gate used by
    /// module-less bootstrap test kernels. The authority parameter is the
    /// whole distinction — boot-module and kernel-span coverage checks are
    /// strict exactly when an authority is declared.
    fn validate_view(view: &BootReport<'_>, authority: Option<RamAuthority>) {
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
                let w_end = w[0].base.0.saturating_add(w[0].len as u64);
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

        // 3. All memory regions must be non-empty and page-aligned.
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

        // 4. At least one boot module (PM/VM/VFS/RS). Production-only:
        //    bootstrap test kernels hand over no init-server image.
        if authority.is_some() {
            assert!(
                !view.boot_modules.is_empty(),
                "KernelInfo: boot_modules must not be empty (no init servers?)"
            );
        }

        // 5. Boot parameter buffer must fit in MULTIBOOT_PARAM_BUF_SIZE.
        //    C: `char kinfo.param_buf[MULTIBOOT_PARAM_BUF_SIZE]` where
        //    MULTIBOOT_PARAM_BUF_SIZE = 1024 (earm/multiboot.h).
        //    The Rust variant uses a borrowed slice (`&'static [u8]`) so
        //    we enforce the same upper bound at validation time.
        assert!(
            view.param_buf.len() <= crate::boot_params::PARAM_BUF_CAP,
            "KernelInfo: param_buf length {} exceeds PARAM_BUF_CAP ({})",
            view.param_buf.len(),
            crate::boot_params::PARAM_BUF_CAP
        );

        // 6. Source records: the strict (production) gate declares the leg's
        //    RAM authority and requires records from *that* input; a missing
        //    authority is a fail-stop, never a fallback to the other input.
        //    The lenient gate audits whatever records are present.
        if let Some(authority) = authority {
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
                authority_has_source_record(view.source_records, authority),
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
        if authority.is_some() {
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
    /// bound), while this method checks the image's address lower bound and
    /// `kern_virt_base > kern_phys_base` (the higher-half delta), so every
    /// form's construction site calls both in order.
    ///
    /// # Panics
    ///
    /// Any failing postcondition fails fast (there is no recovery surface
    /// during boot; same weight as `validate`).
    pub fn check_boot_postconditions(&self) {
    // Two address checks live here (the method doc has the rationale). A check on
    // `kern_virt_base + kern_size` would recompute the same expression as
    // a tautology, and a `USER_STACK_TOP` check would compare a
    // compile-time constant with itself. The kernel image must sit above
    // 4 GiB (u32::MAX): a coarse lower bound, not the
    // per-architecture user/kernel split (the layout constants carry the
    // latter). The second check rejects an inverted base pair so the
    // higher-half delta cannot be zero or wrap.
    //
    // The syscall-entry placement check has one authority:
    // `syscall_entry_va()`.
    assert!(
        self.kern_virt_base.0 > u64::from(u32::MAX),
        "KernelInfo postcond: kern_virt_base (0x{:x}) is not above u32::MAX (the 4 GiB floor)",
        self.kern_virt_base.0
    );
    assert!(
        self.kern_virt_base.0 > self.kern_phys_base.0,
        "KernelInfo postcond: kern_virt_base (0x{:x}) must exceed kern_phys_base (0x{:x})",
        self.kern_virt_base.0,
        self.kern_phys_base.0
    );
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

/// Derived name view of [`BOOT_MODULE_IDENTITIES`], built by a const loop so
/// index drift cannot slip past the length check.
const fn derive_module_names() -> [&'static str; NR_BOOT_MODULES] {
    let mut out = [""; NR_BOOT_MODULES];
    let mut i = 0;
    while i < NR_BOOT_MODULES {
        out[i] = BOOT_MODULE_IDENTITIES[i].name;
        i += 1;
    }
    out
}

/// Derived process-number view of [`BOOT_MODULE_IDENTITIES`], built by a
/// const loop so index drift cannot slip past the length check.
const fn derive_module_proc_nrs() -> [ProcNr; NR_BOOT_MODULES] {
    let mut out = [ProcNr(0); NR_BOOT_MODULES];
    let mut i = 0;
    while i < NR_BOOT_MODULES {
        out[i] = BOOT_MODULE_IDENTITIES[i].proc_nr;
        i += 1;
    }
    out
}

/// Name view of the canonical module identities.
pub const MODULE_NAMES: [&str; NR_BOOT_MODULES] = derive_module_names();

/// Process-number view of the canonical module identities.
pub const BOOT_MODULE_PROC_NRS: [ProcNr; NR_BOOT_MODULES] = derive_module_proc_nrs();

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
        info.report.platform_sources = &NULL_PLATFORM_SOURCE;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kind 0")]
    fn platform_source_zero_kind_rejected() {
        let mut info = make_valid_info();
        info.report.platform_sources = &ZERO_KIND_PLATFORM_SOURCE;
        info.report.validate_before_tables();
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

    static ALL_MODULES: [BootModule; NR_BOOT_MODULES] = [
        BootModule { name: MODULE_NAMES[0], start: PhysBytes(0x400000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[1], start: PhysBytes(0x401000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[2], start: PhysBytes(0x402000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[3], start: PhysBytes(0x403000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[4], start: PhysBytes(0x404000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[5], start: PhysBytes(0x405000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[6], start: PhysBytes(0x406000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[7], start: PhysBytes(0x407000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[8], start: PhysBytes(0x408000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[9], start: PhysBytes(0x409000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[10], start: PhysBytes(0x40a000), len: 0x1000 },
        BootModule { name: MODULE_NAMES[11], start: PhysBytes(0x40b000), len: 0x1000 },
    ];

    static TWO_PLATFORM_SOURCES: [PlatformDescSource; 2] = [
        PlatformDescSource::new(crate::platform::RSDP, PhysBytes(0xE0000)),
        PlatformDescSource::new(crate::platform::DTB, PhysBytes(0x1da02000)),
    ];

    fn strict_report() -> crate::boot_storage::BootReport<'static> {
        let mut report = make_valid_report();
        report.boot_modules = &ALL_MODULES;
        report.platform_sources = &TWO_PLATFORM_SOURCES;
        report.source_records = &COVERING_RECORDS;
        report
    }

    #[test]
    fn test_validate_accepts_covering_source_records() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS;
        info.report.validate_before_tables();
        assert_eq!(info.kern_stack_top(), VirBytes(0xFFFF_8000_0020_0000));
        assert!(crate::memmap_source::audit_source_coverage(info.report.memmap, info.report.reserved_regions, info.report.source_records).is_ok());
    }

    /// The consumer-boundary audit is fail-closed: dropping the only record
    /// of the reserved span leaves it unexplained, and validation refuses to
    /// proceed instead of carrying a span with no provenance.
    #[test]
    #[should_panic(expected = "source records do not cover the projected map")]
    fn test_validate_rejects_span_without_source_record() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS[..1];
        info.report.validate_before_tables();
    }

    /// The strict gate turns "no records" into a boot refusal: an empty
    /// partition would otherwise skip the coverage audit silently.
    #[test]
    #[should_panic(expected = "carries no memory-map source records")]
    fn test_validate_requiring_sources_rejects_an_empty_partition() {
        make_valid_info().validate_requiring_sources();
    }

    /// A record set that belongs to the *other* input is not a declared-
    /// authority source record, so `authority_has_source_record` refuses it
    /// with "has no source records". The audit's own input filter is guarded
    /// by the mixed-input coverage test.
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
        info.report.source_records = &UEFI_RECORDS;
        info.validate_requiring_sources();
    }

    /// Records from the declared authority that do not cover the projected
    /// map hit the strict branch's own `Err` arm — the one the lenient
    /// negative test above does not reach.
    #[test]
    #[should_panic(expected = "does not cover the projected map")]
    fn test_validate_requiring_sources_rejects_undercovering_authority_records() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS[..1];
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
        info.report.source_records = &MIXED_RECORDS[..3];
        info.validate_requiring_sources();
    }

    #[test]
    fn test_validate_requiring_sources_accepts_covering_records() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS;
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
        info.report.reserved_regions = &RESERVED_ONLY;
        info.report.kern_phys_base = PhysBytes(0x1da00000);
        info.report.kern_size = 0x1000;
        info.report.source_records = &RECORDS;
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
        info.report.memmap = &ADJACENT;
        // The reserved span is not part of this face: drop it so the audit
        // only has to explain the two memmap nodes.
        info.report.reserved_regions = &[];
        // Kernel span [0x700000, 0x900000): neither node alone covers it.
        info.report.kern_phys_base = PhysBytes(0x700000);
        info.report.kern_size = 0x200000;
        info.report.source_records = &RECORDS;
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
        info.report.memmap = &BAD;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] base")]
    fn test_validate_rejects_unaligned_reserved_base() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da0_0001),
            len: 0x1000,
        }];
        let mut info = make_valid_info();
        info.report.reserved_regions = &BAD;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] length")]
    fn test_validate_rejects_unaligned_reserved_length() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da0_0000),
            len: 0x1001,
        }];
        let mut info = make_valid_info();
        info.report.reserved_regions = &BAD;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kern_virt_base + kern_size overflows u64")]
    fn kernel_stack_top_rejects_overflow() {
        // A forged wire envelope can carry a virtual base near u64::MAX.
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(u64::MAX - 0x10);
        info.report.kern_size = 0x100;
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
        info.report.memmap = &BAD;
        info.report.validate_before_tables();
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
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "must lie in a memmap or reserved_regions span")]
    fn test_validate_rejects_kernel_span_across_a_memmap_hole() {
        static RECORDS: [SourceRecord; 3] = [
            SourceRecord {
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x1000, 0x2000),
                ..crate::memmap_source::EMPTY_SOURCE_RECORD
            },
            SourceRecord {
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 1 },
                range: crate::memmap_source::SourceRange::new(0x3000, 0x4000),
                ..crate::memmap_source::EMPTY_SOURCE_RECORD
            },
            SourceRecord {
                kind: crate::memmap_source::SourceKind::ReservedOrdinary,
                origin: crate::memmap_source::SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x1da00000, 0x1da01000),
                ..crate::memmap_source::EMPTY_SOURCE_RECORD
            },
        ];
        static SPLIT: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x1000),
                len: 0x1000,
            },
            MemoryRegion {
                base: PhysBytes(0x3000),
                len: 0x1000,
            },
        ];
        let mut info = make_valid_info();
        info.report.memmap = &SPLIT;
        info.report.kern_phys_base = PhysBytes(0x2000);
        info.report.kern_size = 0x1000;
        info.report.source_records = &RECORDS;
        info.validate_requiring_sources();
    }

    #[test]
    fn test_validate_accepts_module_touching_kernel_below() {
        static TOUCHING: [BootModule; 1] = [BootModule {
            name: "ds",
            start: PhysBytes(0x1ff000),
            len: 0x1000,
        }];
        let mut info = make_valid_info();
        info.report.boot_modules = &TOUCHING;
        info.report.kern_phys_base = PhysBytes(0x200000);
        info.report.validate_before_tables();
    }

    #[test]
    fn test_validate_accepts_module_before_previous_module() {
        static TOUCHING: [BootModule; 2] = [
            BootModule {
                name: "vm",
                start: PhysBytes(0x401000),
                len: 0x1000,
            },
            BootModule {
                name: "ds",
                start: PhysBytes(0x400000),
                len: 0x1000,
            },
        ];
        let mut info = make_valid_info();
        info.report.boot_modules = &TOUCHING;
        info.report.validate_before_tables();
    }

    #[test]
    fn test_validate_accepts_touching_boot_modules() {
        static TOUCHING: [BootModule; 2] = [
            BootModule {
                name: "ds",
                start: PhysBytes(0x400000),
                len: 0x1000,
            },
            BootModule {
                name: "vm",
                start: PhysBytes(0x401000),
                len: 0x1000,
            },
        ];
        let mut info = make_valid_info();
        info.report.boot_modules = &TOUCHING;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[0] has zero length")]
    fn test_validate_rejects_zero_length_reserved() {
        static BAD: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1da00000),
            len: 0,
        }];
        let mut info = make_valid_info();
        info.report.reserved_regions = &BAD;
        info.report.validate_before_tables();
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
        info.report.platform_sources = &BAD;
        info.report.validate_before_tables();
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
        info.report.memmap = &UNORDERED;
        info.report.validate_before_tables();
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
        info.report.memmap = &OVERLAP;
        info.report.validate_before_tables();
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
        info.report.reserved_regions = &UNORDERED;
        info.report.validate_before_tables();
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
        info.report.reserved_regions = &OVERLAP;
        info.report.validate_before_tables();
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
        info.report.memmap = &CONV;
        info.report.reserved_regions = &RES;
        info.report.validate_before_tables();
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
        info.report.memmap = &CONV;
        info.report.reserved_regions = &RES;
        info.report.kern_phys_base = PhysBytes(0x8020_0000);
        info.report.kern_size = 0x1000;
        info.report.validate_before_tables();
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
        info.report.boot_modules = &OVER_KERNEL;
        info.report.validate_before_tables();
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
        info.report.boot_modules = &OVERLAP;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "length 0x1001 is not page-aligned")]
    fn test_validate_rejects_unaligned_memmap_len() {
        static UNALIGNED: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(0x1000),
            len: 0x1001,
        }];
        let mut info = make_valid_info();
        info.report.memmap = &UNALIGNED;
        info.report.reserved_regions = &[];
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved_regions[1] span overflows u64")]
    fn test_validate_rejects_reserved_span_overflow() {
        static OVERFLOW: [MemoryRegion; 2] = [
            MemoryRegion {
                base: PhysBytes(0x1da0_0000),
                len: 0x1000,
            },
            MemoryRegion {
                base: PhysBytes(u64::MAX - 1),
                len: 4,
            },
        ];
        let mut info = make_valid_info();
        info.report.reserved_regions = &OVERFLOW;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "memmap[0] span overflows")]
    fn test_validate_rejects_memmap_span_overflow() {
        static OVERFLOW: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.report.memmap = &OVERFLOW;
        info.report.reserved_regions = &[];
        info.report.validate_before_tables();
    }

    /// Cross-table memmap overflow: the merge walk's `checked_add` fires
    /// while both lists are non-empty.
    #[test]
    #[should_panic(expected = "memmap span overflows u64")]
    fn test_validate_rejects_cross_table_memmap_overflow() {
        static OVERFLOW: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.report.memmap = &OVERFLOW;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "reserved span overflows u64")]
    fn test_validate_rejects_cross_table_reserved_overflow() {
        static OVERFLOW: [MemoryRegion; 1] = [MemoryRegion {
            base: PhysBytes(u64::MAX - 1),
            len: 4,
        }];
        let mut info = make_valid_info();
        info.report.reserved_regions = &OVERFLOW;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kernel span overflows")]
    fn test_validate_rejects_kernel_span_overflow() {
        let mut info = make_valid_info();
        info.report.kern_size = u64::MAX;
        info.report.validate_before_tables();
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
        info.report.boot_modules = &OVERFLOW;
        info.report.validate_before_tables();
    }

    /// The kernel span must lie in a memmap or reserved span, so a map
    /// that covers neither must fail the strict gate.
    #[test]
    #[should_panic(expected = "must lie in a memmap or reserved_regions span")]
    fn test_validate_requiring_sources_rejects_kernel_span_outside_map() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS;
        // Point the kernel outside both tables (base 0x40000000, size 0x200000).
        info.report.kern_phys_base = PhysBytes(0x4000_0000);
        info.validate_requiring_sources();
    }

    /// A declared authority with no records is a fail-stop; it must not fall
    /// back to the other input even when that input's records are present.
    #[test]
    #[should_panic(expected = "has no source records")]
    fn test_validate_requiring_sources_refuses_missing_authority() {
        let mut info = make_valid_info();
        info.report.source_records = &COVERING_RECORDS; // all DtbBootInput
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
        info.report.boot_modules = &WRONG_NAME;
        info.validate_requiring_sources();
    }

    #[test]
    fn test_validate_accepts_valid_info() {
        // A valid layout passes the pre-table gate without panic.
        make_valid_info().report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "kern_size must be non-zero")]
    fn test_validate_rejects_zero_kern_size() {
        let mut info = make_valid_info();
        info.report.kern_size = 0;
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "memmap must not be empty")]
    fn test_validate_rejects_empty_memmap() {
        let mut info = make_valid_info();
        info.report.memmap = &[];
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "boot_modules must not be empty")]
    fn test_validate_rejects_empty_boot_modules() {
        let mut info = make_valid_info();
        info.report.boot_modules = &[];
        // The strict gate keeps the non-empty module requirement; the
        // pre-table gate intentionally drops it for module-less test
        // kernels, so it cannot pin this invariant.
        info.report.source_records = &COVERING_RECORDS;
        info.validate_requiring_sources();
    }

    #[test]
    #[should_panic(expected = "exceeds PARAM_BUF_CAP")]
    fn test_validate_rejects_oversized_param_buf() {
        // param_buf length must not exceed PARAM_BUF_CAP (1024).
        // We cannot construct a `&'static [u8]` of length 1025 at compile time
        // without a `const` slice; instead we use a static buffer and slice it.
        static OVERFLOW_BUF: [u8; 1025] = [0; 1025];
        let mut info = make_valid_info();
        info.report.param_buf = &OVERFLOW_BUF[..];
        info.report.validate_before_tables();
    }

    #[test]
    fn test_validate_accepts_max_param_buf() {
        // param_buf length == 1024 (exactly MULTIBOOT_PARAM_BUF_SIZE) is OK.
        static MAX_BUF: [u8; 1024] = [0; 1024];
        let mut info = make_valid_info();
        info.report.param_buf = &MAX_BUF[..];
        info.report.validate_before_tables();
    }

    #[test]
    #[should_panic(expected = "not above u32::MAX")]
    fn test_boot_postconditions_reject_low_virtual_base() {
        // The gate asserts `kern_virt_base > u32::MAX`.
        // This is its negative control (the positive side is exercised by
        // every boot path and by `make_valid_info`).
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(0x1000_0000);
        info.report.check_boot_postconditions();
    }

    #[test]
    #[should_panic(expected = "not above u32::MAX")]
    fn test_boot_postconditions_reject_virtual_base_exactly_u32_max() {
        // The floor is strict: exactly u32::MAX (4 GiB - 1) is still below
        // it. A `>=` typo would accept this value while the distant
        // 0x1000_0000 negative control stays green.
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(u64::from(u32::MAX));
        info.report.check_boot_postconditions();
    }

    #[test]
    #[should_panic(expected = "must exceed kern_phys_base")]
    fn test_boot_postconditions_reject_inverted_base_pair() {
        // The higher-half jump subtracts phys from virt; a fabricated report
        // with the order reversed must fail here, not panic inside the jump.
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(0x1_0000_0000);
        info.report.kern_phys_base = PhysBytes(0x1_0000_1000);
        info.report.check_boot_postconditions();
    }

    #[test]
    #[should_panic(expected = "must exceed kern_phys_base")]
    fn test_boot_postconditions_reject_equal_base_pair() {
        // `>` vs `>=`: an equal pair must fail, otherwise the higher-half
        // delta becomes zero and the jump lands in the identity window.
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(0x1_0000_0000);
        info.report.kern_phys_base = PhysBytes(0x1_0000_0000);
        info.report.check_boot_postconditions();
    }

    #[test]
    fn test_boot_postconditions_accept_virtual_base_just_above_u32_max() {
        // Positive control at the exact boundary: u32::MAX + 1 is the
        // smallest admitted virtual base.
        let mut info = make_valid_info();
        info.report.kern_virt_base = VirBytes(u64::from(u32::MAX) + 1);
        info.report.check_boot_postconditions();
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
        let mut reserved = dtb_record;
        reserved.kind = SourceKind::ReservedNoMap;
        assert!(authority_has_source_record(&[reserved], RamAuthority::DTB));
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
            memmap: info.report.memmap,
            reserved_regions: info.report.reserved_regions,
            boot_modules: info.report.boot_modules,
            platform_sources: info.report.platform_sources,
            param_buf: info.report.param_buf,
            source_records: &[],
            kern_virt_base: info.report.kern_virt_base,
            kern_phys_base: info.report.kern_phys_base,
            kern_size: info.report.kern_size,
        }
    }

    #[test]
    fn boot_report_before_tables_accepts_layout_without_sources() {
        // BeforeTables checks layout/overlap, not source coverage — and
        // that is also the only level that tolerates a *module-less* report.
        // The QEMU self-boot test kernels boot without boot modules, so the
        // level must not demand them; the strict branch in `validate_view`
        // is the only one that requires boot modules.
        let mut report = make_valid_report();
        report.boot_modules = &[];
        report.validate_before_tables();
    }

    #[test]
    fn strict_gate_checks_every_module_position_and_platform_source() {
        strict_report().validate_requiring_sources(RamAuthority::DTB);
    }

    #[test]
    #[should_panic(expected = "boot_modules[1]")]
    fn strict_gate_rejects_a_wrong_name_at_module_position_one() {
        let mut modules = ALL_MODULES;
        modules[1].name = "wrong";
        let mut report = strict_report();
        report.boot_modules = &modules;
        report.validate_requiring_sources(RamAuthority::DTB);
    }

    #[test]
    #[should_panic(expected = "platform_sources[1]")]
    fn strict_gate_rejects_a_null_second_platform_source() {
        let mut sources = TWO_PLATFORM_SOURCES;
        sources[1] = PlatformDescSource::new(crate::platform::DTB, PhysBytes(0));
        let mut report = strict_report();
        report.platform_sources = &sources;
        report.validate_requiring_sources(RamAuthority::DTB);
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
