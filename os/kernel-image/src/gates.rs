//! Pure boot-gate predicates shared by the kernel-image bin.
//!
//! These live in a `lib` target (not the `no_std` bin) so the host test suite
//! can pin them: the bin is built with `test = false` because it carries a
//! `panic_handler` and global allocator. `in_memmap_range` and `dtb_bounded`
//! are pure functions — a DTB/kernel overlap or an overflow here silently
//! projects over a running image, so they must be mutation-tested on the host.

#![no_std]

use minix_boot::MemoryRegion;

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

/// DTB source bound shared by both self-boot faces.
///
/// Rejects overflow, addresses outside the identity VA window, and blobs that
/// overlap the kernel image (the collected projections land in this image's
/// `.bss`, so an overlapping source would be overwritten mid-read).
pub fn dtb_bounded(
    dtb_pa: u64,
    total: usize,
    dram_base: u64,
    kern_phys_base: u64,
    kern_size: u64,
) -> bool {
    let Some(end) = dtb_pa.checked_add(total as u64) else {
        return false;
    };
    dtb_pa >= dram_base
        && end <= 0x1_0000_0000
        && (end <= kern_phys_base || dtb_pa >= kern_phys_base + kern_size)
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
    }

    #[test]
    fn dtb_bounded_accepts_a_span_below_the_kernel() {
        assert!(dtb_bounded(0x4000_0000, 0x1000, 0x4000_0000, 0x5000_0000, 0x1000));
    }

    #[test]
    fn dtb_bounded_accepts_a_span_above_the_kernel() {
        assert!(dtb_bounded(0x6000_0000, 0x1000, 0x4000_0000, 0x5000_0000, 0x1000));
    }

    /// The DTB ending exactly at `kern_phys_base` is fine; one byte later is
    /// an overlap and must be refused (the projections would land in `.bss`).
    #[test]
    fn dtb_bounded_rejects_an_overlap_at_the_kernel_boundary() {
        assert!(dtb_bounded(0x4fff_f000, 0x1000, 0x4000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x4fff_f800, 0x1000, 0x4000_0000, 0x5000_0000, 0x1000));
    }

    /// A DTB starting exactly at the kernel end is fine.
    #[test]
    fn dtb_bounded_accepts_a_span_starting_at_the_kernel_end() {
        assert!(dtb_bounded(0x5000_1000, 0x1000, 0x4000_0000, 0x5000_0000, 0x1000));
    }

    #[test]
    fn dtb_bounded_rejects_out_of_window_and_overflow() {
        assert!(!dtb_bounded(0x3fff_ffff, 0x10, 0x4000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0xffff_ffff_ffff_f000, 0x2000, 0x4000_0000, 0x5000_0000, 0x1000));
        assert!(!dtb_bounded(0x4000_0000, 0x1_0000_0000, 0x4000_0000, 0x5000_0000, 0x1000));
    }
}
