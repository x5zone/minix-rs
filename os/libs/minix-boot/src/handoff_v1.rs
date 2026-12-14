//! Cross-image handoff wire protocol v1 (`BootHandoffV1`) — layout authority.
//!
//! `[ARCH: C has no cross-image wire; the receiver rebuilds in ``.bss``]`
//!
//! This module defines the **only** authoritative binary shape for data that
//! crosses from a boot surface into a separately linked kernel image. The
//! design rationale lives in `rewrite-notes/01-stage-kernel/01-code-design.md`.
//! The envelope carries its protocol header fields (`magic`/`version`/
//! `size`), `arena_len`, the kernel scalars as fixed-width wire types, the
//! runtime handoff fields patched in after the root switch, and one
//! `byte_len` descriptor per payload partition. Payload addresses are *not*
//! stored: each partition lives at a fixed offset from the arena base, so
//! "points at the wrong partition / overlaps / points into the envelope"
//! are unrepresentable rather than merely rejected.
//!
//! Every type here is `#[repr(C)]` with fixed-width fields; the element sizes
//! and the arena offsets are pinned by compile-time assertions below. The
//! assertions run on every build of every supported target (the design's
//! layout gate: a cross-compile check per target, not a host-only test).
//!
//! Wire types are deliberately separate from the internal semantic types
//! (`KernelInfo`/`MemoryRegion`/`BootModule`/`PlatformDescSource`): the
//! domain model keeps its idiomatic Rust types, and conversion happens only
//! at the controlled-copy boundary.

use crate::memmap_source::{SourceKind, SourceOrigin, SourceRange, SourceRecord};
use core::mem::{align_of, offset_of, size_of};

/// Wire form of one memory-map entry (16 B: base + byte length).
#[repr(C)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct WireMemoryRegion {
    pub base: u64,
    pub len: u64,
}

/// Wire form of one boot module (32 B: fixed 16-byte name slot + start + len).
///
/// The 16-byte slot is a **protocol bound**, not a mirror of any kernel
/// storage width: names are copied strlcpy-style and a longer name is a
/// protocol violation on the producing side (same 15+NUL semantics as C).
#[repr(C)]
#[derive(Clone, Copy)]
pub struct WireBootModule {
    pub name: [u8; 16],
    pub start: u64,
    pub len: u64,
}

/// Wire form of one platform descriptor source (16 B: kind tag + blob length
/// + physical address). The kind is a bare `u32` so no Rust enum
/// representation participates in the protocol. `len = 0` means "unknown
/// length"; readers must then fall back to one 2 MiB piece.
#[repr(C)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct WirePlatformDescSource {
    pub kind: u32,
    pub len: u32,
    pub addr: u64,
}

/// Wire form of one [`crate::memmap_source::SourceRecord`] — 72 bytes.
///
/// The record layer keeps a 128-bit exclusive end so the last page of the
/// address space stays representable; the wire carries that value as two
/// 64-bit halves (`end_hi` is therefore 0 or 1, and the decoder rejects
/// anything else). `a`/`b`/`cut` are the variant payload of the origin:
/// `(node, reg)` for node-derived origins, `(memory_id, 0)` plus `cut` for
/// the derived firmware prefix, and `(entry, 0)` for an MRB entry. The
/// trailing word carries the firmware's own `EFI_MEMORY_DESCRIPTOR.Type`
/// (0 for non-UEFI input); it is part of the current protocol, not a reserved
/// slot.
#[repr(C)]
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct WireSourceRecord {
    pub start: u64,
    pub end_lo: u64,
    pub end_hi: u64,
    pub attribute: u64,
    pub virtual_start: u64,
    pub snapshot: u64,
    pub cut: u64,
    pub id: u16,
    pub local: u16,
    pub a: u16,
    pub b: u16,
    pub kind: u8,
    pub origin_tag: u8,
    pub input_object: u8,
    pub address_domain: u8,
    /// The firmware's own `EFI_MEMORY_DESCRIPTOR.Type`; 0 for non-UEFI input.
    pub raw_type: u32,
}

impl WireSourceRecord {
    /// `SourceKind` tags. Values are protocol constants: never renumber.
    pub const KIND_MEMORY: u8 = 0;
    pub const KIND_FIRMWARE_PREFIX: u8 = 1;
    pub const KIND_MRB_ENTRY: u8 = 2;
    pub const KIND_RESERVED_NO_MAP: u8 = 3;
    pub const KIND_RESERVED_ORDINARY: u8 = 4;
    pub const KIND_RESERVED_REUSABLE: u8 = 5;
    /// A structurally valid descriptor outside both ordinary tables.
    pub const KIND_UEFI_EXCLUDED: u8 = 7;
    // Kind 6 (startup object) is reserved; the startup-object set is not part
    // of the wire.

    /// `SourceOrigin` tags. Values are protocol constants: never renumber.
    pub const ORIGIN_MEMORY_NODE: u8 = 0;
    pub const ORIGIN_FIRMWARE_PREFIX: u8 = 1;
    pub const ORIGIN_MRB_ENTRY: u8 = 2;
    pub const ORIGIN_RESERVED_MEMORY_CHILD: u8 = 3;
    /// The final `GetMemoryMap` snapshot; `a` is the descriptor index.
    pub const ORIGIN_UEFI_DESCRIPTOR: u8 = 4;
    // Origin 5 (startup object) is reserved; it is not part of the wire.

