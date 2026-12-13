//! The memory map of the device-tree boot chains: one concrete collector plus
//! the two-table shape every boot chain hands the OS semantic layer.
//!
//! Semantic contract (the positive use of axiom 3): every boot chain exposes
//! the **same** shape to the OS semantic layer — two `'static` tables,
//! conventional (the PMM may allocate from it directly) and reserved (touched
//! through the Direct Map at run time but never reallocated). Each chain's own
//! firmware shape (UEFI `GetMemoryMap`, DTB `/memory`) stays inside its own
//! collector and does not leak into consumers (a hard-coded single QEMU virt
//! DRAM region must not be delivered to the kernel directly — it is exactly the
//! leak this contract closes).
//!
//! The contract is carried by the **result shape** that [`DtbMemoryMap::collect_owned`]
//! returns, not by a trait. A trait here would advertise source substitutability
//! that no call site uses: no consumer ever took the collector as a trait object
//! or under a generic bound, the production UEFI leg cannot satisfy the
//! "two `'static` tables" signature while boot services are still alive (its
//! classification writes into the handoff arena instead), and a placeholder for
//! a boot form this repository does not have can only implement it by returning
//! two empty tables — an empty table that looks like a valid answer is worse
//! than no answer, because it fails deep in the kernel instead of at the edge.
//! A caller names the concrete collector it uses. An interface becomes worth
//! introducing when a second source gains a consumer that genuinely wants to be
//! source-agnostic.
//!
//! The boot-form layer is **not** merged here (axiom 3: the standalone
//! `opensbi_helpers::prepare_boot` executable and the `bootface` self-boot
//! face correspond to different machine
//! states; this layer only unifies the memmap source underneath).
//!
//! Implementation placement: this DTB collector lives in the library (DTB
//! parsing is isomorphic for every bare-metal boot face, and the `fdt`
//! dependency is already on this library's list). The UEFI leg lives in
//! boot-shim, because `GetMemoryMap` needs the `uefi` crate, which must not
//! point back into this library.

use crate::kernel_info::MemoryRegion;
use minix_types::PhysBytes;

/// Capacity of the DTB memory map. Symmetric with the kernel-image bootface
/// capacity; consumer semantics are unchanged.
const DTB_MEMMAP_MAX: usize = 8;

/// Capacity of the memory reservation block scan. A missing `{0, 0}`
/// terminator makes the library keep yielding pairs, so this cap turns that
/// malformed shape into a refusal instead of a silent over-read.
const DTB_MRB_MAX: usize = 16;

/// Why a DTB memory map could not be produced.
///
/// Capacity is a policy input, not a display detail: dropping the excess
/// would hand the kernel a map that silently lacks a real RAM or reserved
/// range, so the collector fails instead of truncating.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum DtbMemMapError {
    /// `/memory` produced more conventional spans than `DTB_MEMMAP_MAX`
    /// (the firmware-prefix split and the declared reservations each add
    /// spans, so the count is taken after both).
    TooManyFreeRegions,
    /// The reserved table (firmware prefix plus declared reservations) needs
    /// more entries than `DTB_MEMMAP_MAX`.
    TooManyReservedRegions,
    /// A declared range wraps past the 64-bit address space: `address + size`
    /// does not fit, so the range itself is malformed.
    RangeOverflow,
    /// A declared range is well formed but its exclusive end point is exactly
    /// 2^64 (or the outward page rounding lands there). The record layer keeps
    /// a 128-bit exclusive end and can represent this range; the projection
    /// layer cannot — `MemoryRegion` is a 64-bit base plus a `usize` length, so
    /// `SourceRange::projectable_end` rejects the highest page. The refusal
    /// is an input-policy choice at the projection boundary and is named
    /// separately so it can never be a side effect of arithmetic.
    UnsupportedPhysicalAddressEnd,
    /// Two `/reserved-memory` declarations **partially** overlap. Exact
    /// duplicates (same range, same intent) are deduplicated in the projection
    /// while both source records survive; the same range declared with and
    /// without `no-map` is a semantic conflict
    /// (`ConflictingReservationAttributes`), not a duplicate.
    OverlappingReservedRanges,
    /// A `/reserved-memory` entry states its extent in a shape this collector
    /// cannot read: cell counts above two, or a `reg` that does not parse.
    /// Skipping it would free pages firmware reserved.
    UnsupportedReservedDeclaration,
    /// A `/reserved-memory` child declares only `size` (no `reg`): it asks for
    /// a *dynamically allocated* region. This boot has no allocator that could
    /// place it, so there is no range to reserve — silently ignoring the node
    /// would hand the pages to the PMM while a later consumer still expects
    /// them to be reserved. Reject instead of guessing a placement.
    UnsupportedDynamicReservation,
    /// A `/memory` `reg` tuple whose extent this collector cannot read: the
    /// size word is missing at the declared cell width (a truncated property,
    /// or `#size-cells = 0`) or the size is zero. Treating such a tuple as
    /// absent would silently drop RAM from the panorama, so it is refused.
    UnsupportedMemoryReg,
    /// The `/reserved-memory` parent does not declare `ranges` at all. DTSpec
    /// requires the property; a missing one is a malformed input, not an
    /// unsupported feature.
    MissingReservedMemoryRanges,
    /// The `/reserved-memory` parent declares a non-empty `ranges`: child
    /// addresses would need a translation this collector does not implement.
    /// The input is well-formed — this is a project supported-subset limit.
    UnsupportedReservedMemoryRanges,
    /// The `/reserved-memory` parent (or the root) does not declare
    /// `#address-cells` / `#size-cells`. DTSpec requires both.
    MissingReservedMemoryCells,
    /// The parent's cell counts differ from the root's. DTSpec says they
    /// *should* match; requiring equality is this project's supported subset,
    /// because child `reg` is read as physical as written.
    MismatchedReservedMemoryCells,
    /// A `/reserved-memory` child declares both `no-map` and `reusable`; the
    /// devicetree specification makes the two mutually exclusive.
    ConflictingReservationAttributes,
    // A `reg` ending in a truncated tuple is refused before the `fdt`
    // iterator runs (`UnsupportedMemoryReg` / `UnsupportedReservedDeclaration`):
    // the iterator would stop quietly at the short tail.
    /// A marker property (`no-map`, `reusable`) carries a value; both are
    /// defined as empty properties, and a value means the encoding is wrong.
    NonEmptyReservationAttribute,
    /// The memory reservation block has more entries than `DTB_MRB_MAX` (a
    /// missing terminator also lands here).
    TooManyMemoryReservations,
    /// A memory reservation entry has a zero size but a non-zero address. Only
    /// `{0, 0}` terminates the block; a zero-length entry is malformed and
    /// must not be silently accepted as a reservation.
    ZeroLengthMemoryReservation,
    /// Two memory reservation block entries overlap. DTSpec 5.3.2 says the
    /// regions "shall not overlap each other", so an identical pair is an
    /// overlap too — no deduplication here, unlike `/reserved-memory`
    /// duplicates, which are a project-level tolerance.
    OverlappingMemoryReservations,
    /// A non-`no-map` `/reserved-memory` declaration shares a page with a
    /// memory-reservation-block entry. The MRB forbids access until an
    /// explicit use, while the ordinary reservation promises the range stays
    /// reachable; no single projection can honour both claims.
    MrbConflictingReservation,
    /// A `/memory` node carries a `status` other than "okay" (or an unknown
    /// value). Such memory is not described as usable RAM, so handing it to
    /// the allocator would ignore the node's own state.
    UnsupportedMemoryNodeStatus,
    /// Two `/memory` declarations partially overlap. A partial overlap would
    /// place the same page in the panorama twice; this project refuses it as a
    /// firmware input anomaly (exact duplicates are deduplicated instead).
    OverlappingMemoryRanges,
    /// A `/memory` node is marked `hotpluggable`. The kernel has no memory
    /// removal mechanism, so removable memory must not enter the PMM.
    HotpluggableMemoryUnsupported,
    /// The source-record buffer would overflow. Unreachable while the two
    /// projections fit their own capacities; kept as a refusal so a future
    /// capacity change cannot silently drop a record.
    TooManySourceRecords,
}

// Every collection lands on the caller's stack via `collect_owned`; there is
// no process-wide `'static` table, so there is no one-shot guard to re-enter
// and no "one `'static` collect per boot face" rule to enforce.

/// One collection, in caller-owned storage.
///
/// `collect_owned` projects this onto the caller's stack, so long-lived and
/// short-lived consumers share one collection shape.
/// Owned projection tables returned by [`DtbMemoryMap::collect_owned`].
///
/// The source records ride along so a caller that keeps its own semantic
/// tables (the U-Boot shim's `BootStorage`) does not need a second,
/// `'static` collection just to obtain the provenance list.
pub struct DtbMapOwned {
    free: [MemoryRegion; DTB_MEMMAP_MAX],
    free_len: usize,
    reserved: [MemoryRegion; DTB_MEMMAP_MAX],
    reserved_len: usize,
    sources: [SourceRecord; DTB_SOURCE_MAX],
    sources_len: usize,
    /// Unclipped `/memory` panorama: the EBS-side
    /// reservation cross-check (`resv_claims::capture`) needs it, and the
    /// owned form serves a second collection on the same boot face — a
    /// process-wide guard would trip on UEFI's standard EBS-retry attempt 2.
    panorama: [MemoryRegion; DTB_MEMMAP_MAX],
    panorama_len: usize,
}

impl DtbMapOwned {
    /// Conventional (allocatable) spans, in the order the collector built them.
    pub fn free(&self) -> &[MemoryRegion] {
        &self.free[..self.free_len]
    }

    /// Reachable-but-never-reallocated spans.
    pub fn reserved(&self) -> &[MemoryRegion] {
        &self.reserved[..self.reserved_len]
    }

    /// Per-declaration provenance records for the two tables above.
    pub fn sources(&self) -> &[SourceRecord] {
        &self.sources[..self.sources_len]
    }

    /// The unclipped `/memory` panorama (exact duplicates folded) — the
    /// input view that still carries declarations outside `/memory`'s
    /// clipped RAM range.
    pub fn panorama(&self) -> &[MemoryRegion] {
        &self.panorama[..self.panorama_len]
    }
}

// `collect_owned` writes nothing process-wide, so "re-entry overwrites a
// live `'static` slice" is not a representable hazard and there is no
// one-shot guard to trip.

/// Capacity of the source-record buffer. The bound comes from the **input**
/// caps this collector enforces, not from the projection tables: `/memory`
/// spans and declared reservations each stop at `DTB_MEMMAP_MAX` (the same
/// `push_span`/`push_declared` caps — `no-map` declarations count too), the
/// firmware prefix cannot outnumber `/memory` spans, and the MRB stops at
/// `DTB_MRB_MAX`. 40 = 8 + 8 + 16 + 8 is reachable at exactly those caps.
/// Exact duplicates keep their record without adding a projection span, so a
/// blob that repeats the same tuple more often than the projection caps allow
/// can exceed 40; that case is refused (`TooManySourceRecords`), never
/// truncated.
pub const DTB_SOURCE_CAP: usize = DTB_MEMMAP_MAX + DTB_MEMMAP_MAX + DTB_MRB_MAX + DTB_MEMMAP_MAX;
const DTB_SOURCE_MAX: usize = DTB_SOURCE_CAP;

/// Which declaration a range came from. Records are facts; every policy
/// projection (PMM, mapping denial, access denial) decides on its own how to
/// intersect, round and merge them.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SourceKind {
    /// A `/memory` `reg` span (the RAM panorama).
    Memory,
    /// The firmware-resident prefix carved out of a `/memory` span.
    FirmwarePrefix,
    /// One entry of the device-tree memory reservation block (MRB).
    MrbEntry,
    /// A `/reserved-memory` child range without `no-map` or `reusable`.
    ReservedOrdinary,
    /// A `/reserved-memory` child range marked `reusable`.
    ReservedReusable,
    /// A `/reserved-memory` child range marked `no-map`.
    ReservedNoMap,
    /// A structurally valid firmware descriptor whose disposition puts it
    /// outside both ordinary tables (`Side`, `Excluded`, `DevicePath`).
    /// The record keeps its provenance (identity, range, `raw_type`); the
    /// coverage audit ignores it because it explains no projected byte.
    UefiExcluded,
}

/// Where inside the input object a record came from. Two declarations of the
/// same range must stay distinguishable, so identity is not the byte range.
/// Ordinals are 0-based in document order: `node` counts matching nodes only
/// (`/memory` nodes for the first variant, `/reserved-memory` children for the
/// last), and `reg` counts tuples **inside that node's `reg` property**.
///
/// [`SourceOrigin::UefiDescriptor`] names the other input-object class: the
/// final `GetMemoryMap` snapshot, whose local identity is the descriptor's
/// 0-based index in that snapshot.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SourceOrigin {
    /// The `node`-th `/memory` node, `reg` tuple `reg`.
    MemoryNode { node: u16, reg: u16 },
    /// Derived by this project from the `/memory` record `memory_id`, cut at
    /// `cut` (the boot-path `firmware_reserve_end` the range was intersected
    /// with), so the derivation stays explainable after the DTB is released.
    FirmwarePrefix { memory_id: u16, cut: u64 },
    /// The `entry`-th memory reservation block entry (0-based, terminator
    /// excluded).
    MrbEntry(u16),
    /// The `node`-th `/reserved-memory` child, `reg` tuple `reg`.
    ReservedMemoryChild { node: u16, reg: u16 },
    /// The `index`-th descriptor of the final `GetMemoryMap` snapshot.
    UefiDescriptor { index: u16 },
}

/// A projection span that no source record can explain: either a free span not
/// covered by `/memory` records, or a reserved span not covered by reservation
/// records. A projection is a *view*; every byte in it must be traceable.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum SourceAuditError {
    FreeSpanWithoutMemorySource { start: u64, end_exclusive: u128 },
    ReservedSpanWithoutSource { start: u64, end_exclusive: u128 },
}

/// A record with every field zeroed, for fixed-size static arrays.
pub const EMPTY_SOURCE_RECORD: SourceRecord = SourceRecord {
    id: 0,
    kind: SourceKind::Memory,
    origin: SourceOrigin::MrbEntry(0),
    range: SourceRange::new(0, 0),
    input_object: InputObjectId::DtbBootInput,
    local_source: 0,
    snapshot_id: 0,
    attribute: 0,
    virtual_start: 0,
    address_domain: AddressDomain::Physical,
    raw_type: 0,
};

/// Check that both projections are fully covered by source records of the
/// matching kind. This is the invariant a boot path can act on: it refuses to
/// boot if a projected span has no source identity behind it.
///
/// No input filter: callers that hold records from a single input (every
/// producer leg) want exactly this. Consumers that hold records from several
/// inputs at once must use [`audit_source_coverage_for`].
pub fn audit_source_coverage(
    free: &[MemoryRegion],
    reserved: &[MemoryRegion],
    sources: &[SourceRecord],
) -> Result<(), SourceAuditError> {
    audit_source_coverage_for(free, reserved, sources, None)
}

/// Coverage audit restricted to records from one input object.
///
/// On an aarch64 UEFI boot the record list holds both the final memory-map
/// descriptors and the configuration-table DTB's declarations. Only the
/// memory-map records are authoritative for the UEFI projections: a DTB
/// `/memory` record must not stand in for a descriptor the firmware map did
/// not report. `None` keeps the unfiltered behaviour.
pub fn audit_source_coverage_for(
    free: &[MemoryRegion],
    reserved: &[MemoryRegion],
    sources: &[SourceRecord],
    authority: Option<InputObjectId>,
) -> Result<(), SourceAuditError> {
    // Only physical records can explain a physical projection. The decoder
    // already refuses a non-physical range on an ordinary kind; this guard
    // keeps the audit independent of that earlier gate.
    let admitted = |r: &SourceRecord, keep: bool| {
        keep && r.address_domain == AddressDomain::Physical
            && authority.is_none_or(|a| r.input_object == a)
    };
    for span in free {
        let start = span.base.0;
        let end = start as u128 + span.len as u128;
        if !records_cover(start as u128, end, sources, |r| {
            admitted(r, r.kind == SourceKind::Memory)
        }) {
            return Err(SourceAuditError::FreeSpanWithoutMemorySource {
                start,
                end_exclusive: end,
            });
        }
    }
    for span in reserved {
        let start = span.base.0;
        let end = start as u128 + span.len as u128;
        let is_reservation_record = |r: &SourceRecord| match r.kind {
            SourceKind::Memory
            | SourceKind::UefiExcluded
            | SourceKind::MrbEntry
            | SourceKind::ReservedNoMap => false,
            SourceKind::FirmwarePrefix
            | SourceKind::ReservedOrdinary
            | SourceKind::ReservedReusable => true,
        };
        // Each reserved span is projected by one of two rules, and the audit
        // must use the same one:
        //   * a declared reservation rounds **outward** to whole pages
        //     (`declared_page_range`), so its record is widened the same way —
        //     otherwise a legal unaligned declaration looks like a gap;
        //   * the firmware prefix is derived from `/memory` through
        //     `push_span`, which rounds **inward** (C rounds the start up and
        //     the length down independently, so unaligned declarations can
        //     overshoot; `push_span` uses rounddown(addr + len)), so the
        //     record's raw extent already contains the projected span (aligned inputs coincide).
        if !records_cover_mixed(start as u128, end, sources, |r| {
            admitted(r, is_reservation_record(r))
        }) {
            return Err(SourceAuditError::ReservedSpanWithoutSource {
                start,
                end_exclusive: end,
            });
        }
    }
    Ok(())
}

