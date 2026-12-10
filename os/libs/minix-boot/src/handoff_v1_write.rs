//! Producer side of the v1 cross-image handoff protocol.
//!
//! A [`Serializer`] owns a caller-provided arena (`&mut [u8]`) and writes the
//! v1 wire image into it at the fixed offsets from [`crate::handoff_v1`]:
//! envelope first, then the wire partition (memmap / reserved regions / boot
//! modules / platform sources / param bytes) and the independent record
//! partition (`write_sources` for the provenance records). The wire is the
//! only map representation in the arena; the sender's semantic
//! tables live in its own `BootStorage` and the receiver decodes the wire into
//! its own `.bss`.
//!
//! The arena is a plain byte slice here on purpose: the boot legs construct it
//! from their `AllocatePages` result (the only `unsafe` step, documented at
//! the leg), while host tests exercise the exact same serializer against a
//! stack buffer. Byte order is pinned little-endian by the protocol.
//!
//! Timing (design §1.5 (6).5): the envelope and all non-memory-map payloads
//! are written before `ExitBootServices`; memory-map entries are pushed from
//! the EBS pairing loop; the runtime fields (`root_page`, bump triple) are
//! patched in place after the root switch.

use crate::boot_storage::BootReport;
use crate::handoff_v1::{
    ARENA_CAP, BOOT_HANDOFF_V1_MAGIC, BOOT_HANDOFF_V1_VERSION, BootHandoffV1, WIRE_MEMMAP_CAP,
    WIRE_MEMMAP_OFFSET, WIRE_MODULE_CAP, WIRE_MODULES_OFFSET, WIRE_PARAM_CAP, WIRE_PARAM_OFFSET,
    WIRE_PLATFORM_CAP, WIRE_PLATFORM_OFFSET, WIRE_RESERVED_CAP, WIRE_RESERVED_OFFSET,
    WIRE_SOURCE_RECORD_SIZE, WIRE_SOURCES_CAP, WIRE_SOURCES_END, WIRE_SOURCES_OFFSET,
    WireSourceRecord,
};
use crate::kernel_info::{BootModule, KernelInfo, MemoryRegion};
use crate::memmap_source::SourceRecord;
use crate::platform::PlatformDescSource;
use core::mem::size_of;

/// Errors the producer can report. All of them are fail-fast: the sender is
/// the only party that can still print, and an over-capacity payload is a
/// build/contract bug rather than something to truncate.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum HandoffV1WriteError {
    /// The supplied buffer is smaller than [`ARENA_CAP`].
    ArenaTooSmall,
    /// More memory-map entries than the wire partition can hold.
    TooManyMemmap,
    /// More reserved regions than the wire partition can hold.
    TooManyReservedRegions,
    /// More boot modules than the wire partition can hold.
    TooManyBootModules,
    /// More platform sources than the wire partition can hold.
    TooManyPlatformSources,
    /// A module name does not fit the 15-byte + NUL protocol slot.
    ModuleNameTooLong,
    /// `param_buf` bytes exceed the 1024-byte protocol capacity.
    ParamTooLong,
    /// More memory-map source records than the wire partition can hold.
    TooManySourceRecords,
}

/// Runtime handoff fields, patched in after the root switch (the bump cursor
/// is only known then).
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct RuntimeFields {
    pub root_page: u64,
    pub bump_base: u64,
    pub bump_next: u64,
    pub bump_end: u64,
}

/// Envelope field offsets (kept next to the writer so a layout change breaks
/// the compile-time gate in [`crate::handoff_v1`] and this file together).
mod offsets {
    pub use crate::handoff_v1::envelope_offsets::*;
}

fn put_u32(arena: &mut [u8], off: usize, value: u32) {
    arena[off..off + 4].copy_from_slice(&value.to_le_bytes());
}

fn put_u64(arena: &mut [u8], off: usize, value: u64) {
    arena[off..off + 8].copy_from_slice(&value.to_le_bytes());
}

/// Patch the runtime fields into an arena that is already populated.
///
/// Unlike [`Serializer::new`], this does not zero the arena and does not
/// require producer state: the sender-side entry uses it after the bootstrap
/// root is live, when only the four runtime fields remain to be filled.
pub fn patch_runtime_fields_in(arena: &mut [u8], fields: RuntimeFields) {
    assert!(
        arena.len() >= ARENA_CAP,
        "handoff arena smaller than ARENA_CAP"
    );
    put_u64(arena, offsets::ROOT_PAGE, fields.root_page);
    put_u64(arena, offsets::BUMP_BASE, fields.bump_base);
    put_u64(arena, offsets::BUMP_NEXT, fields.bump_next);
    put_u64(arena, offsets::BUMP_END, fields.bump_end);
}