    /// Encode one record. Total: every range the source layer carries is representable
    /// (`start` is 64-bit, `end_exclusive` splits into two halves).
    pub fn encode(record: &SourceRecord) -> Self {
        let kind = match record.kind {
            SourceKind::Memory => Self::KIND_MEMORY,
            SourceKind::FirmwarePrefix => Self::KIND_FIRMWARE_PREFIX,
            SourceKind::MrbEntry => Self::KIND_MRB_ENTRY,
            SourceKind::ReservedNoMap => Self::KIND_RESERVED_NO_MAP,
            SourceKind::ReservedOrdinary => Self::KIND_RESERVED_ORDINARY,
            SourceKind::ReservedReusable => Self::KIND_RESERVED_REUSABLE,
            SourceKind::UefiExcluded => Self::KIND_UEFI_EXCLUDED,
        };
        let (origin_tag, a, b, cut) = match record.origin {
            SourceOrigin::MemoryNode { node, reg } => (Self::ORIGIN_MEMORY_NODE, node, reg, 0),
            SourceOrigin::FirmwarePrefix { memory_id, cut } => {
                (Self::ORIGIN_FIRMWARE_PREFIX, memory_id, 0, cut)
            }
            SourceOrigin::MrbEntry(entry) => (Self::ORIGIN_MRB_ENTRY, entry, 0, 0),
            SourceOrigin::ReservedMemoryChild { node, reg } => {
                (Self::ORIGIN_RESERVED_MEMORY_CHILD, node, reg, 0)
            }
            SourceOrigin::UefiDescriptor { index } => (Self::ORIGIN_UEFI_DESCRIPTOR, index, 0, 0),
        };
        Self {
            start: record.range.start,
            end_lo: record.range.end_exclusive as u64,
            end_hi: (record.range.end_exclusive >> 64) as u64,
            attribute: record.attribute,
            virtual_start: record.virtual_start,
            snapshot: record.snapshot_id,
            cut,
            id: record.id,
            local: record.local_source,
            a,
            b,
            kind,
            origin_tag,
            input_object: record.input_object.tag(),
            address_domain: record.address_domain.tag(),
            raw_type: record.raw_type,
        }
    }

    /// Decode one record. `None` = a tag or an `end_hi` value the encoder
    /// cannot produce, i.e. a corrupted or foreign wire image; the caller
    /// must fail closed rather than guess.
    pub fn decode(self) -> Option<SourceRecord> {
        if self.end_hi > 1 || (self.end_hi == 1 && self.end_lo != 0) {
            return None;
        }
        let input_object = crate::memmap_source::InputObjectId::from_tag(self.input_object)?;
        let address_domain = crate::memmap_source::AddressDomain::from_tag(self.address_domain)?;
        let kind = match self.kind {
            Self::KIND_MEMORY => SourceKind::Memory,
            Self::KIND_FIRMWARE_PREFIX => SourceKind::FirmwarePrefix,
            Self::KIND_MRB_ENTRY => SourceKind::MrbEntry,
            Self::KIND_RESERVED_NO_MAP => SourceKind::ReservedNoMap,
            Self::KIND_RESERVED_ORDINARY => SourceKind::ReservedOrdinary,
            Self::KIND_RESERVED_REUSABLE => SourceKind::ReservedReusable,
            Self::KIND_UEFI_EXCLUDED => SourceKind::UefiExcluded,
            _ => return None,
        };
        let origin = match self.origin_tag {
            Self::ORIGIN_MEMORY_NODE => SourceOrigin::MemoryNode {
                node: self.a,
                reg: self.b,
            },
            Self::ORIGIN_FIRMWARE_PREFIX => SourceOrigin::FirmwarePrefix {
                memory_id: self.a,
                cut: self.cut,
            },
            Self::ORIGIN_MRB_ENTRY => SourceOrigin::MrbEntry(self.a),
            Self::ORIGIN_RESERVED_MEMORY_CHILD => SourceOrigin::ReservedMemoryChild {
                node: self.a,
                reg: self.b,
            },
            Self::ORIGIN_UEFI_DESCRIPTOR => SourceOrigin::UefiDescriptor { index: self.a },
            _ => return None,
        };
        // Reject payload words the encoder leaves at zero, so one record has
        // exactly one wire image (a receiver can compare images).
        let payload_ok = match origin {
            SourceOrigin::FirmwarePrefix { .. } => self.b == 0,
            SourceOrigin::MrbEntry(_) | SourceOrigin::UefiDescriptor { .. } => {
                self.b == 0 && self.cut == 0
            }
            SourceOrigin::MemoryNode { .. } | SourceOrigin::ReservedMemoryChild { .. } => {
                self.cut == 0
            }
        };
        if !payload_ok {
            return None;
        }
        // Canonical wire image: fields the other input class leaves at zero
        // must stay zero, so one record has exactly one encoding.
        match input_object {
            crate::memmap_source::InputObjectId::DtbBootInput => {
                // `raw_type` is deliberately *not* rejected: it carries the
                // firmware's own type word verbatim for any input object
                // (see `round_trips_the_raw_firmware_type_and_accepts_any_value`),
                // so a non-zero value is not a second encoding.
                if self.snapshot != 0 || self.attribute != 0 || self.virtual_start != 0 {
                    return None;
                }
                // A DTB input cannot produce a UEFI descriptor origin, and
                // `UefiExcluded` is defined only for the UEFI memory-map leg.
                if matches!(origin, SourceOrigin::UefiDescriptor { .. })
                    || kind == SourceKind::UefiExcluded
                {
                    return None;
                }
                // `push_source` writes DTB records with local == id.
                if self.local != self.id {
                    return None;
                }
            }
            crate::memmap_source::InputObjectId::UefiMemoryMap => {
                // `a` carries the descriptor / object index (origin payload);
                // the explicit local source id must agree with it, and only the
                // DTB-only words may stay zero.
                if self.local != self.a || self.id != self.local {
                    return None;
                }
                if !matches!(origin, SourceOrigin::UefiDescriptor { .. }) {
                    return None;
                }
            }
        }
        // A record in a non-physical address domain is provenance only; it
        // must not be constructible as an ordinary source that a physical
        // projection could lean on.
        if address_domain != crate::memmap_source::AddressDomain::Physical
            && kind != SourceKind::UefiExcluded
        {
            return None;
        }
        Some(SourceRecord {
            id: self.local_source,
            kind,
            origin,
            range: SourceRange::new(
                self.start,
                self.end_lo as u128 | ((self.end_hi as u128) << 64),
            ),
            input_object,
            local_source: self.local,
            snapshot_id: self.snapshot,
            attribute: self.attribute,
            virtual_start: self.virtual_start,
            address_domain,
            raw_type: self.raw_type,
        })
    }
}