/// Greedy union coverage: `[start, end)` is covered when records admitted by
/// `keep` can be chained without a gap. Small tables make the O(n^2) scan
/// cheaper than sorting.
fn records_cover<F: Fn(&SourceRecord) -> bool>(
    start: u128,
    end: u128,
    sources: &[SourceRecord],
    keep: F,
) -> bool {
    let mut cursor = start;
    while cursor < end {
        let mut next = cursor;
        for r in sources {
            if !keep(r) {
                continue;
            }
            let rs = r.range.start as u128;
            let re = r.range.end_exclusive;
            if rs <= cursor && cursor < re && re > next {
                next = re;
            }
        }
        if next == cursor {
            return false;
        }
        cursor = next;
    }
    true
}

/// Greedy union coverage with **per-kind** rounding: a declared reservation is
/// widened outward to whole pages (it is projected that way), a firmware
/// prefix keeps its raw extent (it is projected inward, so the raw range
/// already contains the projection).
///
/// One blanket rule is wrong in one direction either way: widening the prefix
/// would hide a real gap, and not widening a declaration reports one that does
/// not exist.
fn records_cover_mixed<F: Fn(&SourceRecord) -> bool>(
    start: u128,
    end: u128,
    sources: &[SourceRecord],
    keep: F,
) -> bool {
    let page = PAGE_BYTES as u128;
    let outward = |r: &SourceRecord| -> (u128, u128) {
        let rs = (r.range.start as u128) & !(page - 1);
        let re = (r.range.end_exclusive + page - 1) & !(page - 1);
        (rs, re)
    };
    let raw = |r: &SourceRecord| -> (u128, u128) {
        (r.range.start as u128, r.range.end_exclusive)
    };
    let mut cursor = start;
    while cursor < end {
        let mut next = cursor;
        for r in sources {
            if !keep(r) {
                continue;
            }
            let (rs, re) = if r.kind == SourceKind::FirmwarePrefix {
                raw(r)
            } else {
                outward(r)
            };
            if rs <= cursor && cursor < re && re > next {
                next = re;
            }
        }
        if next == cursor {
            return false;
        }
        cursor = next;
    }
    true
}

/// A numeric range carried by a source record.
///
/// The record's [`AddressDomain`] says how to read it: only `Physical` ranges
/// enter a physical page set, and every projection checks the domain before it
/// uses one, so an I/O-port-space descriptor never lands in the PMM sets. The
/// wire format stores the same `start`/`end` pair plus the domain tag.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SourceRange {
    pub start: u64,
    pub end_exclusive: u128,
}

impl SourceRange {
    pub const fn new(start: u64, end_exclusive: u128) -> Self {
        Self {
            start,
            end_exclusive,
        }
    }

    /// `Some(end)` when the end fits in 64 bits; `None` when it is exactly
    /// `2^64` — the highest page, which the u64 projection arithmetic cannot
    /// carry yet.
    pub const fn projectable_end(self) -> Option<u64> {
        if self.end_exclusive < PHYS_END {
            Some(self.end_exclusive as u64)
        } else {
            None
        }
    }
}

/// One physical range carried by the source layer. For input declarations
/// (`kind` other than `FirmwarePrefix`) the range is the declared extent, byte
/// for byte; for a derived reservation (`FirmwarePrefix`) it is the **derived**
/// extent `M_i ∩ [0, F)`. No page range is stored here — `/memory` projects
/// inward (`FullPages`) while reservations project outward, so a single
/// precomputed page extent would bake one consumer's rule into every consumer.
/// The field is a [`SourceRange`] (numeric start/end), not a page range:
/// the record keeps the numeric range and its [`AddressDomain`], and each
/// projection checks the domain before it builds a physical page set. An end
/// of `2^64` is representable at the record layer; whether a projection can
/// deliver it is a separate question answered by `projectable_end()` and the
/// refusal at each projection site.
///
/// **This is the forensic provenance layer, not the automatic-audit input
/// table.** The audit reads `kind`/`range`/`address_domain`/`input_object`;
/// the remaining fields preserve raw firmware facts (type, attributes,
/// virtual start, snapshot identity, local source index) so a failed boot
/// can still explain why a range was classified as it was. Absence of a
/// normal-path reader is not evidence that a field is dead. Keep the 72 B
/// layout and the v1 wire record unchanged; reopen a field only with measured
/// arena pressure and field-by-field proof that it has no independent
/// diagnostic value.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct SourceRecord {
    /// Wire-layout alias of `local_source`; cross-input references need
    /// `(InputObjectId, u16 local_source)`, never this id alone.
    pub id: u16,
    pub kind: SourceKind,
    pub origin: SourceOrigin,
    pub range: SourceRange,
    /// Which input object the record came from.
    pub input_object: InputObjectId,
    /// Index inside that input object (DTB: record ordinal, UEFI: descriptor
    /// index). Together with `input_object` it is the cross-input reference.
    pub local_source: u16,
    /// Which `GetMemoryMap` snapshot produced the record; 0 for DTB inputs.
    pub snapshot_id: u64,
    /// The firmware descriptor's `Attribute`; 0 for DTB inputs.
    pub attribute: u64,
    /// The firmware descriptor's `VirtualStart`; 0 for DTB inputs.
    pub virtual_start: u64,
    /// Which address space [`Self::range`] is expressed in.
    pub address_domain: AddressDomain,
    /// The firmware's own memory-type value (`EFI_MEMORY_DESCRIPTOR.Type`);
    /// 0 for inputs that are not a UEFI memory map. `kind` is this project's
    /// role classification — the two must not be confused: `LOADER_DATA` and
    /// `ACPI_RECLAIM` share a role but not a type.
    pub raw_type: u32,
}

/// Address space of a [`SourceRecord`] range. Projected records are physical;
/// non-physical records are provenance only, and the tag keeps them from being
/// mistaken for physical ranges.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum AddressDomain {
    Physical,
    /// Wire tag 1 is a reserved domain, pinned by
    /// `handoff_v1::tests::wire_tag_constants_are_pinned`. Keeping it
    /// decodable stops a future virtual-space record from being mistaken for
    /// a physical one or from silently reusing the tag; `decode` refuses
    /// ordinary records in a non-physical domain, while `UefiExcluded` may
    /// decode as non-physical provenance that the coverage audit ignores. No
    /// producer emits it today, and `virtual_start` is a separate UEFI
    /// descriptor field, not the domain of a `SourceRange`.
    Virtual,
    /// `EFI_MEMORY_DESCRIPTOR.Type == 12` (`EfiMemoryMappedIOPortSpace`):
    /// the descriptor's start/count are an I/O-port space address, not a
    /// physical address. Records in this domain are provenance only; they
    /// never enter the PMM physical page sets.
    UefiMmioPortSpace,
}

impl AddressDomain {
    pub const fn tag(self) -> u8 {
        match self {
            Self::Physical => 0,
            Self::Virtual => 1,
            Self::UefiMmioPortSpace => 2,
        }
    }

    pub const fn from_tag(tag: u8) -> Option<Self> {
        match tag {
            0 => Some(Self::Physical),
            1 => Some(Self::Virtual),
            2 => Some(Self::UefiMmioPortSpace),
            _ => None,
        }
    }
}

/// Identity of the input object a [`SourceRecord`] came from.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum InputObjectId {
    /// A device-tree blob (configuration table, disk, or firmware `a1`).
    DtbBootInput,
    /// The `GetMemoryMap` snapshot taken by the EBS pairing loop.
    UefiMemoryMap,
    // Numeric tag 2 is reserved so a future input class does not reuse it
    // silently.
}

/// Which input object may declare this boot's RAM authority.
///
/// A closed two-variant enum, **not** a newtype over [`InputObjectId`]: the
/// authority domain is deliberately narrower. `InputObjectId` grows when a new
/// wire producer appears (it is decoded from a tag), while an authority is a
/// statement only the boot leg itself can make. Keeping them as separate
/// enums means:
///
/// - a decoded `InputObjectId` (or a future third variant) cannot be passed
///   where an authority is required — the types differ, so it does not compile;
/// - adding an `InputObjectId` variant does **not** silently widen the
///   authority domain; someone has to add the variant here too.
///
/// The mapping to the wire identity is explicit in [`Self::input_object`].
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum RamAuthority {
    /// A device-tree boot input.
    DTB,
    /// A UEFI `GetMemoryMap` snapshot.
    UEFI,
}

impl RamAuthority {
    /// The input-object id this authority corresponds to (for `SourceRecord`
    /// comparisons). Deliberately a method, not a conversion: it loses
    /// information on purpose.
    pub const fn input_object(self) -> InputObjectId {
        match self {
            Self::DTB => InputObjectId::DtbBootInput,
            Self::UEFI => InputObjectId::UefiMemoryMap,
        }
    }
}

impl InputObjectId {
    pub const fn tag(self) -> u8 {
        match self {
            Self::DtbBootInput => 0,
            Self::UefiMemoryMap => 1,
        }
    }

    pub const fn from_tag(tag: u8) -> Option<Self> {
        match tag {
            0 => Some(Self::DtbBootInput),
            1 => Some(Self::UefiMemoryMap),
            _ => None,
        }
    }
}

// Source records and the panorama ride on the caller's stack inside
// `DtbMapOwned`. The panorama's role: the deduplicated `/memory` view the
// UEFI static-reservation type cross-check uses to decide which reservation
// pages claim RAM at all.

/// Clip the part of `[start, start+len)` that falls inside the resident
/// firmware area (`[0, fw_end)`, a lower-bound semantic measured in PAs from
/// zero) into reserved, and return the rest as conventional. Returns
/// `(free_start, free_len)`; `None` = the whole span is firmware area (no free
/// remainder).
///
/// A pure function — the compile-time guards at the bottom of this module pin
/// down its single-character mutations. With `fw_end` parameterized, the riscv64
/// bootface leg and the U-Boot shim leg pass `KERN_PHYS_BASE`, and only the
/// aarch64 direct leg passes 0 = no clipping; the **aarch64 UEFI leg also
/// passes 0** — UEFI legs clip at classification time instead, not by fw_end).
const fn clip_reserved(start: u64, len: u64, fw_end: u64) -> Option<(u64, u64)> {
    if start >= fw_end {
        return Some((start, len));
    }
    let drop = fw_end - start;
    if drop >= len {
        return None; // the whole span sits below the firmware area
        // (including the exact len==drop case)
    }
    Some((fw_end, len - drop))
}

// Compile-time guards for the clipping arithmetic (`fw_end` is passed
// explicitly as 0x8020_0000 = the true value of the riscv leg's
// `KERN_PHYS_BASE`):
//   • a pure firmware span `[DRAM, FW_END)` → None
const _FW_PURE: () = assert!(clip_reserved(0x8000_0000, 0x20_0000, 0x8020_0000).is_none());
//   • a span entirely above the image → kept as is
const _FW_ABOVE: () = assert!(matches!(
    clip_reserved(0x8020_0000, 0x1000, 0x8020_0000),
    Some((0x8020_0000, 0x1000))
));
//   • a straddling span → clip off the firmware area, keep the rest
const _FW_CROSS: () = assert!(matches!(
    clip_reserved(0x8000_0000, 0x20_1000, 0x8020_0000),
    Some((0x8020_0000, 0x1000))
));

const PAGE_BYTES: u64 = 4096;

/// Page-rounded extent of a declared reservation, rounded outward: a page that
/// is only partly declared is not fully free.
/// The first address that does not fit a 64-bit physical address.
const PHYS_END: u128 = 1u128 << 64;

/// `address + size` in `u128`. Only a genuine overflow (`> 2^64`) is an error:
/// an end of exactly `2^64` is the well-formed top boundary and is representable
/// in a `SourceRange`. Whether a *projection* can deliver that end is checked
/// where the projection is built, not here.
fn physical_end(start: u64, len: u64) -> Result<u128, DtbMemMapError> {
    let end = (start as u128) + (len as u128);
    if end > PHYS_END {
        return Err(DtbMemMapError::RangeOverflow);
    }
    Ok(end)
}

/// Is the raw `reg` value a whole number of `(address, size)` tuples?
///
/// The `fdt` crate's `reg()` iterator stops quietly when the value ends in a
/// truncated tuple, so a tail after at least one complete tuple would be
/// invisible: no source record, no refusal, and a reservation that silently
/// protects fewer pages. Checking the byte length against the declared cell
/// width turns that shape into an explicit refusal.
fn reg_value_has_whole_tuples(value: &[u8], address_cells: usize, size_cells: usize) -> bool {
    let width = (address_cells + size_cells) * 4;
    width != 0 && value.len() % width == 0
}

fn declared_page_range(start: u64, len: u64) -> Result<(u64, u64), DtbMemMapError> {
    let range_end = physical_end(start, len)?;
    let start = start & !(PAGE_BYTES - 1);
    // range_end <= 2^64, so rounding outward can at most reach 2^64 exactly;
    // that is a projection-layer refusal, not an input error.
    let projected = (range_end + (PAGE_BYTES - 1) as u128) & !((PAGE_BYTES - 1) as u128);
    if projected >= PHYS_END {
        return Err(DtbMemMapError::UnsupportedPhysicalAddressEnd);
    }
    Ok((start, projected as u64))
}

fn push_span(
    table: &mut [MemoryRegion; DTB_MEMMAP_MAX],
    n: &mut usize,
    start: u64,
    len: u64,
    full: DtbMemMapError,
) -> Result<(), DtbMemMapError> {
    // `/memory` projects **inward** onto whole pages (the `FullPages` rule): the
    // receiver asserts 4 KiB alignment on both base and length, and a legal
    // unaligned `reg` (the firmware may hand out any byte range) would
    // otherwise panic the receiver at its pre-table check and be blamed on
    // the shim. C's `add_memmap` rounds the base up and the length down
    // *independently*, so on an unaligned range it can keep a page past the
    // declared end (`addr=0x1001,len=0x1000` → `[0x2000,0x3000)`); this
    // function uses `rounddown(addr+len)` as the end and drops the whole span
    // when nothing whole remains. [ARCH: Rust never hands an undeclared page
    // to the allocator]
    const PAGE: u64 = 4096;
    let Some(end) = start.checked_add(len) else {
        return Ok(());
    };
    let aligned_start = start.checked_add(PAGE - 1).map(|v| v & !(PAGE - 1)).unwrap_or(start);
    let aligned_end = end & !(PAGE - 1);
    if aligned_end <= aligned_start {
        // Less than one whole page of RAM: nothing allocatable.
        return Ok(());
    }
    let aligned_len = aligned_end - aligned_start;
    if *n >= DTB_MEMMAP_MAX {
        return Err(full);
    }
    table[*n] = MemoryRegion {
        base: PhysBytes(aligned_start),
        len: aligned_len as usize,
    };
    *n += 1;
    Ok(())
}

fn push_source(
    sources: &mut [SourceRecord; DTB_SOURCE_MAX],
    n: &mut usize,
    kind: SourceKind,
    origin: SourceOrigin,
    range: SourceRange,
) -> Result<(), DtbMemMapError> {
    if *n >= DTB_SOURCE_MAX {
        return Err(DtbMemMapError::TooManySourceRecords);
    }
    sources[*n] = SourceRecord {
        id: *n as u16,
        raw_type: 0,
        kind,
        origin,
        range,
        input_object: InputObjectId::DtbBootInput,
        address_domain: crate::memmap_source::AddressDomain::Physical,
        local_source: *n as u16,
        snapshot_id: 0,
        attribute: 0,
        virtual_start: 0,
    };
    *n += 1;
    Ok(())
}

/// Remove `[start, end)` from the conventional table. A span that straddles the
/// hole yields up to two pieces; a table that cannot hold them fails instead of
/// merging the hole back into RAM.
fn carve_free(
    table: &mut [MemoryRegion; DTB_MEMMAP_MAX],
    n: &mut usize,
    start: u64,
    end: u64,
) -> Result<(), DtbMemMapError> {
    let mut out = [MemoryRegion {
        base: PhysBytes(0),
        len: 0,
    }; DTB_MEMMAP_MAX];
    let mut out_n = 0usize;
    for &span in table[..*n].iter() {
        let span_start = span.base.0;
        let span_len = span.len as u64;
        let span_end = span_start + span_len;
        if span_end <= start || end <= span_start {
            push_span(
                &mut out,
                &mut out_n,
                span_start,
                span_len,
                DtbMemMapError::TooManyFreeRegions,
            )?;
        } else {
            if span_start < start {
                push_span(
                    &mut out,
                    &mut out_n,
                    span_start,
                    start - span_start,
                    DtbMemMapError::TooManyFreeRegions,
                )?;
            }
            if end < span_end {
                push_span(
                    &mut out,
                    &mut out_n,
                    end,
                    span_end - end,
                    DtbMemMapError::TooManyFreeRegions,
                )?;
            }
        }
    }
    *table = out;
    *n = out_n;
    Ok(())
}