/// Arena writer. Construction zeroes the whole protocol region so stale bytes
/// cannot leak into any partition.
pub struct Serializer<'a> {
    arena: &'a mut [u8],
    wire_memmap_n: usize,
    reserved_n: usize,
    sources_n: usize,
}

impl<'a> Serializer<'a> {
    /// Wrap an arena buffer. The buffer must be at least [`ARENA_CAP`] bytes;
    /// only the first `ARENA_CAP` bytes are used.
    pub fn new(
        arena: &'a mut [u8],
        authority: crate::memmap_source::InputObjectId,
    ) -> Result<Self, HandoffV1WriteError> {
        if arena.len() < ARENA_CAP {
            return Err(HandoffV1WriteError::ArenaTooSmall);
        }
        for byte in &mut arena[..ARENA_CAP] {
            *byte = 0;
        }
        // Write RAM authority eagerly so a UEFI leg cannot forget to declare it.
        put_u32(arena, offsets::RAM_AUTHORITY, authority.tag() as u32);
        Ok(Self {
            arena,
            wire_memmap_n: 0,
            reserved_n: 0,
            sources_n: 0,
        })
    }

    /// Write the protocol header and the kernel scalars from the sender's
    /// borrowed report. Runtime fields and payload descriptors stay zero until
    /// written (valid intermediate states: empty payloads are legal).
    pub fn write_envelope_report(
        &mut self,
        report: &crate::boot_storage::BootReport<'_>,
    ) -> Result<(), HandoffV1WriteError> {
        self.write_envelope_scalars(
            report.kern_virt_base.0,
            report.kern_phys_base.0,
            report.kern_size,
        )
    }

    /// Test/carrier `KernelInfo` form of [`Self::write_envelope_report`].
    ///
    /// Production senders all build a `BootReport`; the two direct-core
    /// faces do not call the envelope writer at all. Other crates' tests
    /// still use this shape, so it stays public but is not a production
    /// sender API.
    #[doc(hidden)]
    pub fn write_envelope(&mut self, info: &KernelInfo) -> Result<(), HandoffV1WriteError> {
        self.write_envelope_scalars(info.report.kern_virt_base.0, info.report.kern_phys_base.0, info.report.kern_size)
    }

    /// Write the protocol header and the three kernel scalars.
    ///
    /// The envelope does not carry `user_sp` / `kern_stack_top` /
    /// `syscall_entry`: the first two are derivable on both sides, and the
    /// third is a restatement of `kern_virt_base` that no consumer reads.
    fn write_envelope_scalars(
        &mut self,
        kern_virt_base: u64,
        kern_phys_base: u64,
        kern_size: u64,
    ) -> Result<(), HandoffV1WriteError> {
        put_u32(self.arena, offsets::MAGIC, BOOT_HANDOFF_V1_MAGIC);
        put_u32(self.arena, offsets::VERSION, BOOT_HANDOFF_V1_VERSION);
        put_u32(self.arena, offsets::SIZE, size_of::<BootHandoffV1>() as u32);
        put_u64(self.arena, offsets::ARENA_LEN, ARENA_CAP as u64);
        put_u64(self.arena, offsets::KERN_VIRT_BASE, kern_virt_base);
        put_u64(self.arena, offsets::KERN_PHYS_BASE, kern_phys_base);
        put_u64(self.arena, offsets::KERN_SIZE, kern_size);
        Ok(())
    }

    /// Patch the runtime fields in place (after the root switch, before the
    /// jump). Idempotent.
    pub fn patch_runtime_fields(&mut self, fields: RuntimeFields) {
        patch_runtime_fields_in(self.arena, fields);
    }

    /// Serialize the reserved regions into the wire partition.
    pub fn write_reserved_regions(
        &mut self,
        regions: &[MemoryRegion],
    ) -> Result<(), HandoffV1WriteError> {
        if regions.len() > WIRE_RESERVED_CAP {
            return Err(HandoffV1WriteError::TooManyReservedRegions);
        }
        for (i, region) in regions.iter().enumerate() {
            self.write_wire_region(WIRE_RESERVED_OFFSET + i * 16, region);
        }
        self.reserved_n = regions.len();
        put_u64(
            self.arena,
            offsets::RESERVED_BYTE_LEN,
            (regions.len() * 16) as u64,
        );
        Ok(())
    }