/// Protocol magic for the v1 envelope ("MNXH" in little-endian bytes).
pub const BOOT_HANDOFF_V1_MAGIC: u32 = 0x4D4E_5848;

/// Protocol version of the envelope defined in this module.
///
/// The version is compared exactly, not as a minimum: a receiver built for a
/// different layout must reject the arena in both directions, because a
/// newer layout can drop fields that a superset check would still accept.
///
/// This version's layout: a 128-byte envelope; the wire carries the
/// memory-map pair, boot modules, platform sources and the param buffer,
/// followed by the source-record partition. The three derived scalars
/// (`user_sp`, `kern_stack_top`, `syscall_entry`), the startup-object
/// partition, and the `freepde_start` / `bootstrap_start` /
/// `bootstrap_len` scalars are not on the wire: every producer would write
/// `USER_STACK_TOP` / `kern_virt_base + kern_size` / `kern_virt_base` for the
/// first three, the narrowed GET_KINFO payload has no `freepde_start` (the
/// Rust VM never borrows page-directory slots), and the Rust port has no
/// bootstrap reclaim.
pub const BOOT_HANDOFF_V1_VERSION: u32 = 10;

/// The handoff envelope. Lives at the start of the handoff arena; the
/// runtime fields (`root_page`, bump triple) are patched in place after the
/// root switch, everything else is filled before `ExitBootServices`.
///
/// `size` is the size of *this struct* (the design pins that meaning);
/// `arena_len` is the whole arena capacity (`ARENA_CAP`), validated by the
/// receiver.
#[repr(C)]
#[derive(Clone, Copy)]
pub struct BootHandoffV1 {
    // ── protocol header ──
    pub magic: u32,
    pub version: u32,
    pub size: u32,
    /// The RAM authority of the sending leg: 0 = boot DTB, 1 = UEFI memory
    /// map. The receiver refuses any other value; a declared authority with
    /// no records fails closed (no fallback to the other input).
    pub ram_authority: u32,
    pub arena_len: u64,
    // ── kernel scalars (fixed-width wire forms) ──
    pub kern_virt_base: u64,
    pub kern_phys_base: u64,
    pub kern_size: u64,
    // ── runtime handoff fields (patched after the root switch) ──
    pub root_page: u64,
    pub bump_base: u64,
    pub bump_next: u64,
    pub bump_end: u64,
    // ── payload partition descriptors (byte lengths only) ──
    pub memmap_byte_len: u64,
    pub reserved_regions_byte_len: u64,
    pub boot_modules_byte_len: u64,
    pub platform_sources_byte_len: u64,
    pub param_buf_byte_len: u64,
    pub sources_byte_len: u64,
}

/// Envelope field offsets, derived from the struct itself.
///
/// Writer and reader both use these constants; a field rename/reorder changes
/// the `offset_of!` result, so neither side can keep a stale bare number.
pub mod envelope_offsets {
    use super::BootHandoffV1;
    use core::mem::offset_of;

    pub const MAGIC: usize = offset_of!(BootHandoffV1, magic);
    pub const VERSION: usize = offset_of!(BootHandoffV1, version);
    pub const SIZE: usize = offset_of!(BootHandoffV1, size);
    pub const RAM_AUTHORITY: usize = offset_of!(BootHandoffV1, ram_authority);
    pub const ARENA_LEN: usize = offset_of!(BootHandoffV1, arena_len);
    pub const KERN_VIRT_BASE: usize = offset_of!(BootHandoffV1, kern_virt_base);
    pub const KERN_PHYS_BASE: usize = offset_of!(BootHandoffV1, kern_phys_base);
    pub const KERN_SIZE: usize = offset_of!(BootHandoffV1, kern_size);
    pub const ROOT_PAGE: usize = offset_of!(BootHandoffV1, root_page);
    pub const BUMP_BASE: usize = offset_of!(BootHandoffV1, bump_base);
    pub const BUMP_NEXT: usize = offset_of!(BootHandoffV1, bump_next);
    pub const BUMP_END: usize = offset_of!(BootHandoffV1, bump_end);
    pub const MEMMAP_BYTE_LEN: usize = offset_of!(BootHandoffV1, memmap_byte_len);
    pub const RESERVED_BYTE_LEN: usize = offset_of!(BootHandoffV1, reserved_regions_byte_len);
    pub const MODULES_BYTE_LEN: usize = offset_of!(BootHandoffV1, boot_modules_byte_len);
    pub const PLATFORM_BYTE_LEN: usize = offset_of!(BootHandoffV1, platform_sources_byte_len);
    pub const PARAM_BYTE_LEN: usize = offset_of!(BootHandoffV1, param_buf_byte_len);
    pub const SOURCES_BYTE_LEN: usize = offset_of!(BootHandoffV1, sources_byte_len);
}

// ── arena layout (fixed offsets, compile-time arithmetic) ────────────────

/// Envelope budget (the envelope itself must fit; 256 B is the design budget).
pub const ENVELOPE_CAP: usize = 256;