/// Record one declaration after checking it against the earlier ones. The
/// device-tree spec forbids overlapping children, and overlap is not benign
/// here even when only one side reaches the reserved table: a `no-map`
/// declaration overlapped by a plain one would otherwise authorise access to
/// pages the other declaration forbids.
/// How one `/reserved-memory` declaration was qualified. `reusable` is its own
/// intent: it carries an owner/reclaim semantics that ordinary reservations do
/// not, so the two must not collapse into "same declaration" just because both
/// leave the PMM.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
enum ReservationIntent {
    Ordinary,
    Reusable,
    NoMap,
}

fn push_declared(
    declared: &mut [(u64, u64, ReservationIntent); DTB_MEMMAP_MAX],
    n: &mut usize,
    start: u64,
    end: u64,
    intent: ReservationIntent,
) -> Result<bool, DtbMemMapError> {
    for &(prev_start, prev_end, prev_intent) in declared[..*n].iter() {
        if start == prev_start && end == prev_end {
            if intent == prev_intent {
                // Same range, same intent: a duplicate declaration, not an
                // overlap. The projections already hold this range, so only
                // the record stays (identity is kept).
                return Ok(true);
            }
            // Same bytes under different intents cannot both be honoured:
            // ordinary vs `reusable` differs in lifecycle, ordinary vs
            // `no-map` differs in access, `reusable` vs `no-map` is the
            // specification's own mutual exclusion.
            return Err(DtbMemMapError::ConflictingReservationAttributes);
        }
        if start < prev_end && prev_start < end {
            return Err(DtbMemMapError::OverlappingReservedRanges);
        }
    }
    if *n >= DTB_MEMMAP_MAX {
        return Err(DtbMemMapError::TooManyReservedRegions);
    }
    declared[*n] = (start, end, intent);
    *n += 1;
    Ok(false)
}

/// DTB leg: parse `reg` of `/memory` and `/memory@<unit>` (the unit-address
/// variant), subtract the resident firmware area through [`clip_reserved`] and
/// every declared reservation (`/reserved-memory` children and the memory
/// reservation block), and produce the two tables. Lookup of `/memory` walks
/// the whole tree through `all_nodes` rather than `find_node` (upstream fdt
/// 0.1.5's `find_node` misses nodes in some firmware-rebuilt blobs —
/// demonstrated in practice, so both consuming bootfaces take the same detour);
/// `/reserved-memory` uses path lookup with a visibility cross-check, because
/// the same miss there would silently free reserved pages.
///
/// `firmware_reserve_end`: upper bound (PA) of the resident firmware area. The
/// riscv64 bootface leg and the U-Boot shim leg pass `KERN_PHYS_BASE` (OpenSBI
/// resides in `[DRAM_BASE, KERN_PHYS_BASE)` and the VM bitmap metadata memsets
/// that whole span — confirmed on real hardware, so clipping is functionally
/// required); the **aarch64 direct leg passes 0** (no firmware prefix to carve;
/// the aarch64 UEFI leg also passes 0 and clips at classification time).
pub struct DtbMemoryMap<'a> {
    fdt: &'a fdt::Fdt<'a>,
    firmware_reserve_end: u64,
}

impl<'a> DtbMemoryMap<'a> {
    pub fn new(fdt: &'a fdt::Fdt<'a>, firmware_reserve_end: u64) -> Self {
        Self {
            fdt,
            firmware_reserve_end,
        }
    }
}

impl DtbMemoryMap<'_> {
    /// The same collection, plus the unclipped per-declaration records the
    /// projections were built from. A `no-map` or MRB range outside `/memory`
    /// appears in neither table, so this is the only output that still carries
    /// those facts.
    /// The same collection plus the unclipped `/memory` panorama (exact
    /// duplicates folded). Consumers that reconcile DTB reservations against
    /// firmware tables use it to tell a RAM reservation from an out-of-RAM
    /// declaration.
    ///
    /// This is the only collection entry point: every consumer owns its
    /// tables on the stack, so "re-entry overwrites a live `'static` slice"
    /// cannot occur.
    /// `(#address-cells, #size-cells)` of the root node, with the DTSpec
    /// defaults when the property is absent.
    fn reg_cell_width(&self) -> Result<(usize, usize), DtbMemMapError> {
        let Some(root) = self.fdt.all_nodes().next() else {
            return Err(DtbMemMapError::UnsupportedMemoryReg);
        };
        Ok((
            root.property("#address-cells").and_then(|p| p.as_usize()).unwrap_or(2),
            root.property("#size-cells").and_then(|p| p.as_usize()).unwrap_or(1),
        ))
    }

    pub fn collect_owned(&self) -> Result<DtbMapOwned, DtbMemMapError> {
        let mut sources = [SourceRecord {
            id: 0,
            raw_type: 0,
            kind: SourceKind::Memory,
            origin: SourceOrigin::MemoryNode { node: 0, reg: 0 },
            range: SourceRange::new(0, 0),
            input_object: InputObjectId::DtbBootInput,
            address_domain: crate::memmap_source::AddressDomain::Physical,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
        }; DTB_SOURCE_MAX];
        let mut sources_n = 0usize;
        let mut free = [MemoryRegion {
            base: PhysBytes(0),
            len: 0,
        }; DTB_MEMMAP_MAX];
        let mut reserved = [MemoryRegion {
            base: PhysBytes(0),
            len: 0,
        }; DTB_MEMMAP_MAX];
        // The unclipped panorama: a declaration means something only where it
        // overlaps RAM, and its reserved entry must not extend past it (a
        // framebuffer-style reservation outside `/memory` claims no RAM).
        let mut memory = [MemoryRegion {
            base: PhysBytes(0),
            len: 0,
        }; DTB_MEMMAP_MAX];
        // Declarations in raw page coordinates with their `no-map` intent,
        // kept for the duplicate/overlap decision (the reserved table holds
        // just the reachable subset).
        let mut declared = [(0u64, 0u64, ReservationIntent::Ordinary); DTB_MEMMAP_MAX];
        let mut free_n = 0usize;
        let mut reserved_n = 0usize;
        let mut memory_n = 0usize;
        let mut declared_n = 0usize;

        // 1. The `/memory` panorama, with the firmware-resident prefix moved to
        //    the reserved table: those pages are reachable from the first
        //    instruction and are never reallocated.
        let mut memory_node_ordinal: u16 = 0;
        for node in self.fdt.all_nodes() {
            // `/memory` or its unit-address variant (`/memory@` + a hex address).
            if node.name.split('@').next() != Some("memory") {
                continue;
            }
            let node_ordinal = memory_node_ordinal;
            memory_node_ordinal = memory_node_ordinal.wrapping_add(1);
            // Missing `status` means "okay"; anything else describes memory
            // the node itself says is not usable, so it cannot be RAM.
            let status_ok = match node.property("status") {
                None => true,
                Some(p) => p.value.split(|&b| b == 0).next() == Some(&b"okay"[..]),
            };
            if !status_ok {
                return Err(DtbMemMapError::UnsupportedMemoryNodeStatus);
            }
            // The kernel cannot remove memory, so removable ranges must not
            // become ordinary allocations that later vanish.
            if node.property("hotpluggable").is_some() {
                return Err(DtbMemMapError::HotpluggableMemoryUnsupported);
            }
            // The `fdt` crate's `reg()` stops quietly at a truncated trailing
            // tuple, so a tail after a complete tuple would contribute no
            // source record and no refusal. Check the raw length first.
            if let Some(prop) = node.property("reg") {
                let cells = self.reg_cell_width()?;
                if !reg_value_has_whole_tuples(prop.value, cells.0, cells.1) {
                    return Err(DtbMemMapError::UnsupportedMemoryReg);
                }
            }
            let regs = match node.reg() {
                Some(regs) => regs,
                // A `reg` property that exists but cannot be read at this
                // node's cell counts is a malformed extent, not an absent one.
                None if node.property("reg").is_some() => {
                    return Err(DtbMemMapError::UnsupportedMemoryReg);
                }
                None => continue,
            };
            let mut reg_tuples = 0usize;
            for (reg_index, region) in regs.enumerate() {
                reg_tuples += 1;
                let start = region.starting_address as u64;
                let len = match region.size {
                    Some(s) if s != 0 => s as u64,
                    // `None` = the size word is missing at the declared cell
                    // width (truncated property or `#size-cells = 0`); a zero
                    // size states no extent. Either would drop real RAM.
                    _ => return Err(DtbMemMapError::UnsupportedMemoryReg),
                };
                let end = physical_end(start, len)?;
                let record_range = SourceRange::new(start, end);
                let Some(end) = record_range.projectable_end() else {
                    // Well-formed input, but the page-projection arithmetic is
                    // still u64: the top page is refused here, not at input.
                    return Err(DtbMemMapError::UnsupportedPhysicalAddressEnd);
                };
                let memory_id = sources_n as u16;
                // Overlapping RAM claims are a firmware input anomaly: a
                // partial overlap would put a page in the panorama twice and
                // let the PMM hand it out twice, so it is refused. An exact
                // duplicate is a repeated claim of the same bytes — it keeps
                // its record but projects only once.
                let mut duplicate = false;
                for &span in memory[..memory_n].iter() {
                    let prev_start = span.base.0;
                    let prev_end = prev_start + span.len as u64;
                    if start < prev_end && prev_start < end {
                        if start == prev_start && end == prev_end {
                            duplicate = true;
                            break;
                        }
                        return Err(DtbMemMapError::OverlappingMemoryRanges);
                    }
                }
                push_source(
                    &mut sources,
                    &mut sources_n,
                    SourceKind::Memory,
                    SourceOrigin::MemoryNode {
                        node: node_ordinal,
                        reg: reg_index as u16,
                    },
                    record_range,
                )?;
                if duplicate {
                    continue;
                }
                push_span(
                    &mut memory,
                    &mut memory_n,
                    start,
                    len,
                    DtbMemMapError::TooManyFreeRegions,
                )?;
                if let Some((free_start, free_len)) =
                    clip_reserved(start, len, self.firmware_reserve_end)
                {
                    push_span(
                        &mut free,
                        &mut free_n,
                        free_start,
                        free_len,
                        DtbMemMapError::TooManyFreeRegions,
                    )?;
                }
                if start < self.firmware_reserve_end {
                    let prefix_len = (self.firmware_reserve_end - start).min(len);
                    push_span(
                        &mut reserved,
                        &mut reserved_n,
                        start,
                        prefix_len,
                        DtbMemMapError::TooManyReservedRegions,
                    )?;
                    push_source(
                        &mut sources,
                        &mut sources_n,
                        SourceKind::FirmwarePrefix,
                        SourceOrigin::FirmwarePrefix {
                            memory_id,
                            cut: self.firmware_reserve_end,
                        },
                        SourceRange::new(start, start as u128 + prefix_len as u128),
                    )?;
                }
            }
            // A `reg` property that exists but yields no readable tuple at
            // this node's cell width is malformed, not absent.
            if reg_tuples == 0 && node.property("reg").is_some() {
                return Err(DtbMemMapError::UnsupportedMemoryReg);
            }
        }
        // 2. The device-tree memory reservation block: regions no client may
        //    access at all, so they leave the conventional table and enter
        //    neither (the reserved table means "reachable, never reallocated").
        let mut mrb = [(0u64, 0u64); DTB_MRB_MAX];
        let mut mrb_n = 0usize;
        for (entry_index, entry) in self.fdt.memory_reservations().enumerate() {
            if entry.size() == 0 {
                return Err(DtbMemMapError::ZeroLengthMemoryReservation);
            }
            let (start, end) = declared_page_range(entry.address() as u64, entry.size() as u64)?;
            push_source(
                &mut sources,
                &mut sources_n,
                SourceKind::MrbEntry,
                SourceOrigin::MrbEntry(entry_index as u16),
                SourceRange::new(
                    entry.address() as u64,
                    physical_end(entry.address() as u64, entry.size() as u64)?,
                ),
            )?;
            if mrb_n >= DTB_MRB_MAX {
                return Err(DtbMemMapError::TooManyMemoryReservations);
            }
            for &(prev_start, prev_end) in mrb[..mrb_n].iter() {
                if start < prev_end && prev_start < end {
                    return Err(DtbMemMapError::OverlappingMemoryReservations);
                }
            }
            mrb[mrb_n] = (start, end);
            mrb_n += 1;
            carve_free(&mut free, &mut free_n, start, end)?;
        }

        // 3. `/reserved-memory`: declared reservations are not allocatable.
        //    Without `no-map` they stay reachable through the Direct Map and
        //    join the reserved table; with `no-map` they leave both tables.
        if let Some(node) = self.lookup_reserved_memory() {
            // `reg()` silently assumes default cell counts when the node does
            // not state them; a reservation whose shape we did not read is not
            // a reservation we can honour. The specification also recommends
            // the same cell counts as the root, and this collector relies on
            // that (child `reg` is read as physical as written).
            let Some(root) = self.fdt.all_nodes().next() else {
                return Err(DtbMemMapError::UnsupportedReservedDeclaration);
            };
            let root_cells = (
                root.property("#address-cells").and_then(|p| p.as_usize()),
                root.property("#size-cells").and_then(|p| p.as_usize()),
            );
            let node_cells = (
                node.property("#address-cells").and_then(|p| p.as_usize()),
                node.property("#size-cells").and_then(|p| p.as_usize()),
            );
            if node_cells.0.is_none()
                || node_cells.1.is_none()
                || root_cells.0.is_none()
                || root_cells.1.is_none()
            {
                return Err(DtbMemMapError::MissingReservedMemoryCells);
            }
            if node_cells != root_cells {
                // *Should* match in DTSpec; equality is this collector's
                // supported subset, not a format error.
                return Err(DtbMemMapError::MismatchedReservedMemoryCells);
            }
            // DTSpec requires `ranges`; it *should* be empty. A missing
            // property is malformed, a non-empty one is well-formed input this
            // collector cannot translate yet — two different failures.
            let Some(ranges) = node.property("ranges") else {
                return Err(DtbMemMapError::MissingReservedMemoryRanges);
            };
            if !ranges.value.is_empty() {
                return Err(DtbMemMapError::UnsupportedReservedMemoryRanges);
            }
            for (child_index, child) in node.children().enumerate() {
                if child.property("reg").is_none() {
                    // A child with `size` but no `reg` asks for a dynamic
                    // placement; a child with neither states no extent at all.
                    if child.property("size").is_some() {
                        return Err(DtbMemMapError::UnsupportedDynamicReservation);
                    }
                    return Err(DtbMemMapError::UnsupportedReservedDeclaration);
                }
                // The same truncated-tail check as `/memory`: a child `reg`
                // that ends mid-tuple would otherwise protect fewer pages
                // than it declares, with no record and no refusal.
                if let Some(prop) = child.property("reg") {
                    let (ac, sc) = (root_cells.0.unwrap_or(2), root_cells.1.unwrap_or(1));
                    if !reg_value_has_whole_tuples(prop.value, ac, sc) {
                        return Err(DtbMemMapError::UnsupportedReservedDeclaration);
                    }
                }
                // `reg` wins when both are present: the region is statically
                // specified, so `size` (and `alignment` / `alloc-ranges`) are
                // dynamic-only hints this collector ignores on purpose.
                let Some(regs) = child.reg() else {
                    return Err(DtbMemMapError::UnsupportedReservedDeclaration);
                };
                // Both markers are defined as empty properties. Presence with a
                // value is a malformed encoding, and guessing at the intent
                // would silently change whether the range may be mapped.
                let marker = |name: &str| -> Result<bool, DtbMemMapError> {
                    match child.property(name) {
                        None => Ok(false),
                        Some(p) if p.value.is_empty() => Ok(true),
                        Some(_) => Err(DtbMemMapError::NonEmptyReservationAttribute),
                    }
                };
                let no_map = marker("no-map")?;
                let reusable = marker("reusable")?;
                if no_map && reusable {
                    return Err(DtbMemMapError::ConflictingReservationAttributes);
                }
                let mut child_tuples = 0usize;
                for (reg_index, region) in regs.enumerate() {
                    child_tuples += 1;
                    let len = match region.size {
                        Some(s) if s != 0 => s as u64,
                        // An extent this collector cannot read is exactly the
                        // shape that would be skipped into freedom.
                        _ => return Err(DtbMemMapError::UnsupportedReservedDeclaration),
                    };
                    let (start, end) = declared_page_range(region.starting_address as u64, len)?;
                    let intent = if no_map {
                        ReservationIntent::NoMap
                    } else if reusable {
                        ReservationIntent::Reusable
                    } else {
                        ReservationIntent::Ordinary
                    };
                    // `no-map` and an MRB entry agree (both forbid access), but
                    // an ordinary or reusable reservation promises the same
                    // pages stay reachable. Page-rounded, matching the UEFI
                    // side's conservative same-page rule.
                    if intent != ReservationIntent::NoMap
                        && mrb[..mrb_n].iter().any(|&(s, e)| start < e && s < end)
                    {
                        return Err(DtbMemMapError::MrbConflictingReservation);
                    }
                    push_source(
                        &mut sources,
                        &mut sources_n,
                        if no_map {
                            SourceKind::ReservedNoMap
                        } else if reusable {
                            SourceKind::ReservedReusable
                        } else {
                            SourceKind::ReservedOrdinary
                        },
                        SourceOrigin::ReservedMemoryChild {
                            node: child_index as u16,
                            reg: reg_index as u16,
                        },
                        SourceRange::new(
                            region.starting_address as u64,
                            physical_end(region.starting_address as u64, len)?,
                        ),
                    )?;
                    if push_declared(&mut declared, &mut declared_n, start, end, intent)? {
                        // Exact duplicate: the projection already covers it,
                        // the record above keeps the second source identity.
                        continue;
                    }
                    for &span in memory[..memory_n].iter() {
                        let span_start = span.base.0;
                        let span_end = span_start + span.len as u64;
                        let clip_start = start.max(span_start);
                        let clip_end = end.min(span_end);
                        if clip_start >= clip_end {
                            continue;
                        }
                        carve_free(&mut free, &mut free_n, clip_start, clip_end)?;
                        if no_map {
                            continue;
                        }
                        // The firmware prefix is already in the reserved table;
                        // only the part above it is new. Every caller passes a
                        // page-aligned firmware end, so the clamp keeps
                        // alignment.
                        let clip_start = clip_start.max(self.firmware_reserve_end);
                        if clip_start < clip_end {
                            push_span(
                                &mut reserved,
                                &mut reserved_n,
                                clip_start,
                                clip_end - clip_start,
                                DtbMemMapError::TooManyReservedRegions,
                            )?;
                        }
                    }
                }
                // A child whose `reg` yields no tuple is a malformed extent:
                // skipping it would free the pages it was meant to protect.
                if child_tuples == 0 {
                    return Err(DtbMemMapError::UnsupportedReservedDeclaration);
                }
            }
        }

        // The DT spec does not guarantee `/memory` entries appear in
        // ascending base order, but the validation entry points require the
        // free/reserved tables to be sorted. Sort both before returning so
        // a legal but unordered device tree doesn't fail at kmain with a
        // message indistinguishable from firmware corruption.
        let free_slice = &mut free[..free_n];
        free_slice.sort_by_key(|r| r.base.0);
        let reserved_slice = &mut reserved[..reserved_n];
        reserved_slice.sort_by_key(|r| r.base.0);

        Ok(DtbMapOwned {
            free,
            free_len: free_n,
            reserved,
            reserved_len: reserved_n,
            sources,
            sources_len: sources_n,
            panorama: memory,
            panorama_len: memory_n,
        })
    }

    /// `/reserved-memory`, found by name rather than by the fixed path.
    ///
    /// The path lookup is known to miss nodes in some firmware-rebuilt blobs,
    /// and a unit-address node (`reserved-memory@…`) is legal DT. Reading a
    /// present reservation node as absent would hand its pages to the
    /// allocator, so the scan is by base name over the whole tree: the first
    /// match wins, and "no node at all" is the only absent case.
    fn lookup_reserved_memory(&self) -> Option<fdt::node::FdtNode<'_, '_>> {
        self.fdt
            .all_nodes()
            .find(|n| n.name.split('@').next() == Some("reserved-memory"))
    }
}