    /// Serialize the boot modules (fixed 16-byte name slot, NUL padded).
    pub fn write_boot_modules(
        &mut self,
        modules: &[BootModule],
    ) -> Result<(), HandoffV1WriteError> {
        if modules.len() > WIRE_MODULE_CAP {
            return Err(HandoffV1WriteError::TooManyBootModules);
        }
        for (i, module) in modules.iter().enumerate() {
            let name = module.name.as_bytes();
            if name.len() > 15 {
                return Err(HandoffV1WriteError::ModuleNameTooLong);
            }
            let off = WIRE_MODULES_OFFSET + i * 32;
            for byte in &mut self.arena[off..off + 16] {
                *byte = 0;
            }
            self.arena[off..off + name.len()].copy_from_slice(name);
            put_u64(self.arena, off + 16, module.start.0);
            put_u64(self.arena, off + 24, module.len as u64);
        }
        put_u64(
            self.arena,
            offsets::MODULES_BYTE_LEN,
            (modules.len() * 32) as u64,
        );
        Ok(())
    }

    /// Serialize the platform descriptor sources (kind as a bare `u32`).
    pub fn write_platform_sources(
        &mut self,
        sources: &[PlatformDescSource],
    ) -> Result<(), HandoffV1WriteError> {
        if sources.len() > WIRE_PLATFORM_CAP {
            return Err(HandoffV1WriteError::TooManyPlatformSources);
        }
        for (i, source) in sources.iter().enumerate() {
            let off = WIRE_PLATFORM_OFFSET + i * 16;
            put_u32(self.arena, off, source.kind().raw());
            put_u32(self.arena, off + 4, source.len().map_or(0, |n| n.get()));
            put_u64(self.arena, off + 8, source.phys_addr().0);
        }
        put_u64(
            self.arena,
            offsets::PLATFORM_BYTE_LEN,
            (sources.len() * 16) as u64,
        );
        Ok(())
    }

    /// Serialize the `param_buf` bytes verbatim.
    pub fn write_param_buf(&mut self, bytes: &[u8]) -> Result<(), HandoffV1WriteError> {
        if bytes.len() > WIRE_PARAM_CAP {
            return Err(HandoffV1WriteError::ParamTooLong);
        }
        // The partition is fixed-size; a second, shorter write must not leave
        // the previous tail visible past the new byte length (defensive:
        // current callers write once).
        self.arena[WIRE_PARAM_OFFSET..WIRE_PARAM_OFFSET + WIRE_PARAM_CAP].fill(0);
        self.arena[WIRE_PARAM_OFFSET..WIRE_PARAM_OFFSET + bytes.len()].copy_from_slice(bytes);
        put_u64(self.arena, offsets::PARAM_BYTE_LEN, bytes.len() as u64);
        Ok(())
    }

    /// Serialize the memory-map source records. Unlike the map partitions
    /// there is no semantic twin: the receiver lands them in its own
    /// fixed-size store.
    pub fn write_sources(&mut self, sources: &[SourceRecord]) -> Result<(), HandoffV1WriteError> {
        if sources.len() > WIRE_SOURCES_CAP {
            return Err(HandoffV1WriteError::TooManySourceRecords);
        }
        for (i, record) in sources.iter().enumerate() {
            self.write_wire_source(i, record);
        }
        self.sources_n = sources.len();
        put_u64(
            self.arena,
            offsets::SOURCES_BYTE_LEN,
            (sources.len() * WIRE_SOURCE_RECORD_SIZE) as u64,
        );
        Ok(())
    }

    /// Append one source record (the EBS pairing loop emits one per
    /// descriptor that produces an ordinary table entry).
    pub fn push_source(&mut self, record: &SourceRecord) -> Result<(), HandoffV1WriteError> {
        if self.sources_n >= WIRE_SOURCES_CAP {
            return Err(HandoffV1WriteError::TooManySourceRecords);
        }
        self.write_wire_source(self.sources_n, record);
        self.sources_n += 1;
        Ok(())
    }

    /// Finalize the source-record descriptor after the classification loop.
    pub fn finish_sources(&mut self) {
        put_u64(
            self.arena,
            offsets::SOURCES_BYTE_LEN,
            (self.sources_n * WIRE_SOURCE_RECORD_SIZE) as u64,
        );
    }