/// Wire partition capacities, in elements (`128×16 + 256×16 + 12×32 + 4×16
/// + 1024 = 7616` bytes).
/// 128 and 256 are explicit cap choices that fail closed at classification
/// time; they are not derived from `MAX_MAP_DESCRIPTORS`. Kept in lockstep
/// with the kernel landing store by a compile-time equality in
/// `os/kernel/src/globals.rs`.
pub const WIRE_MEMMAP_CAP: usize = 128;
pub const WIRE_RESERVED_CAP: usize = 256;
pub const WIRE_MODULE_CAP: usize = 12;
pub const WIRE_PLATFORM_CAP: usize = 4;
pub const WIRE_PARAM_CAP: usize = 1024;
/// Source records carried across the hop.
///
/// The bound is additive, not either/or: an aarch64 UEFI boot has both the
/// final `GetMemoryMap` descriptors (at most `MAX_MAP_DESCRIPTORS = 256`) and
/// the configuration-table DTB's own records (at most 40 = `/memory` 8 +
/// declared reservations 8 + MRB 16 + firmware prefixes 8). 256 + 40 = 296.
pub const WIRE_SOURCES_CAP: usize = 296;
/// Wire size of one [`WireSourceRecord`].
pub const WIRE_SOURCE_RECORD_SIZE: usize = 72;

/// Wire partition offsets from the arena base.
pub const WIRE_OFFSET: usize = ENVELOPE_CAP;
pub const WIRE_MEMMAP_OFFSET: usize = WIRE_OFFSET;
pub const WIRE_RESERVED_OFFSET: usize = WIRE_MEMMAP_OFFSET + WIRE_MEMMAP_CAP * 16;
pub const WIRE_MODULES_OFFSET: usize = WIRE_RESERVED_OFFSET + WIRE_RESERVED_CAP * 16;
pub const WIRE_PLATFORM_OFFSET: usize = WIRE_MODULES_OFFSET + WIRE_MODULE_CAP * 32;
pub const WIRE_PARAM_OFFSET: usize = WIRE_PLATFORM_OFFSET + WIRE_PLATFORM_CAP * 16;
pub const WIRE_END: usize = WIRE_PARAM_OFFSET + WIRE_PARAM_CAP;

/// Source-record partition: follows the wire payload directly. The sender's
/// semantic tables live in its own `BootStorage`, so the arena
/// carries no second representation of the map.
pub const WIRE_SOURCES_OFFSET: usize = WIRE_END;
pub const WIRE_SOURCES_END: usize =
    WIRE_SOURCES_OFFSET + WIRE_SOURCES_CAP * WIRE_SOURCE_RECORD_SIZE;

/// Whole-arena capacity: 8 pages (32 KiB) — envelope + wire payload up to
/// `WIRE_END` and the 296-slot memory-source partition; 3584 bytes of design
/// spare remain after `WIRE_SOURCES_END` (32768 − 29184). The spare is
/// design headroom; the current layout fills seven pages plus the first
/// 512 bytes of the eighth.
pub const ARENA_CAP: usize = 8 * 4096;

// ── layout gate ──────────────────────────────────────────────────────────

const _: () = {
    // Element shapes.
    assert!(size_of::<WireMemoryRegion>() == 16);
    assert!(align_of::<WireMemoryRegion>() == 8);
    assert!(size_of::<WireBootModule>() == 32);
    assert!(align_of::<WireBootModule>() == 8);
    assert!(size_of::<WirePlatformDescSource>() == 16);
    assert!(align_of::<WirePlatformDescSource>() == 8);
    assert!(size_of::<WireSourceRecord>() == WIRE_SOURCE_RECORD_SIZE);
    assert!(align_of::<WireSourceRecord>() == 8);
    assert!(offset_of!(WireSourceRecord, start) == 0);
    assert!(offset_of!(WireSourceRecord, end_lo) == 8);
    assert!(offset_of!(WireSourceRecord, end_hi) == 16);
    assert!(offset_of!(WireSourceRecord, attribute) == 24);
    assert!(offset_of!(WireSourceRecord, virtual_start) == 32);
    assert!(offset_of!(WireSourceRecord, snapshot) == 40);
    assert!(offset_of!(WireSourceRecord, cut) == 48);
    assert!(offset_of!(WireSourceRecord, id) == 56);
    assert!(offset_of!(WireSourceRecord, local) == 58);
    assert!(offset_of!(WireSourceRecord, a) == 60);
    assert!(offset_of!(WireSourceRecord, b) == 62);
    assert!(offset_of!(WireSourceRecord, kind) == 64);
    assert!(offset_of!(WireSourceRecord, origin_tag) == 65);
    assert!(offset_of!(WireSourceRecord, input_object) == 66);
    assert!(offset_of!(WireSourceRecord, address_domain) == 67);
    assert!(offset_of!(WireSourceRecord, raw_type) == 68);

    // Envelope: fits the budget, 8-byte aligned, key offsets pinned.
    assert!(size_of::<BootHandoffV1>() == 128);
    assert!(align_of::<BootHandoffV1>() == 8);
    assert!(size_of::<BootHandoffV1>() <= ENVELOPE_CAP);
    assert!(offset_of!(BootHandoffV1, magic) == 0);
    assert!(offset_of!(BootHandoffV1, version) == 4);
    assert!(offset_of!(BootHandoffV1, ram_authority) == 12);
    assert!(offset_of!(BootHandoffV1, size) == 8);
    assert!(offset_of!(BootHandoffV1, arena_len) == 16);
    assert!(offset_of!(BootHandoffV1, kern_virt_base) == 24);
    assert!(offset_of!(BootHandoffV1, kern_phys_base) == 32);
    assert!(offset_of!(BootHandoffV1, kern_size) == 40);
    assert!(offset_of!(BootHandoffV1, bump_base) == 56);
    assert!(offset_of!(BootHandoffV1, bump_next) == 64);
    assert!(offset_of!(BootHandoffV1, root_page) == 48);
    assert!(offset_of!(BootHandoffV1, bump_end) == 72);
    assert!(offset_of!(BootHandoffV1, memmap_byte_len) == 80);
    assert!(offset_of!(BootHandoffV1, reserved_regions_byte_len) == 88);
    assert!(offset_of!(BootHandoffV1, boot_modules_byte_len) == 96);
    assert!(offset_of!(BootHandoffV1, platform_sources_byte_len) == 104);
    assert!(offset_of!(BootHandoffV1, param_buf_byte_len) == 112);
    assert!(offset_of!(BootHandoffV1, sources_byte_len) == 120);

    // Arena partitions: element-aligned, disjoint, exact, and fitting the cap.
    assert!(WIRE_MEMMAP_OFFSET.is_multiple_of(align_of::<WireMemoryRegion>()));
    assert!(WIRE_RESERVED_OFFSET.is_multiple_of(align_of::<WireMemoryRegion>()));
    assert!(WIRE_MODULES_OFFSET.is_multiple_of(align_of::<WireBootModule>()));
    assert!(WIRE_PLATFORM_OFFSET.is_multiple_of(align_of::<WirePlatformDescSource>()));
    assert!(WIRE_PARAM_OFFSET == 6848);
    assert!(WIRE_END == 7872);
    assert!(WIRE_SOURCES_OFFSET.is_multiple_of(align_of::<WireSourceRecord>()));
    assert!(WIRE_SOURCES_OFFSET == WIRE_END);
    assert!(WIRE_SOURCES_END == 29184);
    assert!(WIRE_SOURCES_END <= ARENA_CAP);
    assert!(ARENA_CAP.is_multiple_of(4096));
};

