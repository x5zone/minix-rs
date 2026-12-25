//! Pure boot-gate predicates shared by the kernel-image bin.
//!
//! These live in a `lib` target (not the `no_std` bin) so the host test suite
//! can pin them: the bin is built with `test = false` because it carries a
//! `panic_handler` and global allocator. `in_memmap_range` and `dtb_bounded`
//! are pure functions — a DTB/kernel overlap or an overflow here silently
//! projects over a running image, so they must be mutation-tested on the host.

#![no_std]

use minix_boot::{BUMP_PAGE_SIZE, MemoryRegion};

/// Whether `[pa, pa + len)` overlaps the half-open window `[lo, hi)`.
///
/// `saturating_add` makes a wrapped span cover the remaining address space,
/// which is the conservative answer for a gate.
pub fn span_overlaps(pa: u64, len: u64, lo: u64, hi: u64) -> bool {
    len > 0 && lo < hi && pa < hi && pa.saturating_add(len) > lo
}

/// Is the whole `[pa, pa + len)` inside one memmap range? `checked_add` keeps
/// the guard total for any input: overflow is rejected as out of range.
pub fn in_memmap_range(memmap: &[MemoryRegion], pa: u64, len: u64) -> bool {
    let Some(end) = pa.checked_add(len) else {
        return false;
    };
    memmap.iter().any(|r| {
        r.base
            .0
            .checked_add(r.len as u64)
            .is_some_and(|r_end| pa >= r.base.0 && end <= r_end)
    })
}

/// Accept a DTB-provided boot-file-table address only when it passes the
/// alignment/range gate; the caller then reads the magic word.
///
/// The alignment half is load-bearing: `read_volatile::<u64>` may trap on
/// RISC-V when misaligned, so it must reject before any read. Both halves
/// live in this host-tested lib so deleting either one turns a test red.
pub fn select_boot_table(memmap: &[MemoryRegion], pa: u64, len: u64) -> Option<u64> {
    (pa.is_multiple_of(8) && in_memmap_range(memmap, pa, len)).then_some(pa)
}

/// DTB header magic predicate, shared by the self-boot face and host tests.
pub fn dtb_magic_ok(magic: u32) -> bool {
    magic == 0xd00d_feed
}

/// DTB source bound shared by both self-boot faces.
///
/// Rejects overflow, addresses outside the identity VA window or DRAM, and
/// blobs that overlap the kernel image (the collected projections land in this
/// image's `.bss`, so an overlapping source would be overwritten mid-read).
pub fn dtb_bounded(
    dtb_pa: u64,
    total: usize,
    dram_base: u64,
    dram_end: u64,
    kern_phys_base: u64,
    kern_size: u64,
) -> bool {
    let Some(end) = dtb_pa.checked_add(total as u64) else {
        return false;
    };
    dtb_pa >= dram_base
        && end <= dram_end
        && end <= minix_arch::BOOT_IDENTITY_MAP_END
        && kern_phys_base
            .checked_add(kern_size)
            .is_some_and(|kend| end <= kern_phys_base || dtb_pa >= kend)
}

/// One module-table entry as the gate sees it (no `boot-shim` dependency, so
/// the host tests can build entries freely).
#[derive(Debug, Clone, Copy)]
pub struct ModuleCandidate<'a> {
    /// NUL-terminated path bytes, as written by the shim.
    pub path: &'a [u8],
    /// Physical source address of the module blob.
    pub phys_addr: u64,
    /// Byte length of the blob.
    pub len: u64,
}

/// Why `place_modules` would refuse one candidate, or `None` when it passes
/// every gate that does not depend on the bump allocator.
///
/// The bump-page gate (page exhaustion, destination overlapping the kernel)
/// needs the allocator and stays in the caller; everything that can be
/// decided from the candidate alone lives here so the host suite can pin it.
/// Four variants are constructible; the entry-count gate is
/// [`module_table_ok`] and is deliberately not reported through this enum.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ModuleReject {
    /// Basename does not match the contract order at this slot.
    BasenameMismatch,
    /// Zero-length blob.
    ZeroLength,
    /// Source span escapes every memmap range.
    SourceOutsideMemmap,
    /// Source span overlaps the caller's bump pool.
    SourceOverlapsBump,
}