    fn write_wire_source(&mut self, index: usize, record: &SourceRecord) {
        let wire = WireSourceRecord::encode(record);
        let off = WIRE_SOURCES_OFFSET + index * WIRE_SOURCE_RECORD_SIZE;
        self.write_wire_source_at(off, &wire);
    }

    fn write_wire_source_at(&mut self, off: usize, wire: &WireSourceRecord) {
        put_u64(self.arena, off, wire.start);
        put_u64(self.arena, off + 8, wire.end_lo);
        put_u64(self.arena, off + 16, wire.end_hi);
        put_u64(self.arena, off + 24, wire.attribute);
        put_u64(self.arena, off + 32, wire.virtual_start);
        put_u64(self.arena, off + 40, wire.snapshot);
        put_u64(self.arena, off + 48, wire.cut);
        self.arena[off + 56..off + 58].copy_from_slice(&wire.id.to_le_bytes());
        self.arena[off + 58..off + 60].copy_from_slice(&wire.local.to_le_bytes());
        self.arena[off + 60..off + 62].copy_from_slice(&wire.a.to_le_bytes());
        self.arena[off + 62..off + 64].copy_from_slice(&wire.b.to_le_bytes());
        self.arena[off + 64] = wire.kind;
        self.arena[off + 65] = wire.origin_tag;
        self.arena[off + 66] = wire.input_object;
        self.arena[off + 67] = wire.address_domain;
        self.arena[off + 68..off + 72].copy_from_slice(&wire.raw_type.to_le_bytes());
    }

    /// Write one memory-map entry into the wire partition. Called from the
    /// EBS pairing loop once per classified descriptor; the sender's semantic
    /// copy lives in its own `BootStorage`, not in the arena.
    pub fn push_memmap(&mut self, region: MemoryRegion) -> Result<(), HandoffV1WriteError> {
        if self.wire_memmap_n >= WIRE_MEMMAP_CAP {
            return Err(HandoffV1WriteError::TooManyMemmap);
        }
        let off = self.wire_memmap_n * 16;
        self.write_wire_region(WIRE_MEMMAP_OFFSET + off, &region);
        self.wire_memmap_n += 1;
        Ok(())
    }

    /// Finalize the memory-map descriptor after the pairing loop.
    pub fn finish_memmap(&mut self) {
        put_u64(
            self.arena,
            offsets::MEMMAP_BYTE_LEN,
            (self.wire_memmap_n * 16) as u64,
        );
    }

    /// Write one classified reserved range (non-conventional map entries) into
    /// the wire partition. Same partition discipline as [`Self::push_memmap`].
    pub fn push_reserved(&mut self, region: MemoryRegion) -> Result<(), HandoffV1WriteError> {
        if self.reserved_n >= WIRE_RESERVED_CAP {
            return Err(HandoffV1WriteError::TooManyReservedRegions);
        }
        let off = self.reserved_n * 16;
        self.write_wire_region(WIRE_RESERVED_OFFSET + off, &region);
        self.reserved_n += 1;
        Ok(())
    }

    /// Finalize the reserved descriptor after the classification loop.
    pub fn finish_reserved(&mut self) {
        put_u64(
            self.arena,
            offsets::RESERVED_BYTE_LEN,
            (self.reserved_n * 16) as u64,
        );
    }

    /// Clear both map partitions and their descriptors. The EBS pairing loop
    /// calls this before re-classifying after a failed `ExitBootServices`:
    /// only the classification paired with a successful MapKey may survive,
    /// so stale entries must not linger.
    pub fn reset_map_partitions(&mut self) {
        for byte in
            &mut self.arena[WIRE_MEMMAP_OFFSET..WIRE_RESERVED_OFFSET + WIRE_RESERVED_CAP * 16]
        {
            *byte = 0;
        }
        for byte in &mut self.arena[WIRE_SOURCES_OFFSET..WIRE_SOURCES_END] {
            *byte = 0;
        }
        // This wire has no startup-object partition; the cleared ranges cover
        // every writable partition a retry can rewrite.
        self.wire_memmap_n = 0;
        self.reserved_n = 0;
        self.sources_n = 0;
        put_u64(self.arena, offsets::MEMMAP_BYTE_LEN, 0);
        put_u64(self.arena, offsets::RESERVED_BYTE_LEN, 0);
        put_u64(self.arena, offsets::SOURCES_BYTE_LEN, 0);
    }

    /// The raw arena bytes (tests and diagnostics).
    pub fn as_bytes(&self) -> &[u8] {
        self.arena
    }