#[cfg(test)]
mod tests {
    use super::*;
    use crate::memmap_source::{
        AddressDomain, InputObjectId, SourceKind, SourceOrigin, SourceRange, SourceRecord,
    };

    fn valid_record() -> SourceRecord {
        SourceRecord {
            id: 1,
            kind: SourceKind::Memory,
            origin: SourceOrigin::MemoryNode { node: 0, reg: 0 },
            range: SourceRange::new(0x10_0000, 0x20_0000),
            input_object: InputObjectId::DtbBootInput,
            local_source: 1,
            snapshot_id: 0,
            attribute: 0,
            virtual_start: 0,
            address_domain: AddressDomain::Physical,
            raw_type: 0,
        }
    }

    /// The wire tag values are a protocol: each constant is pinned so a swap is
    /// caught even if both directions of a round-trip stay consistent.
    #[test]
    fn wire_tag_constants_are_pinned() {
        // The envelope header itself is protocol: a bumped version or a
        // mistyped magic must fail here, not only on a cross-image boot.
        assert_eq!(BOOT_HANDOFF_V1_MAGIC, 0x4D4E_5848);
        assert_eq!(BOOT_HANDOFF_V1_VERSION, 10);
        assert_eq!(WireSourceRecord::KIND_MEMORY, 0);
        assert_eq!(WireSourceRecord::KIND_FIRMWARE_PREFIX, 1);
        assert_eq!(WireSourceRecord::KIND_MRB_ENTRY, 2);
        assert_eq!(WireSourceRecord::KIND_RESERVED_NO_MAP, 3);
        assert_eq!(WireSourceRecord::KIND_RESERVED_ORDINARY, 4);
        assert_eq!(WireSourceRecord::KIND_RESERVED_REUSABLE, 5);
        assert_eq!(WireSourceRecord::KIND_UEFI_EXCLUDED, 7);
        assert_eq!(WireSourceRecord::ORIGIN_MEMORY_NODE, 0);
        assert_eq!(WireSourceRecord::ORIGIN_FIRMWARE_PREFIX, 1);
        assert_eq!(WireSourceRecord::ORIGIN_MRB_ENTRY, 2);
        assert_eq!(WireSourceRecord::ORIGIN_RESERVED_MEMORY_CHILD, 3);
        assert_eq!(WireSourceRecord::ORIGIN_UEFI_DESCRIPTOR, 4);
        // The other two tag families travel in the same records: a shifted
        // tag is a silent mis-attribution of provenance, so both directions
        // are pinned here.
        assert_eq!(InputObjectId::DtbBootInput.tag(), 0);
        assert_eq!(InputObjectId::UefiMemoryMap.tag(), 1);
        assert_eq!(InputObjectId::from_tag(0), Some(InputObjectId::DtbBootInput));
        assert_eq!(InputObjectId::from_tag(1), Some(InputObjectId::UefiMemoryMap));
        assert_eq!(InputObjectId::from_tag(2), None);
        assert_eq!(AddressDomain::Physical.tag(), 0);
        assert_eq!(AddressDomain::Virtual.tag(), 1);
        assert_eq!(AddressDomain::UefiMmioPortSpace.tag(), 2);
        assert_eq!(AddressDomain::from_tag(0), Some(AddressDomain::Physical));
        assert_eq!(AddressDomain::from_tag(1), Some(AddressDomain::Virtual));
        assert_eq!(
            AddressDomain::from_tag(2),
            Some(AddressDomain::UefiMmioPortSpace)
        );
        assert_eq!(AddressDomain::from_tag(3), None);
    }