/// Gate one module candidate.
///
/// `expected` is the name pool row for this slot, `memmap` is the live map,
/// and `bump_start`/`bump_end` bound the caller's bump pool.
pub fn module_gate<'a>(
    expected: &[u8],
    candidate: ModuleCandidate<'a>,
    memmap: &[MemoryRegion],
    bump_start: u64,
    bump_end: u64,
) -> Option<ModuleReject> {
    let want_n = expected.iter().position(|&b| b == 0).unwrap_or(expected.len());
    let base = candidate
        .path
        .iter()
        .rposition(|&b| b == b'/')
        .map_or(0, |p| p + 1);
    let got = &candidate.path[base..];
    let got_n = got.iter().position(|&b| b == 0).unwrap_or(got.len());
    if got_n != want_n || got.get(..want_n) != expected.get(..want_n) {
        return Some(ModuleReject::BasenameMismatch);
    }
    if candidate.len == 0 {
        return Some(ModuleReject::ZeroLength);
    }
    if !in_memmap_range(memmap, candidate.phys_addr, candidate.len) {
        return Some(ModuleReject::SourceOutsideMemmap);
    }
    if span_overlaps(
        candidate.phys_addr,
        candidate.len,
        bump_start,
        bump_end,
    ) {
        return Some(ModuleReject::SourceOverlapsBump);
    }
    None
}

/// Entry-count gate: the table must carry at least the contract's slots.
pub fn module_table_ok(entries: usize, required: usize) -> bool {
    entries >= required
}

/// Write a 16-digit lowercase hex value through a caller-supplied `say` callback.
pub fn write_hex<S: Fn(&str)>(say: &S, v: u64) {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut buf = [0u8; 16];
    let mut i = 0;
    while i < 16 {
        buf[i] = HEX[((v >> ((15 - i) * 4)) & 0xf) as usize];
        i += 1;
    }
    say(core::str::from_utf8(&buf).unwrap_or(""));
}

/// Big-endian cell (4 or 8 bytes) as an address value.
pub fn be_cell(bytes: &[u8]) -> Option<u64> {
    match bytes.len() {
        4 => Some(u32::from_be_bytes(bytes.try_into().ok()?) as u64),
        8 => Some(u64::from_be_bytes(bytes.try_into().ok()?)),
        _ => None,
    }
}

/// Strip trailing NUL bytes from a DTB string property.
pub fn trim_trailing_nuls(mut value: &[u8]) -> &[u8] {
    while value.last() == Some(&0) {
        value = &value[..value.len() - 1];
    }
    value
}

/// Compute one bump allocation inside the image heap.
///
/// Returns `(aligned_offset, new_cursor)` when the aligned span fits within
/// `heap_len`; `None` on invalid alignment, overflow, or exhaustion.
pub fn image_bump_alloc(
    base: usize,
    cursor: usize,
    size: usize,
    align: usize,
    heap_len: usize,
) -> Option<(usize, usize)> {
    if align == 0 || !align.is_power_of_two() {
        return None;
    }
    let skew = base & (align - 1);
    let aligned = cursor.checked_add(skew)?.checked_add(align - 1)? & !(align - 1);
    let aligned = aligned.checked_sub(skew)?;
    let end = aligned.checked_add(size)?;
    (end <= heap_len).then_some((aligned, end))
}

/// Whether a module source span overlaps the kernel image `[kern_start, kern_end)`.
pub fn module_source_overlaps_kernel(
    phys_addr: u64,
    len: u64,
    kern_start: u64,
    kern_end: u64,
) -> bool {
    span_overlaps(phys_addr, len, kern_start, kern_end)
}