    fn write_wire_region(&mut self, off: usize, region: &MemoryRegion) {
        put_u64(self.arena, off, region.base.0);
        put_u64(self.arena, off + 8, region.len as u64);
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::handoff_v1::{
        ENVELOPE_CAP, WIRE_MEMMAP_OFFSET, WIRE_MODULES_OFFSET, WIRE_PARAM_OFFSET,
        WIRE_PLATFORM_OFFSET, WIRE_RESERVED_OFFSET,
    };
    use crate::kernel_info::MemoryRegion;
    use crate::platform::{DTB, PlatformDescSource, RSDP};
    use minix_types::{PhysBytes, VirBytes};

    fn get_u32(arena: &[u8], off: usize) -> u32 {
        u32::from_le_bytes(arena[off..off + 4].try_into().unwrap())
    }

    fn get_u64(arena: &[u8], off: usize) -> u64 {
        u64::from_le_bytes(arena[off..off + 8].try_into().unwrap())
    }

    fn base_info() -> KernelInfo {
        KernelInfo {
            report: BootReport {
                memmap: &[],
                reserved_regions: &[],
                source_records: &[],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x20_0000),
                kern_size: 0x20_0000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
            },
            authority: crate::memmap_source::RamAuthority::DTB,
        }
    }

    fn region(base: u64, len: u64) -> MemoryRegion {
        MemoryRegion {
            base: PhysBytes(base),
            len: len as usize,
        }
    }

    /// I1 guard: the envelope carries values, not sender addresses. A thin
    /// reference is the same width as a `u64`, so the layout gate alone would
    /// not catch a field that regressed to a pointer; scan the serialized
    /// envelope for the sender's actual pointers.
    #[test]
    fn envelope_contains_no_sender_pointers() {
        let mut storage = crate::boot_storage::BootStorage::new();
        storage.fill_map_tables(|memmap, _reserved| {
            memmap[0] = region(0x1000, 0x1000);
            crate::boot_storage::MapCounts {
                memmap: 1,
                reserved: 0,
            }
        });
        storage.fill_modules(|slots| {
            slots[0] = BootModule {
                name: "m",
                start: PhysBytes(0x2000),
                len: 0x1000,
            };
            1
        });
        storage.fill_platform(|slots| {
            slots[0] = PlatformDescSource::new(DTB, PhysBytes(0x3000));
            1
        });
        storage.fill_param(|slots| {
            slots[..3].copy_from_slice(b"a=b");
            3
        });
        storage.fill_source_records(|slots| {
            slots[0] = crate::memmap_source::SourceRecord {
                id: 0,
                kind: crate::memmap_source::SourceKind::Memory,
                origin: crate::memmap_source::SourceOrigin::MemoryNode { node: 0, reg: 0 },
                range: crate::memmap_source::SourceRange::new(0x1000, 0x2000),
                input_object: crate::memmap_source::InputObjectId::DtbBootInput,
                local_source: 0,
                snapshot_id: 0,
                attribute: 0,
                virtual_start: 0,
                address_domain: crate::memmap_source::AddressDomain::Physical,
                raw_type: 0,
            };
            1
        });
        let report = storage.report(
            VirBytes(0xFFFF_8000_0000_0000),
            PhysBytes(0x20_0000),
            0x20_0000,
        );
        let mut arena = [0u8; ARENA_CAP];
        {
            let mut s = Serializer::new(
                &mut arena,
                crate::memmap_source::InputObjectId::DtbBootInput,
            )
            .unwrap();
            s.write_envelope_report(&report).unwrap();
            s.write_reserved_regions(report.reserved_regions).unwrap();
            s.write_boot_modules(report.boot_modules).unwrap();
            s.write_platform_sources(report.platform_sources).unwrap();
            s.write_param_buf(report.param_buf).unwrap();
            s.write_sources(report.source_records).unwrap();
        }
        let ptrs = [
            report.memmap.as_ptr() as usize,
            report.reserved_regions.as_ptr() as usize,
            report.source_records.as_ptr() as usize,
            report.boot_modules.as_ptr() as usize,
            report.platform_sources.as_ptr() as usize,
            report.param_buf.as_ptr() as usize,
            &storage as *const _ as usize,
        ];
        for off in (0..WIRE_SOURCES_END.saturating_sub(7)).step_by(8) {
            let word = get_u64(&arena, off) as usize;
            assert!(
                !ptrs.contains(&word),
                "wire offset {off} carries sender pointer 0x{word:x}"
            );
        }
    }