    /// Every `SourceKind` and every `SourceOrigin` must survive encode→decode.
    /// Two kinds sharing a tag constant would lose their identity on the wire
    /// (a swapped `MrbEntry` tag mis-attributes provenance), so each one is
    /// round-tripped individually.
    #[test]
    fn source_kind_and_origin_tags_are_pinned_to_wire_values() {
        for (kind, tag) in [
            (SourceKind::Memory, WireSourceRecord::KIND_MEMORY),
            (SourceKind::FirmwarePrefix, WireSourceRecord::KIND_FIRMWARE_PREFIX),
            (SourceKind::MrbEntry, WireSourceRecord::KIND_MRB_ENTRY),
            (SourceKind::ReservedNoMap, WireSourceRecord::KIND_RESERVED_NO_MAP),
            (SourceKind::ReservedOrdinary, WireSourceRecord::KIND_RESERVED_ORDINARY),
            (SourceKind::ReservedReusable, WireSourceRecord::KIND_RESERVED_REUSABLE),
            (SourceKind::UefiExcluded, WireSourceRecord::KIND_UEFI_EXCLUDED),
        ] {
            let mut record = valid_record();
            record.kind = kind;
            if kind == SourceKind::UefiExcluded {
                record.input_object = InputObjectId::UefiMemoryMap;
                record.origin = SourceOrigin::UefiDescriptor { index: 0 };
            }
            assert_eq!(WireSourceRecord::encode(&record).kind, tag, "{kind:?}");
        }
        for (origin, tag) in [
            (SourceOrigin::MemoryNode { node: 0, reg: 0 }, WireSourceRecord::ORIGIN_MEMORY_NODE),
            (
                SourceOrigin::FirmwarePrefix { memory_id: 0, cut: 0 },
                WireSourceRecord::ORIGIN_FIRMWARE_PREFIX,
            ),
            (SourceOrigin::MrbEntry(0), WireSourceRecord::ORIGIN_MRB_ENTRY),
            (
                SourceOrigin::ReservedMemoryChild { node: 0, reg: 0 },
                WireSourceRecord::ORIGIN_RESERVED_MEMORY_CHILD,
            ),
            (SourceOrigin::UefiDescriptor { index: 0 }, WireSourceRecord::ORIGIN_UEFI_DESCRIPTOR),
        ] {
            let mut record = valid_record();
            if matches!(origin, SourceOrigin::UefiDescriptor { .. }) {
                record.input_object = InputObjectId::UefiMemoryMap;
            }
            record.origin = origin;
            assert_eq!(WireSourceRecord::encode(&record).origin_tag, tag, "{origin:?}");
        }
    }

    #[test]
    fn every_source_kind_and_origin_round_trips() {
        let kinds = [
            SourceKind::Memory,
            SourceKind::FirmwarePrefix,
            SourceKind::MrbEntry,
            SourceKind::ReservedNoMap,
            SourceKind::ReservedOrdinary,
            SourceKind::ReservedReusable,
            SourceKind::UefiExcluded,
        ];
        let origins = [
            SourceOrigin::MemoryNode { node: 3, reg: 1 },
            SourceOrigin::FirmwarePrefix { memory_id: 2, cut: 0x1000 },
            SourceOrigin::MrbEntry(7),
            SourceOrigin::ReservedMemoryChild { node: 5, reg: 2 },
            SourceOrigin::UefiDescriptor { index: 9 },
        ];
        for kind in kinds.iter().copied().filter(|k| *k != SourceKind::UefiExcluded) {
            for origin in &origins[..4] {
                let record = SourceRecord { kind, origin: *origin, ..valid_record() };
                let wire = WireSourceRecord::encode(&record);
                let decoded = wire
                    .decode()
                    .unwrap_or_else(|| panic!("{kind:?}/{origin:?} must decode"));
                assert_eq!(decoded.kind, kind, "kind tag round-trip: {kind:?}");
                assert_eq!(decoded.origin, *origin, "origin tag round-trip: {origin:?}");
            }
        }
        for kind in kinds {
            let record = SourceRecord {
                kind,
                input_object: InputObjectId::UefiMemoryMap,
                origin: SourceOrigin::UefiDescriptor { index: 9 },
                local_source: 9,
                ..valid_record()
            };
            let wire = WireSourceRecord::encode(&record);
            let decoded = wire
                .decode()
                .unwrap_or_else(|| panic!("{kind:?}/UefiDescriptor/9 must decode"));
            assert_eq!(decoded.kind, kind, "UEFI kind tag round-trip: {kind:?}");
        }
    }


    #[test]
    fn arena_partition_arithmetic_matches_the_design() {
        // Each cap is pinned on its own: the two memory tables have different
        // element counts, and a swap keeps the 7616-byte total unchanged, so
        // the total alone would not notice it.
        assert_eq!(WIRE_MEMMAP_CAP, 128);
        assert_eq!(WIRE_RESERVED_CAP, 256);
        assert_eq!(WIRE_MEMMAP_OFFSET, 256);
        assert_eq!(WIRE_RESERVED_OFFSET, 256 + 128 * 16);
        assert_eq!(WIRE_MODULES_OFFSET, WIRE_RESERVED_OFFSET + 256 * 16);
        // 128×16 + 256×16 + 12×32 + 4×16 + 1024 = 7616 wire bytes.
        assert_eq!(WIRE_END - WIRE_OFFSET, 7616);
        // The wires are the only map representation in the arena; the
        // source partition starts immediately after the payload.
        assert_eq!(WIRE_SOURCES_OFFSET, WIRE_END);
        assert_eq!(WIRE_SOURCES_END, 29184);
        // Envelope + wire + sources = 29184; the eight-page arena leaves
        // 3584 bytes of design spare.
        assert_eq!(ARENA_CAP - WIRE_SOURCES_END, 3584);
    }

    /// A range whose end crosses 2^64 must survive encode→decode: `end_hi`
    /// carries the top bit, and dropping it would silently turn a top-page
    /// record into a 64-bit end. Other fields are nonzero so a field swap
    /// in either direction is visible too.
    #[test]
    fn wire_source_record_round_trips_a_128_bit_end() {
        let record = SourceRecord {
            range: SourceRange::new(0xffff_ffff_ffff_f000, 1u128 << 64),
            input_object: InputObjectId::UefiMemoryMap,
            origin: SourceOrigin::UefiDescriptor { index: 0 },
            local_source: 0,
            attribute: 0x11,
            virtual_start: 0x22,
            snapshot_id: 0x33,
            raw_type: 0x44,
            ..valid_record()
        };
        let wire = WireSourceRecord::encode(&record);
        assert_eq!((wire.end_hi, wire.end_lo), (1, 0));
        let decoded = wire.decode().expect("canonical 128-bit end must decode");
        assert_eq!(decoded.range.start, record.range.start);
        assert_eq!(decoded.range.end_exclusive, record.range.end_exclusive);
        assert_eq!(decoded.attribute, record.attribute);
        assert_eq!(decoded.virtual_start, record.virtual_start);
        assert_eq!(decoded.snapshot_id, record.snapshot_id);
        assert_eq!(decoded.raw_type, record.raw_type);
    }