/// The destination-page gate: the freshly allocated pages must be clear of
/// the kernel image span.
pub fn module_dest_ok(dest: u64, pages: u64, kern_start: u64, kern_end: u64) -> bool {
    let Some(len) = pages.checked_mul(BUMP_PAGE_SIZE) else {
        return false;
    };
    // Keep the checked end for overflow: `span_overlaps` saturates and would
    // otherwise treat a wrapped span as a low-address overlap.
    let Some(_dest_end) = dest.checked_add(len) else {
        return false;
    };
    !span_overlaps(dest, len, kern_start, kern_end)
}

#[cfg(test)]
extern crate std;

#[cfg(test)]
mod tests {
    use super::*;
    use minix_types::PhysBytes;

    fn region(base: u64, len: u64) -> MemoryRegion {
        MemoryRegion { base: PhysBytes(base), len: len as usize }
    }

    #[test]
    fn in_memmap_range_accepts_contained_span() {
        let map = [region(0x1000, 0x1000)];
        assert!(in_memmap_range(&map, 0x1000, 0x1000));
        assert!(in_memmap_range(&map, 0x1800, 0x800));
        assert!(!in_memmap_range(&map, 0x1800, 0x801));
        assert!(!in_memmap_range(&map, 0x1f00, 0x101));
    }

    #[test]
    fn in_memmap_range_rejects_past_the_end() {
        let map = [region(0x1000, 0x1000)];
        assert!(!in_memmap_range(&map, 0x1f00, 0x200));
        assert!(!in_memmap_range(&map, 0x0f00, 0x200));
    }

    #[test]
    fn in_memmap_range_rejects_overflowing_span() {
        let map = [region(0x0, u64::MAX)];
        assert!(!in_memmap_range(&map, u64::MAX - 3, 8));
        let wrap = [region(u64::MAX - 1, 4)];
        assert!(!in_memmap_range(&wrap, u64::MAX - 1, 1));
    }