    /// A `'static` slice is the other way a pointer can reach the wire: the
    /// storage-backed test above sees its own addresses, but a static would
    /// not appear there. Serialize a report whose `param_buf` is a static and
    /// scan for that static's address.
    #[test]
    fn envelope_contains_no_static_slice_pointers() {
        static PARAM: [u8; 4] = *b"a=b\0";
        let report = crate::boot_storage::BootReport {
            memmap: &[],
            reserved_regions: &[],
            boot_modules: &[],
            platform_sources: &[],
            param_buf: &PARAM,
            source_records: &[],
            kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
            kern_phys_base: PhysBytes(0x20_0000),
            kern_size: 0x20_0000,
        };
        let mut arena = [0u8; ARENA_CAP];
        {
            let mut s = Serializer::new(
                &mut arena,
                crate::memmap_source::InputObjectId::DtbBootInput,
            )
            .unwrap();
            s.write_envelope_report(&report).unwrap();
            s.write_param_buf(&PARAM).unwrap();
        }
        let ptr = PARAM.as_ptr() as usize;
        for off in (0..WIRE_SOURCES_END.saturating_sub(7)).step_by(8) {
            assert_ne!(
                get_u64(&arena, off) as usize,
                ptr,
                "wire offset {off} carries a static slice pointer"
            );
        }
    }

    #[test]
    fn envelope_carries_header_and_scalars() {
        let mut arena = [0u8; ARENA_CAP];
        {
            let mut s = Serializer::new(
                &mut arena,
                crate::memmap_source::InputObjectId::DtbBootInput,
            )
            .unwrap();
            s.write_envelope(&base_info()).unwrap();
        }
        assert_eq!(get_u32(&arena, 0), BOOT_HANDOFF_V1_MAGIC);
        assert_eq!(get_u32(&arena, 4), BOOT_HANDOFF_V1_VERSION);
        assert_eq!(
            get_u32(&arena, 8),
            core::mem::size_of::<BootHandoffV1>() as u32
        );
        assert_eq!(get_u64(&arena, 16), ARENA_CAP as u64);
        assert_eq!(
            get_u64(&arena, offsets::KERN_VIRT_BASE),
            0xFFFF_8000_0000_0000
        );
        assert_eq!(get_u64(&arena, 32), 0x20_0000);
        assert_eq!(get_u64(&arena, 40), 0x20_0000);
        // Descriptors start empty.
        for off in [104usize, 112, 120, 128, 136] {
            assert_eq!(get_u64(&arena, off), 0);
        }
        assert!(ENVELOPE_CAP >= core::mem::size_of::<BootHandoffV1>());
    }

    #[test]
    fn runtime_fields_are_patched_in_place() {
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.patch_runtime_fields(RuntimeFields {
            root_page: 0x1000,
            bump_base: 0x20_0000,
            bump_next: 0x21_0000,
            bump_end: 0x30_0000,
        });
        assert_eq!(get_u64(s.as_bytes(), offsets::ROOT_PAGE), 0x1000);
        assert_eq!(get_u64(s.as_bytes(), offsets::BUMP_BASE), 0x20_0000);
        assert_eq!(get_u64(s.as_bytes(), offsets::BUMP_NEXT), 0x21_0000);
        assert_eq!(get_u64(s.as_bytes(), offsets::BUMP_END), 0x30_0000);
    }

    /// The free function patches a fully serialized arena without zeroing it:
    /// every other byte (header, scalars, payload descriptors) must survive.
    #[test]
    fn patch_runtime_fields_in_preserves_the_rest_of_the_arena() {
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.write_param_buf(b"ARCH=test\0").unwrap();
        let mut before = [0u8; ARENA_CAP];
        before.copy_from_slice(s.as_bytes());
        drop(s);
        patch_runtime_fields_in(
            &mut arena,
            RuntimeFields {
                root_page: 0x9000,
                bump_base: 0x40_0000,
                bump_next: 0x40_1000,
                bump_end: 0x50_0000,
            },
        );
        assert_eq!(get_u32(&arena, 0), BOOT_HANDOFF_V1_MAGIC);
        assert_eq!(
            get_u64(&arena, offsets::KERN_VIRT_BASE),
            0xFFFF_8000_0000_0000
        );
        assert_eq!(get_u64(&arena, offsets::PARAM_BYTE_LEN), 10);
        // The runtime fields (root_page + bump triple) occupy a contiguous
        // 32-byte run; skip exactly that window when proving nothing else
        // changed.
        let runtime_window = offsets::ROOT_PAGE..offsets::BUMP_END + core::mem::size_of::<u64>();
        for (i, (old, new)) in before.iter().zip(arena.iter()).enumerate() {
            if runtime_window.contains(&i) {
                continue;
            }
            assert_eq!(old, new, "byte {i} outside the runtime fields changed");
        }
        assert_eq!(get_u64(&arena, offsets::ROOT_PAGE), 0x9000);
        assert_eq!(get_u64(&arena, offsets::BUMP_BASE), 0x40_0000);
        assert_eq!(get_u64(&arena, offsets::BUMP_NEXT), 0x40_1000);
        assert_eq!(get_u64(&arena, offsets::BUMP_END), 0x50_0000);
    }