    #[test]
    fn wire_source_decode_rejects_noncanonical_images() {
        let base = WireSourceRecord::encode(&valid_record());
        assert!(base.decode().is_some());

        let mut w = base;
        w.end_hi = 2;
        assert!(w.decode().is_none());
        let mut w = base;
        w.end_hi = 1;
        w.end_lo = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.input_object = 0xFF;
        assert!(w.decode().is_none());
        let mut w = base;
        w.address_domain = 0xFF;
        assert!(w.decode().is_none());
        let mut w = base;
        w.kind = 6;
        assert!(w.decode().is_none());
        let mut w = base;
        w.origin_tag = 5;
        assert!(w.decode().is_none());

        // Origin payload words the encoder leaves at zero must stay zero.
        let mut w = base;
        w.origin_tag = WireSourceRecord::ORIGIN_FIRMWARE_PREFIX;
        w.b = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.origin_tag = WireSourceRecord::ORIGIN_MRB_ENTRY;
        w.b = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.origin_tag = WireSourceRecord::ORIGIN_MRB_ENTRY;
        w.cut = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.cut = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.origin_tag = WireSourceRecord::ORIGIN_RESERVED_MEMORY_CHILD;
        w.cut = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.origin_tag = WireSourceRecord::ORIGIN_UEFI_DESCRIPTOR;
        w.b = 1;
        assert!(w.decode().is_none());

        // DTB-only canonical zero words.
        let mut w = base;
        w.snapshot = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.attribute = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.virtual_start = 1;
        assert!(w.decode().is_none());
        let mut w = base;
        w.local = w.id.wrapping_add(1);
        assert!(w.decode().is_none());

        // UEFI canonical form: cut/b zero and local == a.
        let uefi = WireSourceRecord::encode(&SourceRecord {
            input_object: InputObjectId::UefiMemoryMap,
            address_domain: AddressDomain::Physical,
            kind: SourceKind::Memory,
            origin: SourceOrigin::UefiDescriptor { index: 3 },
            local_source: 3,
            snapshot_id: 7,
            raw_type: 6,
            ..valid_record()
        });
        assert!(uefi.decode().is_some());
        let mut w = uefi;
        w.local = 4;
        assert!(w.decode().is_none());
        let mut w = uefi;
        w.cut = 1;
        assert!(w.decode().is_none());
        let mut w = uefi;
        w.b = 1;
        assert!(w.decode().is_none());

        // A non-physical record is provenance only; only `UefiExcluded` may
        // carry that domain.
        let mut w = base;
        w.address_domain = AddressDomain::Virtual.tag();
        assert!(w.decode().is_none());
        let uefi_excluded = WireSourceRecord::encode(&SourceRecord {
            input_object: InputObjectId::UefiMemoryMap,
            address_domain: AddressDomain::Virtual,
            kind: SourceKind::UefiExcluded,
            origin: SourceOrigin::UefiDescriptor { index: 0 },
            local_source: 0,
            ..valid_record()
        });
        assert!(uefi_excluded.decode().is_some());

        // Input object and origin/kind must agree with what a producer can emit.
        let w = WireSourceRecord::encode(&SourceRecord {
            origin: SourceOrigin::UefiDescriptor { index: 0 },
            ..valid_record()
        });
        assert!(w.decode().is_none());
        let w = WireSourceRecord::encode(&SourceRecord {
            input_object: InputObjectId::UefiMemoryMap,
            local_source: 0,
            ..valid_record()
        });
        assert!(w.decode().is_none());
        let w = WireSourceRecord::encode(&SourceRecord {
            kind: SourceKind::UefiExcluded,
            ..valid_record()
        });
        assert!(w.decode().is_none());
    }

    fn round_trip_bytes<T: Copy>(value: &T) -> T {
        let mut bytes = [0u8; 256];
        let n = size_of::<T>();
        assert!(n <= bytes.len());
        unsafe {
            core::ptr::copy_nonoverlapping(
                (value as *const T).cast::<u8>(),
                bytes.as_mut_ptr(),
                n,
            );
            core::ptr::read_unaligned(bytes.as_ptr().cast::<T>())
        }
    }

    #[test]
    fn di1_wire_plain_fixed_width_round_trip_guard() {
        // Wire types are fixed-width scalar/byte-array containers only.
        // The guard is the fixed size of each type plus the byte round-trips
        // below. A `Copy` bound would prove nothing (pointers are `Copy`), so
        // the pointer check here is a size one: every field must add up to the
        // pinned width below, and no width leaves room for a fat pointer.

        assert_eq!(size_of::<WireMemoryRegion>(), 16);
        assert_eq!(size_of::<WireBootModule>(), 32);
        assert_eq!(size_of::<WirePlatformDescSource>(), 16);
        assert_eq!(size_of::<BootHandoffV1>(), 128);
        assert_eq!(size_of::<WireSourceRecord>(), 72);

        let region = WireMemoryRegion { base: 0x1000, len: 0x2000 };
        let region2 = round_trip_bytes(&region);
        assert_eq!(region2.base, 0x1000);
        assert_eq!(region2.len, 0x2000);

        let module = WireBootModule {
            start: 0x3000,
            len: 0x400,
            name: *b"pm\0\0\0\0\0\0\0\0\0\0\0\0\0\0",
        };
        let module2 = round_trip_bytes(&module);
        assert_eq!(module2.start, 0x3000);
        assert_eq!(module2.len, 0x400);
        assert_eq!(&module2.name[..3], b"pm\0");

        let plat = WirePlatformDescSource { kind: 1, len: 64, addr: 0x5000 };
        let plat2 = round_trip_bytes(&plat);
        assert_eq!(plat2.kind, 1);
        assert_eq!(plat2.len, 64);
        assert_eq!(plat2.addr, 0x5000);

        let src = WireSourceRecord::encode(&valid_record());
        let src2 = round_trip_bytes(&src);
        assert_eq!(src2.decode(), src.decode());
    }