    #[test]
    fn dtb_bounded_accepts_a_span_below_the_kernel() {
        assert!(dtb_bounded(0x4000_0000, 0x1000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
    }

    #[test]
    fn dtb_bounded_accepts_a_span_above_the_kernel() {
        assert!(dtb_bounded(0x6000_0000, 0x1000, 0x4000_0000, 0x7000_0000, 0x5000_0000, 0x1000));
    }

    /// The span ends at the DRAM bound; one byte later leaves the memmap and
    /// must be refused (the kernel span in this case is disjoint).
    #[test]
    fn dtb_bounded_rejects_a_span_past_dram_end() {
        assert!(!dtb_bounded(0x5fff_f000, 0x2000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
    }

    /// The DTB ending exactly at `kern_phys_base` is fine; one byte later is
    /// an overlap and must be refused (the projections would land in `.bss`).
    #[test]
    fn dtb_bounded_rejects_an_overlap_at_the_kernel_boundary() {
        assert!(dtb_bounded(0x4fff_f000, 0x1000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x4fff_f800, 0x1000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
    }

    /// A DTB starting exactly at the kernel end is fine.
    #[test]
    fn dtb_bounded_accepts_a_span_starting_at_the_kernel_end() {
        assert!(dtb_bounded(0x5000_1000, 0x1000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
    }

    #[test]
    fn module_table_gate_rejects_short_tables() {
        assert!(module_table_ok(12, 12));
        assert!(module_table_ok(13, 12));
        assert!(!module_table_ok(11, 12));
    }

    #[test]
    fn module_gate_rejects_basename_mismatch() {
        let map = [region(0x1000, 0x10000)];
        let cand = ModuleCandidate { path: b"kernel.elf\0", phys_addr: 0x2000, len: 0x100 };
        assert_eq!(
            module_gate(b"ds\0", cand, &map, 0x9000, 0xa000),
            Some(ModuleReject::BasenameMismatch)
        );
    }

    #[test]
    fn module_gate_rejects_longer_shared_prefix_basename() {
        let map = [region(0x1000, 0x10000)];
        let cand = ModuleCandidate { path: b"dsx\0", phys_addr: 0x2000, len: 0x100 };
        assert_eq!(
            module_gate(b"ds\0", cand, &map, 0x9000, 0xa000),
            Some(ModuleReject::BasenameMismatch)
        );
    }

    #[test]
    fn module_gate_rejects_zero_length() {
        let map = [region(0x1000, 0x10000)];
        let cand = ModuleCandidate { path: b"ds\0", phys_addr: 0x2000, len: 0 };
        assert_eq!(
            module_gate(b"ds\0", cand, &map, 0x9000, 0xa000),
            Some(ModuleReject::ZeroLength)
        );
    }

    #[test]
    fn module_gate_rejects_source_outside_memmap() {
        let map = [region(0x1000, 0x1000)];
        let cand = ModuleCandidate { path: b"ds\0", phys_addr: 0x3000, len: 0x100 };
        assert_eq!(
            module_gate(b"ds\0", cand, &map, 0x9000, 0xa000),
            Some(ModuleReject::SourceOutsideMemmap)
        );
    }

    #[test]
    fn module_gate_rejects_source_overlapping_bump() {
        let map = [region(0x1000, 0x10000)];
        let cand = ModuleCandidate { path: b"ds\0", phys_addr: 0x9000, len: 0x100 };
        assert_eq!(
            module_gate(b"ds\0", cand, &map, 0x9000, 0xa000),
            Some(ModuleReject::SourceOverlapsBump)
        );
    }

    #[test]
    fn module_gate_accepts_a_clean_candidate() {
        let map = [region(0x1000, 0x10000)];
        let cand = ModuleCandidate { path: b"/a/b/ds\0", phys_addr: 0x2000, len: 0x100 };
        assert_eq!(module_gate(b"ds\0", cand, &map, 0x9000, 0xa000), None);
    }

    #[test]
    fn in_memmap_range_accepts_second_disjoint_region_and_rejects_empty() {
        let map = [region(0x1000, 0x1000), region(0x3000, 0x1000)];
        assert!(in_memmap_range(&map, 0x3000, 0x100));
        assert!(!in_memmap_range(&[], 0x3000, 0x100));
    }

    #[test]
    fn span_overlaps_uses_half_open_boundaries_and_overflow() {
        assert!(!span_overlaps(0x1500, 0, 0x1000, 0x2000));
        assert!(!span_overlaps(0x1000, 0x2000, 0x2000, 0x2000));
        assert!(!span_overlaps(0x1000, 0x100, 0x1100, 0x2000));
        assert!(!span_overlaps(0x2000, 0x100, 0x1000, 0x2000));
        assert!(span_overlaps(0x10ff, 0x100, 0x1100, 0x2000));
        assert!(span_overlaps(
            u64::MAX - 0x10,
            0x100,
            u64::MAX - 0x20,
            u64::MAX,
        ));
    }

    #[test]
    fn module_gate_rejects_same_length_basename_and_allows_end_at_bump_start() {
        let map = [region(0x1000, 0x10000)];
        let bad = ModuleCandidate { path: b"pm\0", phys_addr: 0x2000, len: 0x100 };
        assert_eq!(
            module_gate(b"ds\0", bad, &map, 0x9000, 0xa000),
            Some(ModuleReject::BasenameMismatch)
        );
        let edge = ModuleCandidate { path: b"ds\0", phys_addr: 0x8f00, len: 0x100 };
        assert_eq!(module_gate(b"ds\0", edge, &map, 0x9000, 0xa000), None);
        let at_end = ModuleCandidate { path: b"ds\0", phys_addr: 0xa000, len: 0x100 };
        assert_eq!(module_gate(b"ds\0", at_end, &map, 0x9000, 0xa000), None);
    }

    #[test]
    fn module_source_overlap_kernel_is_detected() {
        assert!(module_source_overlaps_kernel(0x1000, 0x100, 0x1080, 0x2000));
        assert!(!module_source_overlaps_kernel(0x2000, 0x100, 0x1080, 0x2000));
        assert!(!module_source_overlaps_kernel(0x1000, 0x80, 0x1080, 0x2000));
    }

    #[test]
    fn module_dest_gate_rejects_kernel_overlap_and_overflow() {
        let page = BUMP_PAGE_SIZE;
        assert!(module_dest_ok(0x1000, 1, 0x1000 + page, 0x3000));
        assert!(!module_dest_ok(0x1000, 1, 0x1000 + page - 1, 0x3000));
        assert!(!module_dest_ok(0x1800, 1, 0x2000, 0x3000));
        assert!(module_dest_ok(0x3000, 1, 0x2000, 0x3000));
        assert!(!module_dest_ok(u64::MAX - 100, 1, 0x2000, 0x3000));
        assert!(!module_dest_ok(0x1000, u64::MAX, 0x2000, 0x3000));
    }

    #[test]
    fn dtb_magic_is_pinned() {
        assert!(dtb_magic_ok(0xd00d_feed));
        assert!(!dtb_magic_ok(0));
    }

    #[test]
    fn dtb_bounded_rejects_out_of_window_and_overflow() {
        assert!(!dtb_bounded(0x3fff_ffff, 0x10, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0xffff_ffff_ffff_f000, 0x2000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x4000_0000, 0x1_0000_0000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        // End crosses 4 GiB while staying inside DRAM and clear of the kernel.
        assert!(!dtb_bounded(
            0xffff_fff0,
            0x20,
            0x4000_0000,
            0x2_0000_0000,
            0x2000_0000,
            0x1000
        ));
        assert!(dtb_bounded(0x5fff_f000, 0x1000, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x5fff_f000, 0x1001, 0x4000_0000, 0x6000_0000, 0x5000_0000, 0x1000));
        assert!(dtb_bounded(0xffff_fff0, 0x10, 0x4000_0000, 0x2_0000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0xffff_fff0, 0x11, 0x4000_0000, 0x2_0000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x5000_0000, 0x1000, 0x4000_0000, 0x6000_0000, u64::MAX - 0x10, 0x100));
    }

    #[test]
    fn boot_table_addr_requires_alignment_and_containment() {
        let map = [region(0x8000_0000, 0x1000)];
        assert_eq!(select_boot_table(&map, 0x8000_0000, 16), Some(0x8000_0000));
        assert_eq!(select_boot_table(&map, 0x8000_0004, 16), None);
        assert_eq!(select_boot_table(&map, 0x8000_0ff8, 16), None);
        assert_eq!(select_boot_table(&map, 0x9000_0000, 16), None);
    }

    /// The self-boot faces compile as bins (`test = false`); the literal span
    /// must still be pinned by a host test, not only by the manual
    /// check-layout.sh L9. A drift here changes how much of the image the
    /// boot allocator deducts.
    fn numeric(src: &str, key: &str) -> u64 {
        let line = src
            .lines()
            .find(|l| l.trim_start().starts_with(key))
            .unwrap_or_else(|| panic!("missing {key}"));
        let raw = line.split('=').nth(1).unwrap().split(';').next().unwrap().trim();
        let hex = raw.trim_start_matches("0x").replace('_', "");
        u64::from_str_radix(&hex, 16).unwrap_or_else(|_| panic!("bad hex for {key}: {raw}"))
    }

    #[test]
    fn bootface_bases_match_linker_scripts() {
        let pairs = [
            (include_str!("bootface.rs"), include_str!("../riscv64.ld")),
            (include_str!("bootface_a64.rs"), include_str!("../aarch64.ld")),
        ];
        for (face, ld) in pairs {
            assert_eq!(numeric(face, "const KERN_PHYS_BASE"), numeric(ld, "KERNEL_PHYS_BASE ="));
            assert_eq!(numeric(face, "const KERN_VIRT_BASE"), numeric(ld, "KERNEL_VIRT_BASE ="));
        }
    }

    #[test]
    fn dtb_helpers_cover_cell_widths_and_nul_trimming() {
        assert_eq!(be_cell(&[0, 0, 0, 1]), Some(1));
        assert_eq!(be_cell(&[0, 0, 0, 0, 0, 0, 0, 2]), Some(2));
        assert_eq!(be_cell(&[1, 2, 3]), None);
        assert_eq!(trim_trailing_nuls(b"abc\0\0"), b"abc");
        assert_eq!(trim_trailing_nuls(b"abc"), b"abc");
        let out = std::cell::RefCell::new(std::string::String::new());
        write_hex(&|s: &str| out.borrow_mut().push_str(s), 0x1a2b);
        assert_eq!(out.into_inner(), "0000000000001a2b");
        let high = std::cell::RefCell::new(std::string::String::new());
        write_hex(
            &|s: &str| high.borrow_mut().push_str(s),
            0xFFFF_8000_0000_0000,
        );
        assert_eq!(high.into_inner(), "ffff800000000000");
    }

    #[test]
    fn image_bump_alloc_handles_alignment_exhaustion_overflow_and_zero() {
        assert_eq!(image_bump_alloc(0, 1, 8, 4, 64), Some((4, 12)));
        assert_eq!(image_bump_alloc(0, 0, 100, 1, 99), None);
        assert_eq!(image_bump_alloc(0, usize::MAX, 1, 1, usize::MAX), None);
        assert_eq!(image_bump_alloc(0, 3, 0, 4, 64), Some((4, 4)));
        assert_eq!(image_bump_alloc(0, 0, 8, 3, 64), None);
        assert_eq!(image_bump_alloc(0, 0, 8, 0, 64), None);
        assert_eq!(image_bump_alloc(0, 0, 8, 1, 8), Some((0, 8)));
        assert_eq!(image_bump_alloc(3, 0, 4, 4, 16), Some((1, 5)));
    }

    fn linker_assert_upper_bound(text: &str) -> u64 {
        let line = text
            .lines()
            .find(|l| l.trim_start().starts_with("ASSERT(") && l.contains("<= 0x"))
            .expect("linker script must pin the image span with an ASSERT");
        let hex = line
            .split("<= 0x")
            .nth(1)
            .expect("ASSERT upper bound")
            .split(|c: char| !c.is_ascii_hexdigit())
            .next()
            .expect("hex upper bound");
        u64::from_str_radix(hex, 16).expect("ASSERT upper bound is hex")
    }

    #[test]
    fn bootface_layout_constants_are_pinned() {
        let a64 = include_str!("bootface_a64.rs");
        let riscv = include_str!("bootface.rs");
        let common = include_str!("bootface_common.rs");
        assert_eq!(numeric(riscv, "const DRAM_BASE"), 0x8000_0000);
        assert_eq!(numeric(a64, "const DRAM_BASE"), 0x4000_0000);
        assert_eq!(numeric(a64, "const KERN_PHYS_BASE"), 0x4020_0000);
        assert_eq!(numeric(a64, "const KERN_VIRT_BASE"), 0xFFFF_8000_0000_0000);
        assert_eq!(numeric(a64, "const BUMP_SIZE"), 0x0200_0000);
        let kern_size = numeric(common, "pub(crate) const KERN_SIZE");
        assert_eq!(kern_size, 0x40_0000);
        for ld in [
            include_str!("../x86_64.ld"),
            include_str!("../aarch64.ld"),
            include_str!("../riscv64.ld"),
        ] {
            assert_eq!(linker_assert_upper_bound(ld), kern_size);
        }
        assert!(a64.contains("const DTB_PA: u64 = DRAM_BASE;"));
        assert!(a64.contains("const BUMP_BASE: u64 = DRAM_BASE + 0x0400_0000;"));
        let dram = numeric(a64, "const DRAM_BASE");
        let bump_base = dram + 0x0400_0000;
        let bump_size = numeric(a64, "const BUMP_SIZE");
        assert!(bump_base + bump_size <= dram + 0x2000_0000);
    }

}