    #[test]
    fn memmap_entries_are_written_once_into_the_wire_partition() {
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.push_memmap(region(0x10_0000, 0x1000)).unwrap();
        s.push_memmap(region(0x20_0000, 0x2000)).unwrap();
        s.finish_memmap();
        let b = s.as_bytes();
        // Wire partition: (base, len) pairs.
        assert_eq!(get_u64(b, WIRE_MEMMAP_OFFSET), 0x10_0000);
        assert_eq!(get_u64(b, WIRE_MEMMAP_OFFSET + 8), 0x1000);
        assert_eq!(get_u64(b, WIRE_MEMMAP_OFFSET + 16), 0x20_0000);
        assert_eq!(get_u64(b, WIRE_MEMMAP_OFFSET + 24), 0x2000);
        // Descriptor = count × 16.
        assert_eq!(get_u64(b, offsets::MEMMAP_BYTE_LEN), 32);
        // The source partition starts right after the wire payload; its
        // descriptor stays zero until the producer writes records.
        assert_eq!(
            get_u64(b, offsets::SOURCES_BYTE_LEN),
            0,
            "sources descriptor stays zero until the producer writes records"
        );
    }

    #[test]
    fn reserved_regions_fill_the_wire_partition_and_descriptor() {
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.write_reserved_regions(&[region(0x1DA0_0000, 0x3000)])
            .unwrap();
        let b = s.as_bytes();
        assert_eq!(get_u64(b, WIRE_RESERVED_OFFSET), 0x1DA0_0000);
        assert_eq!(get_u64(b, WIRE_RESERVED_OFFSET + 8), 0x3000);
        assert_eq!(get_u64(b, offsets::RESERVED_BYTE_LEN), 16);
    }

    #[test]
    fn modules_use_fixed_name_slot_and_nul_padding() {
        static MODULES: [BootModule; 2] = [
            BootModule {
                name: "vm",
                start: PhysBytes(0x20_0000),
                len: 0x1000,
            },
            BootModule {
                name: "memory",
                start: PhysBytes(0x21_0000),
                len: 0x2000,
            },
        ];
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.write_boot_modules(&MODULES).unwrap();
        let b = s.as_bytes();
        assert_eq!(&b[WIRE_MODULES_OFFSET..WIRE_MODULES_OFFSET + 2], b"vm");
        assert!(
            b[WIRE_MODULES_OFFSET + 2..WIRE_MODULES_OFFSET + 16]
                .iter()
                .all(|&x| x == 0)
        );
        assert_eq!(get_u64(b, WIRE_MODULES_OFFSET + 16), 0x20_0000);
        assert_eq!(get_u64(b, WIRE_MODULES_OFFSET + 24), 0x1000);
        let second = WIRE_MODULES_OFFSET + 32;
        assert_eq!(&b[second..second + 6], b"memory");
        assert_eq!(get_u64(b, offsets::MODULES_BYTE_LEN), 64);
    }

    #[test]
    fn platform_sources_carry_raw_kind_and_address() {
        let sources = [
            PlatformDescSource::with_len(
                DTB,
                PhysBytes(0x4000_0000),
                core::num::NonZeroU32::new(0x1234).unwrap(),
            ),
            PlatformDescSource::with_len(
                RSDP,
                PhysBytes(0xE0000),
                core::num::NonZeroU32::new(36).unwrap(),
            ),
        ];
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_envelope(&base_info()).unwrap();
        s.write_platform_sources(&sources).unwrap();
        let b = s.as_bytes();
        assert_eq!(get_u32(b, WIRE_PLATFORM_OFFSET), DTB.raw());
        assert_eq!(get_u32(b, WIRE_PLATFORM_OFFSET + 4), 0x1234);
        assert_eq!(get_u64(b, WIRE_PLATFORM_OFFSET + 8), 0x4000_0000);
        assert_eq!(get_u32(b, WIRE_PLATFORM_OFFSET + 16), RSDP.raw());
        assert_eq!(get_u32(b, WIRE_PLATFORM_OFFSET + 20), 36);
        assert_eq!(get_u64(b, offsets::PLATFORM_BYTE_LEN), 32);
    }