/// Out-of-bounds gate for the aarch64 UEFI chain's DTB descriptor source (a
/// pure function, host-testable): every conventional span of the firmware
/// `GetMemoryMap` snapshot must be fully covered by the DTB `/memory` panorama
/// (produced by `DtbMemoryMap` with `firmware_reserve_end=0` = no clipping).
/// Out of bounds = the firmware snapshot contradicts platform truth (missing
/// accounting for self-occupied areas, or firmware lying); the caller then
/// fails fast (while the shim can still print). Returns `Err(base, len)` of the
/// offending span.
///
/// The v1 semantics are gate plus source printing, not source replacement — the
/// DTB `/memory` is the DRAM panorama (including the LOADER_DATA pages the shim
/// occupies itself), so using it directly as the conventional source would hand
/// those self-occupied pages to the kernel PMM (the self-allocation accounting
/// risk already on record); replacing the source awaits a separate accounting
/// decision.
pub fn dtb_covers_conventional(
    dtb_free: &[MemoryRegion],
    conventional: &[MemoryRegion],
) -> Result<(), (u64, usize)> {
    // The firmware is free to describe RAM as several adjacent `/memory`
    // nodes; a conventional span may be covered by the *union* of them, not
    // necessarily by one node. `no_std` + no heap here, so walk the spans
    // from `r_start` to `r_end` greedily: repeatedly take the reachable DTB
    // span that extends furthest, and fail if none starts at or before the
    // current point.
    for r in conventional {
        let r_start = r.base.0;
        let r_end = r
            .base
            .0
            .checked_add(r.len as u64)
            .expect("memmap_source: memory region span overflows u64");
        let mut cursor = r_start;
        'cover: while cursor < r_end {
            let mut best = cursor;
            for d in dtb_free {
                let d_start = d.base.0;
                let d_end = d_start
                    .checked_add(d.len as u64)
                    .expect("memmap_source: DTB region span overflows u64");
                if d_start <= cursor && d_end > best {
                    best = d_end;
                }
            }
            if best == cursor {
                break 'cover;
            }
            cursor = best;
        }
        if cursor < r_end {
            return Err((r.base.0, r.len));
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use alloc::{format, vec, vec::Vec};

    #[test]
    fn push_span_keeps_ram_above_4g() {
        let mut table = [MemoryRegion { base: PhysBytes(0), len: 0 }; DTB_MEMMAP_MAX];
        let mut n = 0usize;
        push_span(
            &mut table,
            &mut n,
            0x1_0000_0000,
            0x1_0000,
            DtbMemMapError::TooManyFreeRegions,
        )
        .expect("RAM above 4 GiB must remain allocatable");
        assert_eq!(n, 1);
        assert_eq!(table[0].base, PhysBytes(0x1_0000_0000));
        assert_eq!(table[0].len, 0x1_0000);
    }

    /// One `/reserved-memory` child, as the fixture writes it.
    struct ReservedRow {
        base: u64,
        size: u64,
        no_map: bool,
        reusable: bool,
    }

    /// Hand-build a minimal FDT blob in canonical form: header(40) + memrsv
    /// + structure block + strings. The root node carries
    /// `#address-cells=2`/`#size-cells=2`, and each `/memory` child node (with
    /// or without the unit-address variant) hangs a 128-bit `reg`.
    fn build_fdt(memory_regs: &[(u64, u64)], unit_address: bool) -> Vec<u8> {
        build_fdt_ex(memory_regs, unit_address, &[], &[], 2)
    }

    /// The same blob, plus a `/reserved-memory` node (one child per row, all
    /// under `reserved_cells` address/size cells) and the given memory
    /// reservation block entries.
    /// A DTB whose `/reserved-memory` node carries an arbitrary name, for the
    /// "visible but unreachable through the fixed path" case.
    fn build_fdt_reserved_node(reserved_node: &[u8]) -> Vec<u8> {
        build_fdt_named(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            true,
            4,
            None,
            &[],
            reserved_node,
        )
    }

    fn build_fdt_ex(
        memory_regs: &[(u64, u64)],
        unit_address: bool,
        reserved: &[ReservedRow],
        memrsv: &[(u64, u64)],
        reserved_cells: u32,
    ) -> Vec<u8> {
        build_fdt_full(
            memory_regs,
            unit_address,
            reserved,
            memrsv,
            reserved_cells,
            &[],
            &[],
            0,
            false,
        )
    }

    /// The same blob with an explicit `ranges` value on `/reserved-memory`.
    fn build_fdt_full(
        memory_regs: &[(u64, u64)],
        unit_address: bool,
        reserved: &[ReservedRow],
        memrsv: &[(u64, u64)],
        reserved_cells: u32,
        ranges: &[u8],
        marker_value: &[u8],
        memory_status: u8,
        hotplug: bool,
    ) -> Vec<u8> {
        build_fdt_full_opts(
            memory_regs,
            unit_address,
            reserved,
            memrsv,
            Some(reserved_cells),
            Some(ranges),
            marker_value,
            memory_status,
            hotplug,
            true,
            4,
            None,
            &[],
        )
    }

    /// The same builder with optional `/reserved-memory` cells and `ranges`,
    /// so a test can omit either property entirely. `emit_reg` and `extra`
    /// shape the child itself: `ReservedRow` cannot express a `size`-only
    /// dynamic request, nor `reg` together with `size`.
    fn build_fdt_full_opts(
        memory_regs: &[(u64, u64)],
        unit_address: bool,
        reserved: &[ReservedRow],
        memrsv: &[(u64, u64)],
        reserved_cells: Option<u32>,
        ranges: Option<&[u8]>,
        marker_value: &[u8],
        memory_status: u8,
        hotplug: bool,
        emit_reg: bool,
        memory_reg_words: usize,
        reserved_reg_words: Option<usize>,
        extra: &[(&str, &[u8])],
    ) -> Vec<u8> {
        build_fdt_named(
            memory_regs, unit_address, reserved, memrsv, reserved_cells, ranges,
            marker_value, memory_status, hotplug, emit_reg, memory_reg_words,
            reserved_reg_words, extra, b"reserved-memory\0",
        )
    }

    #[allow(clippy::too_many_arguments)]
    fn build_fdt_named(
        memory_regs: &[(u64, u64)],
        unit_address: bool,
        reserved: &[ReservedRow],
        memrsv: &[(u64, u64)],
        reserved_cells: Option<u32>,
        ranges: Option<&[u8]>,
        marker_value: &[u8],
        memory_status: u8,
        hotplug: bool,
        emit_reg: bool,
        memory_reg_words: usize,
        reserved_reg_words: Option<usize>,
        extra: &[(&str, &[u8])],
        reserved_node: &[u8],
    ) -> Vec<u8> {
        let mut strings: Vec<u8> = Vec::new();
        strings.extend_from_slice(b"#address-cells\0");
        strings.extend_from_slice(b"#size-cells\0");
        let nameoff_cells = 0usize;
        let nameoff_size = 15usize; // "#address-cells\0" is exactly 15 bytes
        strings.extend_from_slice(b"reg\0");
        let nameoff_reg = 27usize; // 15 + 12 ("#size-cells\0" is exactly 12 bytes)
        strings.extend_from_slice(b"no-map\0");
        let nameoff_no_map = 31usize; // 27 + 4 ("reg\0" is exactly 4 bytes)
        strings.extend_from_slice(b"ranges\0");
        let nameoff_ranges = 38usize; // 31 + 7 ("no-map\0" is exactly 7 bytes)
        strings.extend_from_slice(b"reusable\0");
        let nameoff_reusable = 45usize; // 38 + 7 ("ranges\0" is exactly 7 bytes)
        strings.extend_from_slice(b"status\0");
        let nameoff_status = 54usize; // 45 + 9 ("reusable\0" is exactly 9 bytes)
        strings.extend_from_slice(b"hotpluggable\0");
        let nameoff_hotplug = 61usize; // 54 + 7 ("status\0" is exactly 7 bytes)
        // Test-only shapes (`size`, `alignment`) are not part of the fixed
        // table, so their names are appended and referenced by offset.
        let mut extra_offsets: Vec<u32> = Vec::with_capacity(extra.len());
        for (name, _) in extra {
            extra_offsets.push(strings.len() as u32);
            strings.extend_from_slice(name.as_bytes());
            strings.push(0);
        }
        let mut struct_blk: Vec<u8> = Vec::new();
        let push_u32 = |out: &mut Vec<u8>, v: u32| out.extend_from_slice(&v.to_be_bytes());
        let push_prop = |out: &mut Vec<u8>, nameoff: u32, val: &[u8]| {
            push_u32(out, 3); // FDT_PROP
            push_u32(out, val.len() as u32);
            push_u32(out, nameoff as u32);
            out.extend_from_slice(val);
            while out.len() % 4 != 0 {
                out.push(0);
            }
        };
        push_u32(&mut struct_blk, 1); // FDT_BEGIN_NODE (root, empty name)
        struct_blk.push(0);
        while struct_blk.len() % 4 != 0 {
            struct_blk.push(0);
        }
        push_prop(&mut struct_blk, nameoff_cells as u32, &2u32.to_be_bytes());
        push_prop(&mut struct_blk, nameoff_size as u32, &2u32.to_be_bytes());
        for (base, size) in memory_regs {
            push_u32(&mut struct_blk, 1); // FDT_BEGIN_NODE
            let name: &str = if unit_address {
                &format!("memory@{base:x}\u{0}")
            } else {
                "memory\u{0}"
            };
            struct_blk.extend_from_slice(name.as_bytes());
            while struct_blk.len() % 4 != 0 {
                struct_blk.push(0);
            }
            // The root declares cells 2/2, so reg is a full 128-bit pair
            // [hi(base), lo(base), hi(size), lo(size)]; for values below 2^32 the
            // high words are zero, matching the 2/2 cell encoding. A 1/1
            // encoding would be truncated under 2/2 semantics (size=None) and
            // the region silently skipped.
            let mut reg: Vec<u8> = Vec::new();
            for extra in 0..memory_reg_words.div_ceil(4) {
                let b = base + (extra as u64) * 0x10_0000;
                reg.extend_from_slice(&((b >> 32) as u32).to_be_bytes());
                reg.extend_from_slice(&(b as u32).to_be_bytes());
                reg.extend_from_slice(&((*size >> 32) as u32).to_be_bytes());
                reg.extend_from_slice(&(*size as u32).to_be_bytes());
            }
            // Truncated shapes are a test-only input: the collector must
            // refuse them instead of skipping the tuple.
            reg.truncate(memory_reg_words * 4);
            push_prop(&mut struct_blk, nameoff_reg as u32, &reg);
            let status: &[u8] = match memory_status {
                0 => b"",
                1 => b"disabled\0",
                _ => b"reserved\0",
            };
            if !status.is_empty() {
                push_prop(&mut struct_blk, nameoff_status as u32, status);
            }
            if hotplug {
                push_prop(&mut struct_blk, nameoff_hotplug as u32, &[]);
            }
            push_u32(&mut struct_blk, 2); // FDT_END_NODE
        }
        if !reserved.is_empty() {
            push_u32(&mut struct_blk, 1); // FDT_BEGIN_NODE
            struct_blk.extend_from_slice(reserved_node);
            while struct_blk.len() % 4 != 0 {
                struct_blk.push(0);
            }
            if let Some(cells) = reserved_cells {
                push_prop(&mut struct_blk, nameoff_cells as u32, &cells.to_be_bytes());
                push_prop(&mut struct_blk, nameoff_size as u32, &cells.to_be_bytes());
            }
            if let Some(ranges) = ranges {
                push_prop(&mut struct_blk, nameoff_ranges as u32, ranges);
            }
            let cells_for_reg = reserved_cells.unwrap_or(2);
            let encode_cells = |out: &mut Vec<u8>, value: u64, cells: u32| {
                for i in (0..cells).rev() {
                    let word = match i {
                        0 => value as u32,
                        1 => (value >> 32) as u32,
                        _ => 0,
                    };
                    out.extend_from_slice(&word.to_be_bytes());
                }
            };
            for row in reserved {
                push_u32(&mut struct_blk, 1); // FDT_BEGIN_NODE
                struct_blk.extend_from_slice(format!("region@{:x}\u{0}", row.base).as_bytes());
                while struct_blk.len() % 4 != 0 {
                    struct_blk.push(0);
                }
                if emit_reg {
                    let mut reg: Vec<u8> = Vec::new();
                    let words = reserved_reg_words.unwrap_or(cells_for_reg as usize * 2);
                    let tuple = cells_for_reg as usize * 2;
                    for extra in 0..words.div_ceil(tuple) {
                        encode_cells(&mut reg, row.base + (extra as u64) * 0x10_0000, cells_for_reg);
                        encode_cells(&mut reg, row.size, cells_for_reg);
                    }
                    reg.truncate(words * 4);
                    push_prop(&mut struct_blk, nameoff_reg as u32, &reg);
                }
                if row.no_map {
                    push_prop(&mut struct_blk, nameoff_no_map as u32, marker_value);
                }
                if row.reusable {
                    push_prop(&mut struct_blk, nameoff_reusable as u32, marker_value);
                }
                for (index, (_, value)) in extra.iter().enumerate() {
                    push_prop(&mut struct_blk, extra_offsets[index], value);
                }
                push_u32(&mut struct_blk, 2); // FDT_END_NODE
            }
            push_u32(&mut struct_blk, 2); // FDT_END_NODE
        }
        push_u32(&mut struct_blk, 2); // FDT_END_NODE (root)
        push_u32(&mut struct_blk, 9); // FDT_END

        let struct_off = 40u32 + 16u32 * (memrsv.len() as u32 + 1);
        let strings_off = struct_off + struct_blk.len() as u32;
        let mut out: Vec<u8> = Vec::new();
        let push = |out: &mut Vec<u8>, v: u32| out.extend_from_slice(&v.to_be_bytes());
        push(&mut out, 0xd00d_feed); // magic
        push(&mut out, 0); // totalsize (patched in later)
        push(&mut out, struct_off);
        push(&mut out, strings_off);
        push(&mut out, 40); // off_memrsv
        push(&mut out, 17); // version
        push(&mut out, 16); // last_comp_version
        push(&mut out, 0); // boot_cpuid
        push(&mut out, strings.len() as u32); // size_strings
        push(&mut out, struct_blk.len() as u32); // size_struct
        for (base, size) in memrsv {
            push(&mut out, (*base >> 32) as u32);
            push(&mut out, *base as u32);
            push(&mut out, (*size >> 32) as u32);
            push(&mut out, *size as u32);
        }
        out.extend_from_slice(&[0u8; 16]); // memrsv terminator
        out.extend_from_slice(&struct_blk);
        out.extend_from_slice(&strings);
        while out.len() % 4 != 0 {
            out.push(0);
        }
        let total = out.len() as u32;
        out[4..8].copy_from_slice(&total.to_be_bytes());
        out
    }

    #[test]
    fn dtb_single_memory_region_fw_end_zero() {
        let blob = build_fdt(&[(0x8000_0000, 0x4000_0000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("canonical stub must parse");
        let owned1 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("test map fits DTB_MEMMAP_MAX");
        let (conv, res) = (owned1.free(), owned1.reserved());
        assert_eq!(conv.len(), 1);
        assert_eq!(conv[0].base.0, 0x8000_0000);
        assert_eq!(conv[0].len, 0x4000_0000 as usize);
        assert!(res.is_empty(), "fw_end=0 produces no reserved span");
    }

    #[test]
    fn dtb_more_than_capacity_is_rejected_not_truncated() {
        // One span past the capacity: the collector must refuse the map rather
        // than hand back a table that silently lacks a real RAM range.
        let mut regions = [(0u64, 0u64); DTB_MEMMAP_MAX + 1];
        for (i, region) in regions.iter_mut().enumerate() {
            *region = (0x8000_0000 + i as u64 * 0x2000, 0x1000);
        }
        let blob = build_fdt(&regions, false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::TooManyFreeRegions)
        ));
    }

    #[test]
    fn dtb_declared_reservation_is_never_conventional() {
        // A plain declaration (no `no-map`) is carved out of the free table
        // and stays reachable through the reserved table.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned2 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res) = (owned2.free(), owned2.reserved());
        assert_eq!(conv.len(), 2, "the hole splits the span in two");
        assert_eq!((conv[0].base.0, conv[0].len), (0x8000_0000, 0x4000));
        assert_eq!((conv[1].base.0, conv[1].len), (0x8000_5000, 0xb000));
        assert_eq!(res.len(), 1);
        assert_eq!((res[0].base.0, res[0].len), (0x8000_4000, 0x1000));
    }

    #[test]
    fn dtb_no_map_reservation_leaves_both_tables() {
        // `no-map` forbids access itself, so the pages are neither allocatable
        // nor reachable through the reserved (direct-mapped) table.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned3 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res) = (owned3.free(), owned3.reserved());
        assert_eq!(conv.len(), 2);
        assert!(res.is_empty(), "no-map ranges stay out of both tables");
    }

    #[test]
    fn collect_owned_is_repeatable_for_the_same_input() {
        // Two owned collections over the same blob must produce the same
        // projection: each boot face takes one owned snapshot per consumer.
        let blob = build_fdt(&[(0x8000_0000, 0x4000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned4 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (first_free, first_reserved) = (owned4.free(), owned4.reserved());
        assert_eq!(first_free.len(), 1);

        let owned = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        assert_eq!(owned.free().len(), first_free.len());
        assert_eq!(owned.reserved().len(), first_reserved.len());
        assert_eq!(
            (owned.free()[0].base.0, owned.free()[0].len),
            (first_free[0].base.0, first_free[0].len)
        );
        // The first snapshot keeps its own values (no shared buffer).
        assert_eq!((first_free[0].base.0, first_free[0].len), (0x8000_0000, 0x4000));
        // The owned form also carries the unclipped panorama, so the
        // EBS-side cross-check needs no `'static` collection.
        assert_eq!(owned.panorama().len(), 1);
        assert_eq!(
            (owned.panorama()[0].base.0, owned.panorama()[0].len),
            (0x8000_0000, 0x4000)
        );
    }

    /// A second owned collection on the same boot face must succeed: UEFI's
    /// standard EBS retry runs `resv_claims::capture` once per attempt, so the
    /// collector has to be re-entrant. Owned collections keep all state on the
    /// caller's stack; this test also checks the source-table length.
    #[test]
    fn second_owned_collection_also_preserves_the_source_table() {
        let blob = build_fdt(&[(0x8000_0000, 0x4000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");

        let first = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("attempt 1 must collect");
        let second = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("attempt 2 must collect (UEFI EBS retry shape)");

        assert_eq!(first.sources().len(), second.sources().len());
        assert_eq!(first.panorama().len(), second.panorama().len());
        assert_eq!(
            (first.panorama()[0].base.0, first.panorama()[0].len),
            (second.panorama()[0].base.0, second.panorama()[0].len)
        );
    }

    #[test]
    fn dtb_no_map_reservation_keeps_a_source_record() {
        // The range leaves both projection tables, so the record is the only
        // output that still says where it was and that it was `no-map`.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned14 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (_, _, sources) = (owned14.free(), owned14.reserved(), owned14.sources());
        let record = sources
            .iter()
            .find(|r| r.kind == SourceKind::ReservedNoMap)
            .expect("no-map declaration keeps its record");
        assert_eq!(
            (record.range.start, record.range.end_exclusive),
            (0x8000_4000, 0x8000_5000)
        );
        assert_eq!(
            record.origin,
            SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 }
        );
    }

    #[test]
    fn dtb_memory_reservation_record_keeps_the_raw_range() {
        // An unaligned MRB entry rounds outward for the projections but the
        // record has to keep the bytes the firmware actually reserved.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[(0x8000_1000, 0x800)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned15 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (_, _, sources) = (owned15.free(), owned15.reserved(), owned15.sources());
        let record = sources
            .iter()
            .find(|r| r.kind == SourceKind::MrbEntry)
            .expect("MRB entry keeps its record");
        assert_eq!(
            (record.range.start, record.range.end_exclusive),
            (0x8000_1000, 0x8000_1800)
        );
        assert_eq!(record.origin, SourceOrigin::MrbEntry(0));
    }

    #[test]
    fn dtb_reservation_outside_memory_keeps_its_record() {
        // A framebuffer-style reservation outside `/memory` claims no RAM, so
        // both tables stay untouched — but the declaration itself must not
        // vanish from the input record.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x9000_0000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned16 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res, sources) = (owned16.free(), owned16.reserved(), owned16.sources());
        assert_eq!(conv.len(), 1);
        assert!(res.is_empty());
        let record = sources
            .iter()
            .find(|r| r.kind == SourceKind::ReservedNoMap)
            .expect("out-of-RAM declaration keeps its record");
        assert_eq!(
            (record.range.start, record.range.end_exclusive),
            (0x9000_0000, 0x9000_1000)
        );
    }

    #[test]
    fn dtb_source_records_cover_every_projected_span() {
        // Consistency between the record layer and the projections: each
        // reserved span starts inside its explaining record, and each
        // conventional span starts inside some `/memory` record.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_8000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned17 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res, sources) = (owned17.free(), owned17.reserved(), owned17.sources());
        assert_eq!(
            sources.len(),
            3,
            "one /memory span + one MRB entry + one reservation"
        );
        let covered = |start: u64| {
            sources.iter().any(|r| {
                let first = (r.range.start & !0xfff) as u128;
                let end = (r.range.end_exclusive + 0xfff) & !0xfffu128;
                first <= start as u128 && (start as u128) < end
            })
        };
        for span in conv.iter().chain(res.iter()) {
            assert!(
                covered(span.base.0),
                "span at {:#x} has no source record",
                span.base.0
            );
        }
    }

    #[test]
    fn dtb_projection_and_source_records_agree() {
        // The projection tables must not drift from the record view that
        // describes them.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_8000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned5 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv_a, res_a) = (owned5.free(), owned5.reserved());
        let conv_a: Vec<(u64, usize)> = conv_a.iter().map(|r| (r.base.0, r.len)).collect();
        let res_a: Vec<(u64, usize)> = res_a.iter().map(|r| (r.base.0, r.len)).collect();
        // The record view must explain every projected byte: each free and
        // reserved span has at least one source record covering it. (Two
        // `collect_owned` calls on one blob are identical by construction, so
        // comparing them proves nothing — check the cross-view invariant.)
        let records: Vec<(u64, u128)> = owned5
            .sources()
            .iter()
            .map(|r| (r.range.start, r.range.end_exclusive))
            .collect();
        for (base, len) in conv_a.iter().chain(res_a.iter()) {
            let end = *base as u128 + *len as u128;
            assert!(
                records
                    .iter()
                    .any(|&(s, e)| (s as u128) <= (*base as u128) && end <= e),
                "span [{base:#x}, {end:#x}) has no source record"
            );
        }
    }

    #[test]
    fn dtb_no_map_declarations_count_against_the_declaration_cap() {
        // These `no-map` ranges lie outside `/memory`: they enter neither table
        // and carve nothing, so the projection tables never grow. They are
        // still declarations, and the ninth must be refused instead of being
        // silently dropped — the reason the record capacity follows the input
        // caps, not the tables.
        let rows: Vec<ReservedRow> = (0..=DTB_MEMMAP_MAX)
            .map(|i| ReservedRow {
                base: 0x9000_0000 + i as u64 * 0x2000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            })
            .collect();
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(result, Err(DtbMemMapError::TooManyReservedRegions)),
            "expected the declaration cap, got {result:?}"
        );
    }

    #[test]
    fn dtb_declaration_cap_is_shared_across_reservation_kinds() {
        // Ordinary, `reusable` and `no-map` declarations draw from one cap:
        // three of each (nine total) must be refused even though no single kind
        // reaches eight.
        let rows: Vec<ReservedRow> = (0..3)
            .flat_map(|i| {
                let base = 0x9000_0000 + i as u64 * 0x1_0000;
                [
                    ReservedRow {
                        base,
                        size: 0x1000,
                        no_map: false,
                        reusable: false,
                    },
                    ReservedRow {
                        base: base + 0x2000,
                        size: 0x1000,
                        no_map: false,
                        reusable: true,
                    },
                    ReservedRow {
                        base: base + 0x4000,
                        size: 0x1000,
                        no_map: true,
                        reusable: false,
                    },
                ]
            })
            .collect();
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(result, Err(DtbMemMapError::TooManyReservedRegions)),
            "expected one shared cap, got {result:?}"
        );
    }

    #[test]
    fn dtb_source_capacity_is_reachable_at_exactly_forty() {
        // 8 `/memory` spans + 8 prefixes (fw_end covers every span start) +
        // 16 MRB entries + 8 declarations = 40 records, exactly the buffer.
        let memory: Vec<(u64, u64)> = (0..DTB_MEMMAP_MAX)
            .map(|i| (0x8000_0000 + i as u64 * 0x1000, 0x1000))
            .collect();
        let memrsv: Vec<(u64, u64)> = (0..DTB_MRB_MAX)
            .map(|i| (0x9000_0000 + i as u64 * 0x2000, 0x1000))
            .collect();
        let rows: Vec<ReservedRow> = (0..DTB_MEMMAP_MAX)
            .map(|i| ReservedRow {
                base: 0xA000_0000 + i as u64 * 0x2000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            })
            .collect();
        let blob = build_fdt_ex(&memory, true, &rows, &memrsv, 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned19 = DtbMemoryMap::new(&fdt, 0x8000_8000)
            .collect_owned()
            .expect("capacity is exactly enough");
        let (_, _, sources) = (owned19.free(), owned19.reserved(), owned19.sources());
        assert_eq!(sources.len(), DTB_SOURCE_MAX);
        let count = |kind: SourceKind| sources.iter().filter(|r| r.kind == kind).count();
        assert_eq!(count(SourceKind::Memory), DTB_MEMMAP_MAX);
        assert_eq!(count(SourceKind::FirmwarePrefix), DTB_MEMMAP_MAX);
        assert_eq!(count(SourceKind::MrbEntry), DTB_MRB_MAX);
        assert_eq!(count(SourceKind::ReservedOrdinary), DTB_MEMMAP_MAX);
    }

    /// The source buffer refuses its 41st record instead of dropping it: a
    /// silently shortened provenance list would leave projected bytes with no
    /// explanation. `push_source` is the single gate, so it is exercised
    /// directly — no legal DTB can exceed the capacity (every producer is
    /// itself capped, and those caps sum to exactly `DTB_SOURCE_MAX`).
    #[test]
    fn push_source_refuses_the_record_past_capacity() {
        let mut sources = [EMPTY_SOURCE_RECORD; DTB_SOURCE_MAX];
        let mut n = 0usize;
        let range = SourceRange::new(0x8000_0000, 0x8000_1000);
        for _ in 0..DTB_SOURCE_MAX {
            assert_eq!(
                push_source(
                    &mut sources,
                    &mut n,
                    SourceKind::Memory,
                    SourceOrigin::MemoryNode { node: 0, reg: 0 },
                    range,
                ),
                Ok(())
            );
        }
        assert_eq!(n, DTB_SOURCE_MAX);
        assert_eq!(
            push_source(
                &mut sources,
                &mut n,
                SourceKind::Memory,
                SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range,
            ),
            Err(DtbMemMapError::TooManySourceRecords)
        );
        assert_eq!(n, DTB_SOURCE_MAX, "the count does not move on refusal");
    }

    /// The reserved table refuses its ninth span instead of silently
    /// truncating: a missing reservation would hand the PMM pages the
    /// firmware said are not allocatable. The fixture builds eight firmware
    /// prefixes and one declared reservation that lands inside the last
    /// `/memory` span, so its ninth push goes through the clipping branch.
    #[test]
    fn dtb_reserved_table_capacity_is_fail_closed() {
        // Every `/memory` span starts below `fw_end`, so each one contributes a
        // firmware prefix: eight prefixes fill the reserved table. One declared
        // reservation inside the last span then has to go through the clipping
        // branch (`clip_start = clip_start.max(fw_end)`), and its `push_span`
        // is the ninth reservation.
        let last_base = 0x8000_0000 + (DTB_MEMMAP_MAX as u64 - 1) * 0x10_0000;
        let memory: Vec<(u64, u64)> = (0..DTB_MEMMAP_MAX)
            .map(|i| (0x8000_0000 + i as u64 * 0x10_0000, 0x1_0000))
            .collect();
        let fw_end = last_base + 0x8000;
        let rows = [ReservedRow {
            base: fw_end,
            size: 0x1000,
            no_map: false,
            reusable: false,
        }];
        let blob = build_fdt_ex(&memory, false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(
            matches!(
                DtbMemoryMap::new(&fdt, fw_end).collect_owned(),
                Err(DtbMemMapError::TooManyReservedRegions)
            ),
            "the ninth reserved span must be refused, not dropped"
        );
    }

    #[test]
    fn dtb_firmware_prefix_links_to_its_memory_record() {
        // The prefix is derived, not declared: its origin must name the
        // `/memory` record it was cut from.
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &[], &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned20 = DtbMemoryMap::new(&fdt, 0x8000_4000)
            .collect_owned()
            .expect("map fits");
        let (_, _, sources) = (owned20.free(), owned20.reserved(), owned20.sources());
        let prefix = sources
            .iter()
            .find(|r| r.kind == SourceKind::FirmwarePrefix)
            .expect("prefix record exists");
        let SourceOrigin::FirmwarePrefix { memory_id, cut } = prefix.origin else {
            panic!("prefix origin must name its source record");
        };
        assert_eq!(cut, 0x8000_4000, "the derivation parameter stays recorded");
        let memory = sources
            .iter()
            .find(|r| r.local_source == memory_id)
            .expect("prefix points at a live record");
        assert_eq!(memory.kind, SourceKind::Memory);
        assert_eq!(memory.range.start, prefix.range.start);
    }

    /// Blob whose root holds `/memory` nodes carrying **several `reg` tuples
    /// in one node** (the row-based builders emit exactly one per node). Root
    /// cells are 2/2, memory-reservation block is the empty terminator.
    fn build_fdt_multi_reg(memory_nodes: &[(&str, &[(u64, u64)])]) -> Vec<u8> {
        fn add(strings: &mut Vec<u8>, s: &str) -> u32 {
            let off = strings.len() as u32;
            strings.extend_from_slice(s.as_bytes());
            strings.push(0);
            off
        }
        let mut strings: Vec<u8> = Vec::new();
        let cells_off = add(&mut strings, "#address-cells");
        let size_off = add(&mut strings, "#size-cells");
        let reg_off = add(&mut strings, "reg");
        let mut blk: Vec<u8> = Vec::new();
        let push_u32 = |out: &mut Vec<u8>, v: u32| out.extend_from_slice(&v.to_be_bytes());
        let push_prop = |out: &mut Vec<u8>, nameoff: u32, val: &[u8]| {
            push_u32(out, 3); // FDT_PROP
            push_u32(out, val.len() as u32);
            push_u32(out, nameoff);
            out.extend_from_slice(val);
            while out.len() % 4 != 0 {
                out.push(0);
            }
        };
        push_u32(&mut blk, 1); // root
        blk.push(0);
        while blk.len() % 4 != 0 {
            blk.push(0);
        }
        push_prop(&mut blk, cells_off, &2u32.to_be_bytes());
        push_prop(&mut blk, size_off, &2u32.to_be_bytes());
        for (name, regs) in memory_nodes {
            push_u32(&mut blk, 1);
            blk.extend_from_slice(name.as_bytes());
            blk.push(0);
            while blk.len() % 4 != 0 {
                blk.push(0);
            }
            let mut reg: Vec<u8> = Vec::new();
            for (base, size) in *regs {
                reg.extend_from_slice(&0u32.to_be_bytes());
                reg.extend_from_slice(&(*base as u32).to_be_bytes());
                reg.extend_from_slice(&0u32.to_be_bytes());
                reg.extend_from_slice(&(*size as u32).to_be_bytes());
            }
            push_prop(&mut blk, reg_off, &reg);
            push_u32(&mut blk, 2); // FDT_END_NODE
        }
        push_u32(&mut blk, 2); // root end
        push_u32(&mut blk, 9); // FDT_END

        let struct_off = 56u32;
        let strings_off = struct_off + blk.len() as u32;
        let total = strings_off + strings.len() as u32;
        let mut out: Vec<u8> = vec![0u8; total as usize];
        out[0..4].copy_from_slice(&0xd00d_feedu32.to_be_bytes());
        out[4..8].copy_from_slice(&total.to_be_bytes());
        out[8..12].copy_from_slice(&struct_off.to_be_bytes());
        out[12..16].copy_from_slice(&strings_off.to_be_bytes());
        out[16..20].copy_from_slice(&40u32.to_be_bytes()); // off_mem_rsvmap
        out[20..24].copy_from_slice(&17u32.to_be_bytes()); // version
        out[24..28].copy_from_slice(&16u32.to_be_bytes()); // last_comp_version
        out[32..36].copy_from_slice(&(strings.len() as u32).to_be_bytes());
        out[36..40].copy_from_slice(&(blk.len() as u32).to_be_bytes());
        out[struct_off as usize..strings_off as usize].copy_from_slice(&blk);
        out[strings_off as usize..].copy_from_slice(&strings);
        out
    }

    #[test]
    fn dtb_identical_memory_tuples_are_deduplicated_not_rejected() {
        // One node, two identical `reg` tuples: the panorama holds the span
        // once (a second copy would let the PMM hand the same page out twice)
        // while both declarations keep their records and their origins.
        let blob = build_fdt_multi_reg(&[(
            "memory@80000000",
            &[(0x8000_0000, 0x4000), (0x8000_0000, 0x4000)],
        )]);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned21 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("an exact duplicate is not an overlap");
        let (free, _, sources) = (owned21.free(), owned21.reserved(), owned21.sources());
        assert_eq!(free.len(), 1, "the projection holds the span once");
        let records: Vec<_> = sources
            .iter()
            .filter(|r| r.kind == SourceKind::Memory)
            .collect();
        assert_eq!(records.len(), 2, "both declarations keep their record");
        assert_eq!(
            records[0].origin,
            SourceOrigin::MemoryNode { node: 0, reg: 0 }
        );
        assert_eq!(
            records[1].origin,
            SourceOrigin::MemoryNode { node: 0, reg: 1 }
        );
        assert_eq!(records[0].range.start, records[1].range.start);
    }

    #[test]
    fn dtb_identical_reservations_are_deduplicated_not_rejected() {
        // Two children declaring the same range with the same intent: one
        // projection, two source identities.
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            },
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            },
        ];
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned22 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("duplicate is not an overlap");
        let (_, reserved, sources) = (owned22.free(), owned22.reserved(), owned22.sources());
        assert_eq!(reserved.len(), 1, "the projection holds the range once");
        let records: Vec<_> = sources
            .iter()
            .filter(|r| r.kind == SourceKind::ReservedOrdinary)
            .collect();
        assert_eq!(records.len(), 2, "both declarations keep their record");
        assert_ne!(records[0].id, records[1].id);
        assert_eq!(records[0].range.start, records[1].range.start);
    }

    #[test]
    fn dtb_reusable_duplicates_are_deduplicated_not_rejected() {
        // `reusable` repeats project once but keep both identities; the owner
        // relation of each declaration is future work and must not be merged
        // away here.
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: true,
            },
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: true,
            },
        ];
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned23 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("same intent is a duplicate");
        let (_, reserved, sources) = (owned23.free(), owned23.reserved(), owned23.sources());
        assert_eq!(reserved.len(), 1);
        assert_eq!(
            sources
                .iter()
                .filter(|r| r.kind == SourceKind::ReservedReusable)
                .count(),
            2
        );
    }

    #[test]
    fn dtb_ordinary_and_reusable_same_range_is_a_conflict() {
        // Both leave the PMM today, but `reusable` carries an owner/reclaim
        // semantics the ordinary declaration does not: same bytes, different
        // intent, so the pair is a conflict rather than a duplicate.
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            },
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: true,
            },
        ];
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(
                result,
                Err(DtbMemMapError::ConflictingReservationAttributes)
            ),
            "expected an intent conflict, got {result:?}"
        );
    }

    #[test]
    fn dtb_reusable_and_no_map_same_range_is_a_conflict() {
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: true,
            },
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            },
        ];
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(
                result,
                Err(DtbMemMapError::ConflictingReservationAttributes)
            ),
            "expected an intent conflict, got {result:?}"
        );
    }

    #[test]
    fn dtb_partial_overlap_of_memory_ranges_is_rejected() {
        // A partial overlap would put the same page in the panorama twice and
        // let the PMM hand it out twice; exact duplicates are deduplicated,
        // partial overlaps are refused.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x2000), (0x8000_1000, 0x1000)],
            true,
            &[],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(result, Err(DtbMemMapError::OverlappingMemoryRanges)),
            "expected the RAM overlap refusal, got {result:?}"
        );
    }

    #[test]
    fn dtb_identical_mrb_entries_are_rejected() {
        // DTSpec 5.3.2: "These given regions shall not overlap each other."
        // An identical pair is an overlap, not a repeatable declaration, so it
        // is refused rather than deduplicated.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[(0x8000_4000, 0x1000), (0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(result, Err(DtbMemMapError::OverlappingMemoryReservations)),
            "expected the overlap refusal, got {result:?}"
        );
    }

    #[test]
    fn dtb_same_range_with_different_semantics_is_a_conflict() {
        // Same bytes, one `no-map` and one not: the two claims cannot both be
        // honoured, so this is a conflict rather than a duplicate.
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            },
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            },
        ];
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &rows, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let result = DtbMemoryMap::new(&fdt, 0).collect_owned().map(|_| ());
        assert!(
            matches!(
                result,
                Err(DtbMemMapError::ConflictingReservationAttributes)
            ),
            "expected a semantic conflict, got {result:?}"
        );
    }

    #[test]
    fn dtb_every_input_declaration_has_exactly_one_record() {
        // The reverse direction of the coverage test: every accepted input
        // tuple produces exactly one record, and no record is invented.
        let memory = [(0x8000_0000u64, 0x1_0000u64), (0x9000_0000, 0x1_0000)];
        let rows = [
            ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            },
            ReservedRow {
                base: 0x8000_8000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            },
        ];
        let memrsv = [(0x8000_6000u64, 0x1000u64)];
        let blob = build_fdt_ex(&memory, false, &rows, &memrsv, 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned24 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (_, _, sources) = (owned24.free(), owned24.reserved(), owned24.sources());
        assert_eq!(sources.len(), 5, "2 memory + 1 MRB + 2 reservations");
        let mut origins: Vec<_> = sources
            .iter()
            .filter(|r| r.kind != SourceKind::FirmwarePrefix)
            .map(|r| r.origin)
            .collect();
        origins.sort_by_key(|o| match o {
            SourceOrigin::MemoryNode { node, reg } => (0u8, *node as u32, *reg as u32),
            SourceOrigin::MrbEntry(e) => (1u8, *e as u32, 0),
            SourceOrigin::ReservedMemoryChild { node, reg } => (2u8, *node as u32, *reg as u32),
            SourceOrigin::FirmwarePrefix { .. } => (3u8, 0, 0),
            SourceOrigin::UefiDescriptor { index } => (4u8, *index as u32, 0),
        });
        assert_eq!(
            origins,
            vec![
                SourceOrigin::MemoryNode { node: 0, reg: 0 },
                SourceOrigin::MemoryNode { node: 1, reg: 0 },
                SourceOrigin::MrbEntry(0),
                SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
                SourceOrigin::ReservedMemoryChild { node: 1, reg: 0 },
            ]
        );
    }

    #[test]
    fn dtb_reservation_inside_the_firmware_prefix_is_not_duplicated() {
        // OpenSBI describes its own resident area both as the prefix this
        // collector clips and as a `/reserved-memory` child; the declaration
        // must not append a second entry for pages already reserved.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_0000,
                size: 0x4000,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned6 = DtbMemoryMap::new(&fdt, 0x8000_4000)
            .collect_owned()
            .expect("map fits");
        let (conv, res) = (owned6.free(), owned6.reserved());
        assert_eq!(conv.len(), 1);
        assert_eq!((conv[0].base.0, conv[0].len), (0x8000_4000, 0xc000));
        assert_eq!(res.len(), 1, "the prefix entry alone");
        assert_eq!((res[0].base.0, res[0].len), (0x8000_0000, 0x4000));
    }

    #[test]
    fn dtb_reservation_outside_memory_claims_no_ram() {
        // A framebuffer-style reservation outside `/memory` must not appear as
        // reachable memory, because the kernel does not map it as RAM.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x1_0000_0000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned7 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res) = (owned7.free(), owned7.reserved());
        assert_eq!(conv.len(), 1);
        assert_eq!((conv[0].base.0, conv[0].len), (0x8000_0000, 0x1_0000));
        assert!(res.is_empty());
    }

    #[test]
    fn dtb_memory_reservation_block_is_carved_from_free() {
        // The reservation block forbids access, so its ranges must reach
        // neither the conventional nor the reserved table.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[(0x8000_8000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned8 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (conv, res) = (owned8.free(), owned8.reserved());
        assert_eq!(conv.len(), 2);
        assert_eq!((conv[0].base.0, conv[0].len), (0x8000_0000, 0x8000));
        assert_eq!((conv[1].base.0, conv[1].len), (0x8000_9000, 0x7000));
        assert!(res.is_empty());
    }

    #[test]
    fn dtb_overlapping_reservations_are_rejected() {
        // The spec forbids overlapping children, and the overlap is not benign
        // when only one side reaches the reserved table: a plain declaration
        // over a `no-map` one would authorise access to forbidden pages.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[
                ReservedRow {
                    base: 0x8000_4000,
                    size: 0x2000,
                    no_map: false,
                    reusable: false,
                },
                ReservedRow {
                    base: 0x8000_5000,
                    size: 0x1000,
                    no_map: true,
                    reusable: false,
                },
            ],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::OverlappingReservedRanges)
        ));
    }

    #[test]
    fn dtb_reservation_with_wrapping_end_is_rejected() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: u64::MAX - 0x10,
                size: 0x100,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::RangeOverflow)
        ));
    }

    #[test]
    fn source_audit_accepts_the_collector_output() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[(0x8000_8000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned25 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("map fits");
        let (free, reserved, sources) = (owned25.free(), owned25.reserved(), owned25.sources());
        assert_eq!(audit_source_coverage(free, reserved, sources), Ok(()));
    }

    #[test]
    fn source_range_keeps_domain_and_numeric_extent() {
        let range = SourceRange::new(0x3f8, 0x13f8);
        let record = SourceRecord {
            kind: SourceKind::UefiExcluded,
            range,
            address_domain: AddressDomain::UefiMmioPortSpace,
            ..EMPTY_SOURCE_RECORD
        };
        assert_eq!(record.range.start, 0x3f8);
        assert_eq!(record.range.end_exclusive, 0x13f8);
        assert_eq!(record.address_domain, AddressDomain::UefiMmioPortSpace);
    }

    #[test]
    fn the_source_audit_ignores_non_physical_records() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x1000),
            len: 0x1000,
        }];
        // The decoder already refuses this combination; the audit must not
        // depend on that earlier gate.
        let port_space = [SourceRecord {
            kind: SourceKind::Memory,
            range: SourceRange::new(0x1000, 0x2000),
            address_domain: AddressDomain::UefiMmioPortSpace,
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&free, &[], &port_space),
            Err(SourceAuditError::FreeSpanWithoutMemorySource {
                start: 0x1000,
                end_exclusive: 0x2000,
            })
        );
        let physical = [SourceRecord {
            kind: SourceKind::Memory,
            range: SourceRange::new(0x1000, 0x2000),
            address_domain: AddressDomain::Physical,
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(audit_source_coverage(&free, &[], &physical), Ok(()));
    }

    #[test]
    fn source_audit_rejects_a_free_span_without_a_memory_record() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        assert_eq!(
            audit_source_coverage(&free, &[], &[]),
            Err(SourceAuditError::FreeSpanWithoutMemorySource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_1000,
            })
        );
    }

    #[test]
    fn source_audit_rejects_non_memory_kinds_as_free_sources() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        for kind in [
            SourceKind::UefiExcluded,
            SourceKind::ReservedOrdinary,
            SourceKind::ReservedReusable,
            SourceKind::FirmwarePrefix,
            SourceKind::MrbEntry,
        ] {
            let sources = [SourceRecord {
                kind,
                range: SourceRange::new(0x8000_0000, 0x8000_1000),
                ..EMPTY_SOURCE_RECORD
            }];
            assert_eq!(
                audit_source_coverage(&free, &[], &sources),
                Err(SourceAuditError::FreeSpanWithoutMemorySource {
                    start: 0x8000_0000,
                    end_exclusive: 0x8000_1000,
                }),
                "{kind:?} must not explain a free span"
            );
        }
    }

    #[test]
    fn source_audit_rejects_a_reserved_span_without_a_reservation_record() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        let sources = [SourceRecord {
            input_object: crate::memmap_source::InputObjectId::DtbBootInput,
            address_domain: crate::memmap_source::AddressDomain::Physical,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            id: 0,
            raw_type: 0,
            kind: SourceKind::Memory,
            origin: SourceOrigin::MemoryNode { node: 0, reg: 0 },
            range: SourceRange::new(0x8000_0000, 0x8000_1000),
        }];
        assert_eq!(
            audit_source_coverage(&[], &reserved, &sources),
            Err(SourceAuditError::ReservedSpanWithoutSource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_1000,
            })
        );
        for kind in [SourceKind::MrbEntry, SourceKind::UefiExcluded] {
            let mut wrong = sources[0];
            wrong.kind = kind;
            assert_eq!(audit_source_coverage(&[], &reserved, &[wrong]), Err(
                SourceAuditError::ReservedSpanWithoutSource { start: 0x8000_0000, end_exclusive: 0x8000_1000 }));
        }
    }

    #[test]
    fn source_audit_accepts_a_reusable_reservation_record() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        let sources = [SourceRecord {
            kind: SourceKind::ReservedReusable,
            range: SourceRange::new(0x8000_0000, 0x8000_1000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(audit_source_coverage(&[], &reserved, &sources), Ok(()));
    }

    #[test]
    fn source_audit_chains_adjacent_reserved_records() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [
            SourceRecord {
                kind: SourceKind::ReservedOrdinary,
                range: SourceRange::new(0x8000_0000, 0x8000_1000),
                ..EMPTY_SOURCE_RECORD
            },
            SourceRecord {
                kind: SourceKind::ReservedOrdinary,
                range: SourceRange::new(0x8000_1000, 0x8000_2000),
                ..EMPTY_SOURCE_RECORD
            },
        ];
        assert_eq!(audit_source_coverage(&[], &reserved, &sources), Ok(()));
    }

    /// A declared reservation that does not start or end on a page boundary
    /// still projects outward to whole pages. The audit must widen the record
    /// the same way, or a legal DTB trips the receiver's coverage panic.
    #[test]
    fn source_audit_accepts_an_unaligned_declared_reservation() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_4000),
            len: 0x1000,
        }];
        let sources = [SourceRecord {
            input_object: crate::memmap_source::InputObjectId::DtbBootInput,
            address_domain: crate::memmap_source::AddressDomain::Physical,
            kind: SourceKind::ReservedOrdinary,
            origin: SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
            range: SourceRange::new(0x8000_4800, 0x8000_4801),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(audit_source_coverage(&[], &reserved, &sources), Ok(()));
    }

    /// Reserved partial coverage is refused too: the projection covers both
    /// pages, the declaration only the first.
    #[test]
    fn source_audit_rejects_a_partially_covered_reserved_span() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::ReservedOrdinary,
            range: SourceRange::new(0x8000_0000, 0x8000_1000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&[], &reserved, &sources),
            Err(SourceAuditError::ReservedSpanWithoutSource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_2000,
            })
        );
    }

    /// The firmware prefix is projected *inward* (`push_span`), so its record
    /// keeps the raw extent. Widening it like a declared reservation would
    /// hide a gap that the projection really leaves.
    #[test]
    fn source_audit_does_not_widen_a_firmware_prefix_record() {
        // One page projected, the prefix record covers only its first half.
        // Widening the record would make this look covered.
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::FirmwarePrefix,
            range: SourceRange::new(0x8000_0000, 0x8000_0800),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&[], &reserved, &sources),
            Err(SourceAuditError::ReservedSpanWithoutSource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_1000,
            })
        );
    }

    /// A declared reservation whose `reg` is unaligned projects outward: the
    /// projection keeps the whole first page, so the DTB must not lose it.
    #[test]
    fn dtb_unaligned_reserved_range_projects_outward() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4800,
                size: 0x800,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let map = DtbMemoryMap::new(&fdt, 0).collect_owned().expect("map fits");
        assert_eq!(map.reserved().len(), 1);
        assert_eq!(
            (map.reserved()[0].base.0, map.reserved()[0].len),
            (0x8000_4000, 0x1000),
            "the reservation projects outward onto whole pages"
        );
        // The conventional table loses exactly those pages.
        let free = map.free();
        assert_eq!((free[0].base.0, free[0].len), (0x8000_0000, 0x4000));
        assert_eq!((free[1].base.0, free[1].len), (0x8000_5000, 0xb000));
    }

    /// Partial coverage is not coverage: the free span runs past the record.
    #[test]
    fn source_audit_rejects_a_partially_covered_free_span() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::Memory,
            range: SourceRange::new(0x8000_0000, 0x8000_1000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&free, &[], &sources),
            Err(SourceAuditError::FreeSpanWithoutMemorySource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_2000,
            })
        );
    }

    #[test]
    fn source_audit_rejects_a_free_span_whose_first_record_starts_late() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::Memory,
            range: SourceRange::new(0x8000_1000, 0x8000_2000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&free, &[], &sources),
            Err(SourceAuditError::FreeSpanWithoutMemorySource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_2000,
            })
        );
    }

    #[test]
    fn source_audit_rejects_a_reserved_span_whose_first_record_starts_late() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::ReservedOrdinary,
            range: SourceRange::new(0x8000_1000, 0x8000_2000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&[], &reserved, &sources),
            Err(SourceAuditError::ReservedSpanWithoutSource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_2000,
            })
        );
    }

    /// A `no-map` record explains bytes that left both tables; it must not
    /// stand in for a reserved span that stays reachable.
    #[test]
    fn source_audit_rejects_a_no_map_record_as_reserved_source() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x1000,
        }];
        let sources = [SourceRecord {
            address_domain: AddressDomain::Physical,
            kind: SourceKind::ReservedNoMap,
            range: SourceRange::new(0x8000_0000, 0x8000_1000),
            ..EMPTY_SOURCE_RECORD
        }];
        assert_eq!(
            audit_source_coverage(&[], &reserved, &sources),
            Err(SourceAuditError::ReservedSpanWithoutSource {
                start: 0x8000_0000,
                end_exclusive: 0x8000_1000,
            })
        );
    }

    #[test]
    fn source_audit_chains_adjacent_memory_records() {
        // Two abutting declarations together explain one projected span; the
        // audit must union them rather than demand a single covering record.
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x8000_0000),
            len: 0x2000,
        }];
        let sources = [
            SourceRecord {
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                id: 0,
                raw_type: 0,
                kind: SourceKind::Memory,
                origin: SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range: SourceRange::new(0x8000_0000, 0x8000_1000),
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
                kind: SourceKind::Memory,
                origin: SourceOrigin::MemoryNode { node: 0, reg: 1 },
                range: SourceRange::new(0x8000_1000, 0x8000_2000),
            },
        ];
        assert_eq!(audit_source_coverage(&free, &[], &sources), Ok(()));
    }

    #[test]
    fn physical_range_expresses_the_top_page() {
        // The record layer can carry the highest page; only the projection is
        // limited to a u64 end. This is the type-level contract the boundary
        // tests below depend on.
        let top = SourceRange::new(0xffff_ffff_ffff_f000, 1u128 << 64);
        assert_eq!(top.end_exclusive, 1u128 << 64);
        assert_eq!(top.end_exclusive - top.start as u128, 0x1000);
        assert_eq!(top.projectable_end(), None);
        let ordinary = SourceRange::new(0x8000_0000, 0x8000_1000);
        assert_eq!(ordinary.projectable_end(), Some(0x8000_1000));
    }

    #[test]
    fn dtb_memory_range_ending_at_2_64_is_refused_as_unsupported_end() {
        // address + size == 2^64 exactly: a well-formed range that the u64
        // exclusive end cannot hold. Refusing it is this project's input
        // policy, so it must not arrive as the arithmetic-wrap error.
        let blob = build_fdt(&[(0xffff_ffff_ffff_f000, 0x1000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedPhysicalAddressEnd)
        ));
    }

    #[test]
    fn dtb_reservation_ending_at_2_64_is_refused_as_unsupported_end() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0xffff_ffff_ffff_f000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedPhysicalAddressEnd)
        ));
    }

    #[test]
    fn dtb_top_partial_page_reservation_is_refused_as_unsupported_end() {
        // The declared range ends 1 byte into the highest page (below 2^64),
        // but rounding outward reaches 2^64 — the same boundary, found only
        // after quantization.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0xffff_ffff_ffff_e000,
                size: 0x1001,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedPhysicalAddressEnd)
        ));
    }

    /// An unaligned `/memory` range that holds no whole page projects to
    /// nothing: `aligned_end <= aligned_start` must drop the span entirely
    /// (not emit a zero-length entry the receiver would refuse), while the
    /// declaration's provenance record stays. C's `add_memmap` keeps one page
    /// past the declared end here; Rust never hands an undeclared page to the
    /// allocator.
    #[test]
    fn dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing() {
        let blob = build_fdt(&[(0x1001, 0x1000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("well-formed input projects to an empty map");
        assert!(owned.free().is_empty(), "no whole page is allocatable");
        assert!(owned.reserved().is_empty(), "no firmware prefix is retained");
        assert_eq!(owned.sources().len(), 1, "the /memory declaration keeps its record");
    }

    #[test]
    fn dtb_unordered_memory_nodes_project_sorted_tables() {
        // DTSpec does not promise ascending `/memory` order, but validation
        // requires it. Sorting by a constant key would hand the kernel an
        // unsorted table and fail boot on a legal device tree.
        let blob = build_fdt_ex(
            &[(0x9000_0000, 0x2000), (0x8000_0000, 0x2000)],
            false,
            &[
                ReservedRow { base: 0x9000_1000, size: 0x1000, no_map: false, reusable: false },
                ReservedRow { base: 0x8000_1000, size: 0x1000, no_map: false, reusable: false },
            ],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("well-formed input projects to a map");
        let free: Vec<u64> = owned.free().iter().map(|r| r.base.0).collect();
        let reserved: Vec<u64> = owned.reserved().iter().map(|r| r.base.0).collect();
        assert_eq!(free, [0x8000_0000, 0x9000_0000]);
        assert_eq!(reserved, [0x8000_1000, 0x9000_1000]);
    }

    #[test]
    fn dtb_memory_range_past_2_64_is_range_overflow() {
        // address + size > 2^64 is a malformed range, and must keep the
        // arithmetic name.
        let blob = build_fdt(&[(u64::MAX - 0x10, 0x100)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::RangeOverflow)
        ));
    }

    #[test]
    fn dtb_reserved_memory_with_wide_cells_is_rejected() {
        // `reg()` refuses cell counts above two; silently skipping the node
        // would hand its pages to the allocator.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            3,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MismatchedReservedMemoryCells)
        ));
    }

    #[test]
    fn dtb_missing_reserved_memory_ranges_is_rejected() {
        // The property is required by the specification: its absence is a
        // malformed input, distinct from a non-empty `ranges` (well-formed but
        // needing a translation this collector does not implement).
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            Some(2),
            None,
            &[],
            0,
            false,
            true,
            4,
            None,
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MissingReservedMemoryRanges)
        ));
    }

    #[test]
    fn dtb_missing_reserved_memory_cells_is_rejected() {
        // `#address-cells` / `#size-cells` are required on the parent; without
        // them the child `reg` cannot be read at all.
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            None,
            Some(&[]),
            &[],
            0,
            false,
            true,
            4,
            None,
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MissingReservedMemoryCells)
        ));
    }

    /// One `/reserved-memory` child with a caller-chosen property shape:
    /// `emit_reg` decides whether `reg` is written at all, and `extra` appends
    /// raw properties (`size`, `alignment`) that `ReservedRow` cannot express.
    fn build_fdt_child(extra: &[(&str, &[u8])], emit_reg: bool) -> Vec<u8> {
        build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            emit_reg,
            4,
            None,
            extra,
        )
    }

    #[test]
    fn dtb_size_only_reservation_is_rejected_as_dynamic() {
        // A child with `size` and no `reg` asks for a dynamically allocated
        // region. This boot has no allocator to place it, and ignoring the node
        // would let the PMM hand out pages a later consumer still expects to be
        // reserved — so it is refused, with an error naming the request rather
        // than the generic unreadable-extent one.
        let size = [0u32.to_be_bytes(), 0x2000u32.to_be_bytes()].concat();
        let blob = build_fdt_child(&[("size", &size)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedDynamicReservation)
        ));
    }

    #[test]
    fn dtb_child_without_reg_and_without_size_is_an_unsupported_declaration() {
        // The generic error still covers a child that states no extent at all:
        // separating the two shapes is what makes the dynamic case visible.
        let blob = build_fdt_child(&[], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedReservedDeclaration)
        ));
    }

    #[test]
    fn reg_and_size_together_uses_reg_and_ignores_size() {
        // A node with both is statically allocated: `reg` is authoritative and
        // `size` is ignored. The record must therefore carry the `reg` extent,
        // not the 0x2000 request, and the tables must match the `reg`-only blob.
        let size = [0u32.to_be_bytes(), 0x2000u32.to_be_bytes()].concat();
        let with_size = build_fdt_child(&[("size", &size)], true);
        let plain = build_fdt_child(&[], true);
        let fdt_a = fdt::Fdt::new(&with_size).expect("stub must parse");
        let fdt_b = fdt::Fdt::new(&plain).expect("stub must parse");
        let a_owned = DtbMemoryMap::new(&fdt_a, 0)
            .collect_owned()
            .expect("static reservation that also carries size");
        let b_owned = DtbMemoryMap::new(&fdt_b, 0)
            .collect_owned()
            .expect("same reservation without size");
        assert_eq!(a_owned.free().len(), b_owned.free().len());
        assert_eq!(a_owned.reserved().len(), b_owned.reserved().len());
        assert_eq!(a_owned.sources().len(), b_owned.sources().len());
        assert_eq!(
            (
                a_owned.sources()[1].range.start,
                a_owned.sources()[1].range.end_exclusive
            ),
            (0x8000_4000, 0x8000_5000)
        );
    }

    #[test]
    fn dtb_carving_that_exceeds_capacity_is_rejected() {
        // Ten 4 KiB holes split one 128 KiB span into ten free pieces, more
        // than the table holds. Truncating here would merge the holes back
        // into RAM.
        let reservations: Vec<ReservedRow> = (0..10)
            .map(|i| ReservedRow {
                base: 0x8000_1000 + i * 0x2000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            })
            .collect();
        let blob = build_fdt_ex(&[(0x8000_0000, 0x2_0000)], false, &reservations, &[], 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::TooManyFreeRegions)
        ));
    }

    #[test]
    fn dtb_reserved_memory_without_empty_ranges_is_rejected() {
        // Child addresses are physical only when the parent declares an empty
        // `ranges`; a non-empty value would need a translation we do not do.
        let blob = build_fdt_full(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
            &[0u8; 16],
            &[],
            0,
            false,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedReservedMemoryRanges)
        ));
    }

    #[test]
    fn dtb_reservation_with_no_map_and_reusable_is_rejected() {
        // The two properties are mutually exclusive in the specification.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: true,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::ConflictingReservationAttributes)
        ));
    }

    #[test]
    fn dtb_reservation_with_nonempty_marker_is_rejected() {
        // `no-map` / `reusable` are empty properties; a value is a malformed
        // encoding and guessing its meaning could flip the mapping policy.
        let blob = build_fdt_full(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[],
            2,
            &[],
            &[0u8; 4],
            0,
            false,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::NonEmptyReservationAttribute)
        ));
    }

    #[test]
    fn dtb_reserved_memory_cells_must_match_root() {
        // Child `reg` is read as physical as written; that needs the same cell
        // counts as the root, not merely a parsable pair of its own.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            1,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MismatchedReservedMemoryCells)
        ));
    }

    #[test]
    fn dtb_overlapping_memory_reservations_are_rejected() {
        // The specification requires the block's entries to be disjoint.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[(0x8000_8000, 0x2000), (0x8000_9000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::OverlappingMemoryReservations)
        ));
    }

    #[test]
    fn dtb_too_many_memory_reservations_are_rejected() {
        // A missing `{0, 0}` terminator makes the library keep yielding pairs;
        // the cap refuses the shape instead of reading past the block.
        let mut entries = [(0u64, 0u64); DTB_MRB_MAX + 1];
        for (i, entry) in entries.iter_mut().enumerate() {
            *entry = (0x1_0000_0000 + i as u64 * 0x2000, 0x1000);
        }
        let blob = build_fdt_ex(&[(0x8000_0000, 0x1_0000)], false, &[], &entries, 2);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::TooManyMemoryReservations)
        ));
    }

    #[test]
    fn dtb_disabled_memory_node_is_rejected() {
        // `status = "disabled"` says the node is not running; its range is not
        // usable RAM and must not reach the allocator.
        let blob = build_fdt_full(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[],
            2,
            &[],
            &[],
            1,
            false,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedMemoryNodeStatus)
        ));
    }

    #[test]
    fn dtb_unknown_memory_node_status_is_rejected() {
        // Only `okay` (or no status property) is usable RAM; a future/unknown
        // status must not fall through as allocatable.
        let blob = build_fdt_full(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[],
            2,
            &[],
            &[],
            2,
            false,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedMemoryNodeStatus)
        ));
    }

    #[test]
    fn dtb_hotpluggable_memory_is_rejected() {
        // The kernel cannot remove memory; removable ranges must not become
        // ordinary allocations.
        let blob = build_fdt_full(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[],
            2,
            &[],
            &[],
            0,
            true,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::HotpluggableMemoryUnsupported)
        ));
    }

    #[test]
    fn dtb_zero_length_memory_reservation_is_rejected() {
        // Only `{0, 0}` terminates the block; a zero-size entry with a real
        // address is malformed and must not be accepted as a reservation.
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[(0x8000_8000, 0)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::ZeroLengthMemoryReservation)
        ));
    }

    #[test]
    fn dtb_multi_region_and_unit_address_variant() {
        // The two spans must be disjoint: 0x8000_0000 + 0x4000_0000 would end
        // at 0xC000_0000 and swallow the second span — an overlapping-RAM input
        // would hide that.
        let blob = build_fdt(
            &[(0x8000_0000, 0x400_0000), (0x8800_0000, 0x1000_0000)],
            true,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned9 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("test map fits DTB_MEMMAP_MAX");
        let (conv, _res) = (owned9.free(), owned9.reserved());
        assert_eq!(conv.len(), 2, "two /memory nodes -> two entries (including the unit-address variant)");
        assert_eq!(conv[0].base.0, 0x8000_0000);
        assert_eq!(conv[1].base.0, 0x8800_0000);
    }

    #[test]
    fn dtb_fw_clip_moves_tail_to_reserved() {
        // /memory = [0x8000_0000, +64MiB), fw_end = 0x8020_0000 (2MiB OpenSBI)
        // → free = [0x8020_0000, +62MiB), reserved = [0x8000_0000, 2MiB)
        let blob = build_fdt(&[(0x8000_0000, 0x400_0000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned10 = DtbMemoryMap::new(&fdt, 0x8020_0000)
            .collect_owned()
            .expect("test map fits DTB_MEMMAP_MAX");
        let (conv, res) = (owned10.free(), owned10.reserved());
        assert_eq!(conv.len(), 1);
        assert_eq!(conv[0].base.0, 0x8020_0000, "after trimming, the free range starts at fw_end");
        assert_eq!(conv[0].len, (0x400_0000 - 0x20_0000) as usize);
        assert_eq!(res.len(), 1, "the trimmed firmware span lands in reserved");
        assert_eq!(res[0].base.0, 0x8000_0000);
        assert_eq!(res[0].len, 0x20_0000 as usize);
    }

    #[test]
    fn dtb_fully_reserved_region_drops_from_free() {
        // /memory = [0x8000_0000, +1MiB) lies entirely below fw_end=0x8020_0000
        // → free is empty and reserved holds the whole span (a bootface-side
        // consumer seeing an empty table halts honestly).
        let blob = build_fdt(&[(0x8000_0000, 0x10_0000)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned11 = DtbMemoryMap::new(&fdt, 0x8020_0000)
            .collect_owned()
            .expect("test map fits DTB_MEMMAP_MAX");
        let (conv, res) = (owned11.free(), owned11.reserved());
        assert!(
            conv.is_empty(),
            "whole firmware range -> empty free list (the consumer decides to halt honestly)"
        );
        assert_eq!(res.len(), 1);
    }

    #[test]
    fn dtb_no_memory_node_yields_empty() {
        let blob = build_fdt(&[], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned12 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("test map fits DTB_MEMMAP_MAX");
        let (conv, res) = (owned12.free(), owned12.reserved());
        assert!(conv.is_empty(), "no /memory -> empty (the consumer decides to halt honestly)");
        assert!(res.is_empty());
    }

    #[test]
    fn dtb_gate_covers_contained_and_multi_region() {
        // both conventional spans fall inside /memory [0x4000_0000, +512MiB) → Ok
        let dtb = [MemoryRegion {
            base: PhysBytes(0x4000_0000),
            len: 0x2000_0000,
        }];
        let conv = [
            MemoryRegion {
                base: PhysBytes(0x4000_0000),
                len: 0x1000_0000,
            },
            MemoryRegion {
                base: PhysBytes(0x5000_0000),
                len: 0x800_0000,
            },
        ];
        assert_eq!(dtb_covers_conventional(&dtb, &conv), Ok(()));
    }

    #[test]
    fn dtb_gate_reports_out_of_bounds_region() {
        // an out-of-bounds span (conventional above the /memory upper bound) →
        // Err(base, len)
        let dtb = [MemoryRegion {
            base: PhysBytes(0x4000_0000),
            len: 0x1000_0000,
        }];
        let conv = [
            MemoryRegion {
                base: PhysBytes(0x4000_0000),
                len: 0x800_0000,
            },
            MemoryRegion {
                base: PhysBytes(0x5000_0000),
                len: 0x1000,
            },
        ];
        assert_eq!(
            dtb_covers_conventional(&dtb, &conv),
            Err((0x5000_0000, 0x1000))
        );
    }

    #[test]
    fn dtb_gate_rejects_partial_overlap() {
        // a straddling span (lower half inside /memory, upper half outside) does
        // not count as covered
        let dtb = [MemoryRegion {
            base: PhysBytes(0x4000_0000),
            len: 0x800_0000,
        }];
        let conv = [MemoryRegion {
            base: PhysBytes(0x4040_0000),
            len: 0x800_0000,
        }];
        assert_eq!(
            dtb_covers_conventional(&dtb, &conv),
            Err((0x4040_0000, 0x800_0000))
        );
    }

    /// Adjacent `/memory` nodes are legal; a conventional span covered by
    /// their union must pass (`cross_validate_config_dtb` turns a refusal into
    /// a boot failure).
    #[test]
    fn dtb_gate_accepts_adjacent_memory_nodes() {
        let dtb = [
            MemoryRegion { base: PhysBytes(0x4000_0000), len: 0x1000_0000 },
            MemoryRegion { base: PhysBytes(0x5000_0000), len: 0x1000_0000 },
        ];
        let conv = [MemoryRegion { base: PhysBytes(0x4000_0000), len: 0x2000_0000 }];
        assert_eq!(dtb_covers_conventional(&dtb, &conv), Ok(()));
    }

    /// A hole between nodes still breaks coverage: only the union counts.
    #[test]
    fn dtb_gate_rejects_union_with_a_gap() {
        let dtb = [
            MemoryRegion { base: PhysBytes(0x4000_0000), len: 0x1000 },
            MemoryRegion { base: PhysBytes(0x4001_0000), len: 0x1000 },
        ];
        let conv = [MemoryRegion { base: PhysBytes(0x4000_0000), len: 0x2000 }];
        assert_eq!(
            dtb_covers_conventional(&dtb, &conv),
            Err((0x4000_0000, 0x2000))
        );
    }

    /// `RamAuthority` maps to `InputObjectId` one way only: `input_object()`
    /// is a method, and no `From<InputObjectId>` / `from_tag` turns an id back
    /// into an authority. Both variants are pinned; the absence of a reverse
    /// conversion is a type property this test cannot assert at runtime.
    #[test]
    fn ram_authority_has_no_arbitrary_constructor() {
        // The two enum variants are the whole construction surface.
        assert_eq!(RamAuthority::DTB.input_object(), InputObjectId::DtbBootInput);
        assert_eq!(RamAuthority::UEFI.input_object(), InputObjectId::UefiMemoryMap);
        // `InputObjectId::from_tag` exists, but yields an `InputObjectId`, not
        // an authority: the types are distinct at compile time.
        assert_eq!(
            InputObjectId::from_tag(0),
            Some(InputObjectId::DtbBootInput)
        );
    }

    /// An unaligned `/memory` reg must project inward onto whole pages, not
    /// be passed through: the receiver asserts 4 KiB alignment and would
    /// panic on a legal firmware range.
    #[test]
    fn unaligned_memory_reg_projects_inward() {
        let blob = build_fdt(&[(0x8000_0001, 0x2_0001)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let map = DtbMemoryMap::new(&fdt, 0).collect_owned().expect("map fits");
        let free = map.free();
        assert_eq!(free.len(), 1, "one span survives");
        let (base, len) = (free[0].base.0, free[0].len);
        assert_eq!(base % 4096, 0, "base must be page aligned");
        assert_eq!(len % 4096, 0, "length must be page aligned");
        // [0x8000_0001, 0x8002_0002) → inward → [0x8000_1000, 0x8002_0000).
        assert_eq!(base, 0x8000_1000);
        assert_eq!(len, 0x1_f000);
    }

    #[test]
    fn dtb_gate_empty_conventional_is_ok() {
        let dtb = [MemoryRegion {
            base: PhysBytes(0x4000_0000),
            len: 0x1000,
        }];
        assert_eq!(dtb_covers_conventional(&dtb, &[]), Ok(()));
    }

    /// A `/memory` `reg` whose size word is missing at the declared cell width
    /// (a truncated property) is refused, not skipped: dropping the tuple would
    /// silently remove RAM from the panorama.
    #[test]
    fn dtb_truncated_memory_reg_is_rejected() {
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            true,
            3,
            None,
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedMemoryReg)
        ));
    }

    /// A `reg` with one complete tuple **plus** a truncated tail: the `fdt`
    /// crate's iterator stops quietly at the short tail, so without a length
    /// check the complete tuple would be projected and the tail would vanish
    /// with no record and no refusal.
    #[test]
    fn dtb_truncated_reg_tail_after_a_complete_tuple_is_rejected() {
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            true,
            // 2/2 cells = 4 words per tuple: one whole tuple plus two words.
            6,
            None,
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedMemoryReg)
        ));
    }

    /// The same shape on the reservation side.
    #[test]
    fn dtb_truncated_reserved_reg_tail_after_a_complete_tuple_is_rejected() {
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            true,
            4,
            Some(6),
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedReservedDeclaration)
        ));
    }

    /// A `/reserved-memory` node at a unit address is legal DT. The lookup is
    /// by base name over the whole tree, so such a node is honoured instead of
    /// being read as "no reservations" — which would free the pages it
    /// protects.
    #[test]
    fn dtb_reserved_memory_at_a_unit_address_is_honoured() {
        let blob = build_fdt_reserved_node(b"reserved-memory@0\0");
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let map = DtbMemoryMap::new(&fdt, 0).collect_owned().expect("map fits");
        assert_eq!(map.reserved().len(), 1, "the reservation was applied");
        assert_eq!(
            (map.reserved()[0].base.0, map.reserved()[0].len),
            (0x8000_4000, 0x1000)
        );
        assert_eq!(map.sources().len(), 2, "one /memory + one reservation");
    }

    #[test]
    fn dtb_zero_size_memory_reg_is_rejected() {
        let blob = build_fdt(&[(0x8000_0000, 0)], false);
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedMemoryReg)
        ));
    }

    /// The same shape on the reservation side: a truncated `reg` must not yield
    /// no tuple at all, or the pages it protects would be freed silently.
    #[test]
    fn dtb_truncated_reserved_reg_is_rejected() {
        let blob = build_fdt_full_opts(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[],
            Some(2),
            Some(&[]),
            &[],
            0,
            false,
            true,
            4,
            Some(3),
            &[],
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedReservedDeclaration)
        ));
    }

    /// MRB and a plain `/reserved-memory` declaration make incompatible
    /// claims about the same page: the MRB forbids access, the ordinary
    /// reservation keeps it reachable. The pair is refused, not merged.
    #[test]
    fn dtb_mrb_and_ordinary_reservation_overlap_is_rejected() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: false,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MrbConflictingReservation)
        ));
    }

    #[test]
    fn dtb_mrb_and_reusable_reservation_overlap_is_rejected() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: false,
                reusable: true,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MrbConflictingReservation)
        ));
    }

    /// The conflict is page-rounded: raw ranges that do not intersect but
    /// land on the same 4 KiB page still disagree about that page.
    #[test]
    fn dtb_mrb_and_reservation_on_the_same_page_conflict() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4800,
                size: 0x800,
                no_map: false,
                reusable: false,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::MrbConflictingReservation)
        ));
    }

    /// `no-map` and an MRB entry agree (both forbid access), so the same
    /// bytes may be declared by both.
    #[test]
    fn dtb_mrb_and_no_map_reservation_are_compatible() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0x1000,
                no_map: true,
                reusable: false,
            }],
            &[(0x8000_4000, 0x1000)],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        let owned13 = DtbMemoryMap::new(&fdt, 0)
            .collect_owned()
            .expect("compatible pair");
        let (conv, res) = (owned13.free(), owned13.reserved());
        assert_eq!(conv.len(), 2);
        assert!(
            res.is_empty(),
            "both sources agree the pages leave the reachable set"
        );
    }

    #[test]
    fn dtb_zero_size_reservation_is_rejected() {
        let blob = build_fdt_ex(
            &[(0x8000_0000, 0x1_0000)],
            false,
            &[ReservedRow {
                base: 0x8000_4000,
                size: 0,
                no_map: false,
                reusable: false,
            }],
            &[],
            2,
        );
        let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
        assert!(matches!(
            DtbMemoryMap::new(&fdt, 0).collect_owned(),
            Err(DtbMemMapError::UnsupportedReservedDeclaration)
        ));
    }

    #[test]
    fn direct_core_dtb_fixture_projects_nonempty_sources_for_both_fw_end_forms() {
        // Both direct-core faces consume this collector: aarch64 passes
        // fw_end=0, riscv64 passes KERN_PHYS_BASE (0x8020_0000). The
        // strict kmain gate relies on both forms carrying
        // non-empty provenance records.
        for fw_end in [0u64, 0x8020_0000] {
            let blob = build_fdt_ex(&[(0x8000_0000, 0x1000_0000)], false, &[], &[], 2);
            let fdt = fdt::Fdt::new(&blob).expect("stub must parse");
            let owned = DtbMemoryMap::new(&fdt, fw_end)
                .collect_owned()
                .expect("direct-core DTB map fits");
            assert!(
                !owned.sources().is_empty(),
                "direct-core DTB fixture must project provenance records (fw_end={fw_end:#x})"
            );
            assert_eq!(
                audit_source_coverage(owned.free(), owned.reserved(), owned.sources()),
                Ok(()),
                "direct-core DTB sources must cover both projections (fw_end={fw_end:#x})"
            );
        }
    }
}