    #[test]
    fn di1_full_handoff_frame_round_trip() {
        // A complete BootHandoffV1 frame round-trips as fixed-width
        // integer fields and partition byte lengths.
        let frame = BootHandoffV1 {
            magic: BOOT_HANDOFF_V1_MAGIC,
            version: BOOT_HANDOFF_V1_VERSION,
            size: size_of::<BootHandoffV1>() as u32,
            ram_authority: 1,
            arena_len: ARENA_CAP as u64,
            kern_virt_base: 0xffff_8000_0000_0000,
            kern_phys_base: 0x0010_0000,
            kern_size: 0x20_0000,
            root_page: 0x4000,
            bump_base: 0x8000,
            bump_next: 0x9000,
            bump_end: 0x1_0000,
            memmap_byte_len: 2 * size_of::<WireMemoryRegion>() as u64,
            reserved_regions_byte_len: size_of::<WireMemoryRegion>() as u64,
            boot_modules_byte_len: size_of::<WireBootModule>() as u64,
            platform_sources_byte_len: size_of::<WirePlatformDescSource>() as u64,
            param_buf_byte_len: 5,
            sources_byte_len: size_of::<WireSourceRecord>() as u64,
        };
        let frame2 = round_trip_bytes(&frame);
        assert_eq!(frame2.magic, BOOT_HANDOFF_V1_MAGIC);
        assert_eq!(frame2.version, BOOT_HANDOFF_V1_VERSION);
        assert_eq!(frame2.size, size_of::<BootHandoffV1>() as u32);
        assert_eq!(frame2.ram_authority, 1);
        assert_eq!(frame2.arena_len, ARENA_CAP as u64);
        assert_eq!(frame2.kern_virt_base, 0xffff_8000_0000_0000);
        assert_eq!(frame2.kern_phys_base, 0x0010_0000);
        assert_eq!(frame2.kern_size, 0x20_0000);
        assert_eq!(frame2.root_page, 0x4000);
        assert_eq!(frame2.bump_base, 0x8000);
        assert_eq!(frame2.bump_next, 0x9000);
        assert_eq!(frame2.bump_end, 0x1_0000);
        assert_eq!(frame2.memmap_byte_len, 32);
        assert_eq!(frame2.reserved_regions_byte_len, 16);
        assert_eq!(frame2.boot_modules_byte_len, 32);
        assert_eq!(frame2.platform_sources_byte_len, 16);
        assert_eq!(frame2.param_buf_byte_len, 5);
        assert_eq!(frame2.sources_byte_len, 72);

        // Partition boundary samples round-trip at fixed offsets in an arena.
        let mut arena = [0u8; ARENA_CAP];
        unsafe {
            core::ptr::write_unaligned(arena.as_mut_ptr().cast::<BootHandoffV1>(), frame2);
        }
        let mem = WireMemoryRegion { base: 0x1000, len: 0x2000 };
        let reserved = WireMemoryRegion { base: 0x8000, len: 0x1000 };
        let module = WireBootModule { start: 0x3000, len: 0x400, name: *b"pm\0\0\0\0\0\0\0\0\0\0\0\0\0\0" };
        let plat = WirePlatformDescSource { kind: 2, len: 0, addr: 0x9000 };
        let src = WireSourceRecord::encode(&valid_record());
        unsafe {
            core::ptr::write_unaligned(arena[WIRE_MEMMAP_OFFSET..].as_mut_ptr().cast::<WireMemoryRegion>(), mem);
            core::ptr::write_unaligned(arena[WIRE_RESERVED_OFFSET..].as_mut_ptr().cast::<WireMemoryRegion>(), reserved);
            core::ptr::write_unaligned(arena[WIRE_MODULES_OFFSET..].as_mut_ptr().cast::<WireBootModule>(), module);
            core::ptr::write_unaligned(arena[WIRE_PLATFORM_OFFSET..].as_mut_ptr().cast::<WirePlatformDescSource>(), plat);
            core::ptr::write_unaligned(arena[WIRE_SOURCES_OFFSET..].as_mut_ptr().cast::<WireSourceRecord>(), src);
        }
        let mem2 = unsafe { core::ptr::read_unaligned(arena[WIRE_MEMMAP_OFFSET..].as_ptr().cast::<WireMemoryRegion>()) };
        let reserved2 = unsafe { core::ptr::read_unaligned(arena[WIRE_RESERVED_OFFSET..].as_ptr().cast::<WireMemoryRegion>()) };
        let module2 = unsafe { core::ptr::read_unaligned(arena[WIRE_MODULES_OFFSET..].as_ptr().cast::<WireBootModule>()) };
        let plat2 = unsafe { core::ptr::read_unaligned(arena[WIRE_PLATFORM_OFFSET..].as_ptr().cast::<WirePlatformDescSource>()) };
        let src2 = unsafe { core::ptr::read_unaligned(arena[WIRE_SOURCES_OFFSET..].as_ptr().cast::<WireSourceRecord>()) };
        assert_eq!(mem2.base, 0x1000);
        assert_eq!(mem2.len, 0x2000);
        assert_eq!(reserved2.base, 0x8000);
        assert_eq!(reserved2.len, 0x1000);
        assert_eq!(&module2.name[..3], b"pm\0");
        assert_eq!(plat2.kind, 2);
        assert_eq!(plat2.addr, 0x9000);
        assert_eq!(src2.decode(), src.decode());
        assert!(WIRE_SOURCES_END <= ARENA_CAP);
    }
}