    #[test]
    fn param_buf_is_copied_verbatim() {
        let payload = b"ARCH=x86_64\0BOARD=qemu\0";
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        s.write_param_buf(payload).unwrap();
        assert_eq!(
            &s.as_bytes()[WIRE_PARAM_OFFSET..WIRE_PARAM_OFFSET + payload.len()],
            payload
        );
        assert_eq!(
            get_u64(s.as_bytes(), offsets::PARAM_BYTE_LEN),
            payload.len() as u64
        );
    }

    #[test]
    fn over_capacity_payloads_fail_fast() {
        let mut arena = [0u8; ARENA_CAP];
        let mut s = Serializer::new(
            &mut arena,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        // param > 1024
        let big = [0u8; WIRE_PARAM_CAP + 1];
        assert_eq!(
            s.write_param_buf(&big),
            Err(HandoffV1WriteError::ParamTooLong)
        );
        // 13 modules
        let modules = [BootModule {
            name: "m",
            start: PhysBytes(0),
            len: 0,
        }; WIRE_MODULE_CAP + 1];
        assert_eq!(
            s.write_boot_modules(&modules),
            Err(HandoffV1WriteError::TooManyBootModules)
        );
        // 16-byte name (no room for NUL)
        let long = [BootModule {
            name: "0123456789abcdef",
            start: PhysBytes(0),
            len: 0,
        }; 1];
        assert_eq!(
            s.write_boot_modules(&long),
            Err(HandoffV1WriteError::ModuleNameTooLong)
        );
        // 129 memmap entries
        for _ in 0..WIRE_MEMMAP_CAP {
            s.push_memmap(region(0, 0x1000)).unwrap();
        }
        assert_eq!(
            s.push_memmap(region(0, 0x1000)),
            Err(HandoffV1WriteError::TooManyMemmap)
        );
        // 257 reserved regions
        let reserved = [region(0, 0x1000); WIRE_RESERVED_CAP + 1];
        assert_eq!(
            s.write_reserved_regions(&reserved),
            Err(HandoffV1WriteError::TooManyReservedRegions)
        );
        // 5 platform sources
        let platforms = [PlatformDescSource::new(DTB, PhysBytes(0)); WIRE_PLATFORM_CAP + 1];
        assert_eq!(
            s.write_platform_sources(&platforms),
            Err(HandoffV1WriteError::TooManyPlatformSources)
        );
        // 297 source records
        const REC: SourceRecord = SourceRecord {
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
            range: crate::memmap_source::SourceRange::new(0x10_0000, 0x20_0000),
        };
        let records = [REC; WIRE_SOURCES_CAP + 1];
        assert_eq!(
            s.write_sources(&records),
            Err(HandoffV1WriteError::TooManySourceRecords)
        );

        // The incremental producers hit the same guards.
        let mut arena2 = [0u8; ARENA_CAP];
        let mut s2 = Serializer::new(
            &mut arena2,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        for _ in 0..WIRE_RESERVED_CAP {
            s2.push_reserved(region(0, 0x1000)).unwrap();
        }
        assert_eq!(
            s2.push_reserved(region(0, 0x1000)),
            Err(HandoffV1WriteError::TooManyReservedRegions)
        );
        let mut arena3 = [0u8; ARENA_CAP];
        let mut s3 = Serializer::new(
            &mut arena3,
            crate::memmap_source::InputObjectId::DtbBootInput,
        )
        .unwrap();
        for _ in 0..WIRE_SOURCES_CAP {
            s3.push_source(&REC).unwrap();
        }
        assert_eq!(
            s3.push_source(&REC),
            Err(HandoffV1WriteError::TooManySourceRecords)
        );
    }

    #[test]
    fn short_arena_is_rejected() {
        let mut arena = [0u8; ARENA_CAP - 1];
        assert!(matches!(
            Serializer::new(
                &mut arena,
                crate::memmap_source::InputObjectId::DtbBootInput
            ),
            Err(HandoffV1WriteError::ArenaTooSmall)
        ));
    }
}