#[cfg(test)]
mod authority_filter_tests {
    use super::*;
    use alloc::vec;
    use alloc::vec::Vec;

    fn rec(input: InputObjectId, kind: SourceKind, start: u64, end: u128) -> SourceRecord {
        SourceRecord {
            id: 0,
            kind,
            origin: SourceOrigin::MrbEntry(0),
            range: SourceRange::new(start, end),
            input_object: input,
            local_source: 0,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            address_domain: AddressDomain::Physical,
            raw_type: 0,
        }
    }

    /// A DTB `/memory` record must not stand in for a UEFI descriptor the
    /// firmware map did not report.
    #[test]
    fn uefi_projection_cannot_be_covered_by_a_dtb_memory_record() {
        let free = [MemoryRegion {
            base: minix_types::PhysBytes(0x10_0000),
            len: 0x1000,
        }];
        let sources = [rec(
            InputObjectId::DtbBootInput,
            SourceKind::Memory,
            0x10_0000,
            0x10_1000,
        )];
        assert!(audit_source_coverage(&free, &[], &sources).is_ok());
        assert!(
            audit_source_coverage_for(&free, &[], &sources, Some(InputObjectId::UefiMemoryMap))
                .is_err()
        );
        let uefi = [rec(
            InputObjectId::UefiMemoryMap,
            SourceKind::Memory,
            0x10_0000,
            0x10_1000,
        )];
        assert!(
            audit_source_coverage_for(&free, &[], &uefi, Some(InputObjectId::UefiMemoryMap))
                .is_ok()
        );
    }

    /// The reservation side is filtered the same way.
    #[test]
    fn reserved_projection_is_also_authority_filtered() {
        let reserved = [MemoryRegion {
            base: minix_types::PhysBytes(0x20_0000),
            len: 0x1000,
        }];
        let dtb = [rec(
            InputObjectId::DtbBootInput,
            SourceKind::ReservedOrdinary,
            0x20_0000,
            0x20_1000,
        )];
        assert!(
            audit_source_coverage_for(&[], &reserved, &dtb, Some(InputObjectId::UefiMemoryMap))
                .is_err()
        );
        assert!(
            audit_source_coverage_for(&[], &reserved, &dtb, Some(InputObjectId::DtbBootInput))
                .is_ok()
        );
    }
    #[test]
    #[should_panic(expected = "memory region span overflows")]
    fn dtb_coverage_rejects_conventional_span_overflow() {
        let _ = dtb_covers_conventional(
            &[],
            &[MemoryRegion {
                base: minix_types::PhysBytes(u64::MAX - 1),
                len: 4,
            }],
        );
    }

    #[test]
    fn source_audit_accepts_random_adjacent_partitions_and_rejects_holes() {
        struct Lcg(u64);
        impl Lcg {
            fn next(&mut self) -> u64 {
                self.0 = self.0.wrapping_mul(6364136223846793005).wrapping_add(1);
                self.0
            }
        }
        const PAGE: u64 = 0x1000;
        let mut rng = Lcg(0xA11CE);
        for _ in 0..200 {
            let pages = 1 + (rng.next() % 8) as u64;
            let base = 0x8000_0000u64;
            let total = pages * PAGE;
            let free = [MemoryRegion {
                base: minix_types::PhysBytes(base),
                len: total as usize,
            }];
            let mut cuts = vec![base];
            let mut cursor = base;
            while cursor < base + total {
                cursor += PAGE;
                cuts.push(cursor);
            }
            let sources: Vec<SourceRecord> = cuts
                .windows(2)
                .map(|w| SourceRecord {
                    address_domain: AddressDomain::Physical,
                    kind: SourceKind::Memory,
                    range: SourceRange::new(w[0], w[1] as u128),
                    ..EMPTY_SOURCE_RECORD
                })
                .collect();
            assert_eq!(audit_source_coverage(&free, &[], &sources), Ok(()));
            // Move the first record start forward one page: the free-span
            // head is unexplained and the audit must refuse.
            let mut holed = sources.clone();
            holed[0].range.start += PAGE;
            assert!(audit_source_coverage(&free, &[], &holed).is_err());
        }
    }

}
