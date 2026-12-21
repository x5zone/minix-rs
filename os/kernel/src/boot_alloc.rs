//! Boot-stage page table page allocator.
//!
//! Simple bump allocator with identity mapping (VA = PA).
//! Registered by `arch_boot_impl` before the first `map_huge` call.
//! After VM initialization, the allocator is replaced via `pt_alloc::register()`.
//!
//! # Design
//!
//! The allocator state lives in [`BootAlloc`] so tests can instantiate
//! isolated instances without interfering with each other. The production
//! path uses a single global `static` accessed via [`boot_pt_alloc`] /
//! [`init_boot_pt_alloc`].
//!
//! # Concurrency safety
//!
//! Boot stage is single-threaded (only one CPU runs, no SMP yet).
//! `AtomicU64` is used instead of `static mut` to avoid Rust 2024 edition
//! UB. It does **not** make the bump sequence safe under concurrent callers:
//! each operation reloads the shared [`BumpRegion`] value, allocates, and
//! stores the cursor back, which is not linearizable. Treat the allocator as
//! boot-only and single-threaded; a future SMP path needs a CAS loop or a
//! per-CPU allocator.

use core::sync::atomic::{AtomicU64, Ordering};
use minix_arch::paging::PageTableError;
use minix_boot::{BUMP_PAGE_SIZE, BumpRegion};
use minix_types::{PhysBytes, VirBytes};

/// Boot-stage bump allocator state.
///
/// Encapsulates the `[base, end)` range and a `next` cursor so that tests
/// can create independent instances without sharing global state. The
/// production kernel uses a single `static` instance via
/// [`boot_pt_alloc`] / [`init_boot_pt_alloc`].
pub struct BootAlloc {
    base: AtomicU64,
    next: AtomicU64,
    end: AtomicU64,
}

impl BootAlloc {
    /// Create an empty allocator (zero-length range → all allocations fail).
    pub const fn new() -> Self {
        Self {
            base: AtomicU64::new(0),
            next: AtomicU64::new(0),
            end: AtomicU64::new(0),
        }
    }

    /// Snapshot the three atomics as a [`BumpRegion`].
    fn snapshot(&self) -> BumpRegion {
        BumpRegion::resumed(
            self.base.load(Ordering::Acquire),
            self.next.load(Ordering::Acquire),
            self.end.load(Ordering::Acquire),
        )
    }

    /// Resume a bump allocator whose region was already partly consumed by a
    /// previous stage (the cross-image handoff).
    ///
    /// The boot-shim builds the bootstrap page tables from this bump region and
    /// then hands off to the high-half kernel image, which links its *own* copy
    /// of this allocator (separate `.bss`). Without resuming the cursor, the
    /// kernel image would re-hand-out pages the boot-shim's page tables already
    /// occupy. `next` is the boot-shim's post-build cursor.
    ///
    /// The three values arrive from the cross-image wire payload, so they are
    /// validated here rather than trusted: `base < end && base <= next <= end`
    /// must hold, otherwise `alloc` would hand out pages outside the declared
    /// region (and `region` would report an inverted range to DM coverage).
    /// Boot is single-threaded, so the check is a fail-fast `assert!`.
    pub fn resume(&self, base: u64, next: u64, end: u64) {
        assert!(
            BumpRegion::resumed(base, next, end).is_consistent(),
            "BootAlloc::resume: inconsistent region base={base:#x} next={next:#x} end={end:#x}"
        );
        self.base.store(base, Ordering::Release);
        self.next.store(next, Ordering::Release);
        self.end.store(end, Ordering::Release);
    }

    /// The configured bump region `[base, end)`, or `None` if uninitialized.
    ///
    /// Boot-path access for DM coverage candidate registration: the bump
    /// region is an explicit bootstrap PhysAccess range (it never appears
    /// in a conventional memmap), so the DM establishment path needs its
    /// bounds (`07-paging_init_design` §6.1 two-source union).
    pub fn region(&self) -> Option<(u64, u64)> {
        let region = self.snapshot();
        // Only a completely untouched instance is uninitialized. A corrupted
        // resume must not slip past the consistency assert just because its
        // end happens to be zero.
        if region.start() == 0 && region.next() == 0 && region.end() == 0 {
            return None;
        }
        assert!(
            region.is_consistent(),
            "BootAlloc::region: inconsistent region base={:#x} next={:#x} end={:#x}",
            region.start(),
            region.next(),
            region.end()
        );
        Some((region.start(), region.end()))
    }

    /// Raw `next` cursor (physical address of the next free page); zero
    /// before initialization, matching the state the cross-image handoff
    /// patches into the envelope.
    pub fn next(&self) -> u64 {
        self.next.load(Ordering::Acquire)
    }

    /// Bytes handed out so far (`next − base`).
    ///
    /// Reported as `kernel_allocated_bytes_dynamic` in the VM boot handoff
    /// (C: `cbi->n_dynamic`, pg_utils.c — every boot page-table page
    /// the kernel allocated while mapping itself).
    pub fn used_bytes(&self) -> u64 {
        self.snapshot().used_bytes()
    }

    /// Allocate a zero-filled 4 KiB page with identity mapping (VA = PA).
    ///
    /// Returns `(phys, virt)` where `virt == phys`.
    pub fn alloc(&self) -> Result<(PhysBytes, VirBytes), PageTableError> {
        // Rebuild the shared bump-region value from this instance's atomic
        // state, run the common arithmetic, and store the cursor back. Boot
        // is single-threaded, so the load/check/store sequence is equivalent
        // to the allocation's atomic step.
        let mut region = self.snapshot();
        // Fail-closed: init/resume/region all validate consistency, but alloc
        // rebuilt the region from atomics and could otherwise hand out a page
        // from a corrupted cross-image cursor before the unsafe zero-fill.
        if !region.is_consistent() {
            return Err(PageTableError::AllocationFailed);
        }
        let Some(pa) = region.alloc_pages(1) else {
            return Err(PageTableError::AllocationFailed);
        };
        self.next.store(region.next(), Ordering::Release);
        // Zero-fill the page. In test mode, skip the write (no real memory).
        #[cfg(not(test))]
        // SAFETY: pa is a valid, 4KB-aligned physical address returned by the
        // bump allocator. Under identity mapping (boot stage), VA=PA, so the
        // pointer is valid. The page is not aliased by any other live reference.
        unsafe {
            core::ptr::write_bytes(pa as *mut u8, 0, BUMP_PAGE_SIZE as usize)
        };
        Ok((PhysBytes(pa), VirBytes(pa)))
    }
}

// ── Global instance (production path) ──

static BOOT_ALLOC: BootAlloc = BootAlloc::new();

/// Allocate a zero-filled page for an intermediate page table (bump, identity).
///
/// Returns `(phys, virt)` where `virt == phys` (identity mapping).
/// Called by Paging implementations via `pt_alloc::alloc_pt_page()`.
///
/// Delegates to the global [`BootAlloc`] instance.
pub fn boot_pt_alloc() -> Result<(PhysBytes, VirBytes), PageTableError> {
    BOOT_ALLOC.alloc()
}

/// Initialize the boot-stage bump allocator range.
///
/// Must be called before any `map_huge` or `map` operation.
/// The caller provides a contiguous physical range that is free
/// and identity-mapped (typically a region from `KernelInfo.memmap`).
pub fn init_boot_pt_alloc(base: u64, end: u64) {
    BOOT_ALLOC.resume(base, base, end);
}

/// The configured boot bump region `[base, end)` (source-2 DM candidate).
///
/// `None` before [`init_boot_pt_alloc`] — the DM establishment path runs
/// strictly after allocator registration (Step 0 of `arch_boot_impl`).
pub fn boot_alloc_region() -> Option<(u64, u64)> {
    BOOT_ALLOC.region()
}

/// Bytes handed out by the global boot allocator so far.
///
/// Zero before [`init_boot_pt_alloc`]. Consumed by the VM boot handoff
/// (`kernel_allocated_bytes_dynamic`) and by the cross-image handoff (the
/// boot-shim records the cursor so the kernel image can resume).
pub fn boot_alloc_used_bytes() -> u64 {
    BOOT_ALLOC.used_bytes()
}

/// Raw `next` cursor of the global boot allocator (zero before init).
pub fn boot_alloc_next() -> u64 {
    BOOT_ALLOC.next()
}

/// Resume the global boot allocator from a cross-image handoff.
///
/// Entry used by the high-half kernel image (all three cross-image
/// architectures, via the shared `arch_boot_resume_v1`) to continue the bump
/// region the boot-shim left off in. Must be called before the image's first
/// `map`/`map_huge`.
pub fn resume_boot_pt_alloc(base: u64, next: u64, end: u64) {
    BOOT_ALLOC.resume(base, next, end);
}

#[cfg(test)]
mod tests {
    use super::*;

    /// Verify that sequential allocations return contiguous pages
    /// with identity mapping (virt == phys).
    #[test]
    fn test_sequential_allocation() {
        let alloc = BootAlloc::new();
        alloc.resume(0x1000_0000, 0x1000_0000, 0x1000_0000 + 0x3000); // 3 pages

        let (pa0, va0) = alloc.alloc().unwrap();
        assert_eq!(pa0.0, 0x1000_0000, "first page at base");
        assert_eq!(va0.0, 0x1000_0000, "identity: virt == phys");

        let (pa1, va1) = alloc.alloc().unwrap();
        assert_eq!(pa1.0, 0x1000_1000, "second page at base + 4KB");
        assert_eq!(va1.0, 0x1000_1000, "identity: virt == phys");

        let (pa2, va2) = alloc.alloc().unwrap();
        assert_eq!(pa2.0, 0x1000_2000, "third page at base + 8KB");
        assert_eq!(va2.0, 0x1000_2000, "identity: virt == phys");
    }

    /// Verify that allocation fails when the bump region is exhausted.
    #[test]
    fn test_allocation_exhaustion() {
        let alloc = BootAlloc::new();
        alloc.resume(0x2000_0000, 0x2000_0000, 0x2000_0000 + 0x2000); // 2 pages

        let _ = alloc.alloc().unwrap();
        let _ = alloc.alloc().unwrap();
        let result = alloc.alloc();
        assert!(result.is_err(), "should fail when bump region exhausted");
        match result {
            Err(PageTableError::AllocationFailed) => {}
            other => panic!("expected AllocationFailed, got {:?}", other),
        }
    }

    /// Verify that `resume` rejects a zero-size region.
    #[test]
    #[should_panic(expected = "BootAlloc::resume")]
    fn test_zero_size_region() {
        let alloc = BootAlloc::new();
        alloc.resume(0x3000_0000, 0x3000_0000, 0x3000_0000); // zero size
    }

    /// Verify that re-initialization resets the allocator state.
    #[test]
    fn test_reinitialization() {
        let alloc = BootAlloc::new();
        alloc.resume(0x4000_0000, 0x4000_0000, 0x4000_0000 + 0x1000); // 1 page
        let _ = alloc.alloc().unwrap();

        // Re-init with a new range
        alloc.resume(0x5000_0000, 0x5000_0000, 0x5000_0000 + 0x1000); // 1 page
        let (pa, va) = alloc.alloc().unwrap();
        assert_eq!(
            pa.0, 0x5000_0000,
            "after reinit, allocation starts at new base"
        );
        assert_eq!(va.0, 0x5000_0000, "identity mapping preserved after reinit");
    }

    /// Verify that each allocation advances by exactly one page (4KB).
    #[test]
    fn test_page_size_alignment() {
        let alloc = BootAlloc::new();
        alloc.resume(0x6000_0000, 0x6000_0000, 0x6000_0000 + 0x5000); // 5 pages

        let mut prev = 0u64;
        for i in 0..5 {
            let (pa, _) = alloc.alloc().unwrap();
            if i > 0 {
                assert_eq!(
                    pa.0 - prev,
                    0x1000,
                    "each allocation advances by exactly 4KB"
                );
            }
            prev = pa.0;
        }
    }

    /// A legal cross-image resume keeps the handed-over cursor: the region is
    /// reported intact, the consumed prefix is accounted, and the next
    /// allocation continues at `next` (never re-hands-out boot-shim pages).
    #[test]
    fn test_resume_accepts_consistent_range() {
        let alloc = BootAlloc::new();
        alloc.resume(0x7000_0000, 0x7000_3000, 0x7000_8000);

        assert_eq!(alloc.region(), Some((0x7000_0000, 0x7000_8000)));
        assert_eq!(alloc.used_bytes(), 0x3000);
        let (pa, _) = alloc.alloc().unwrap();
        assert_eq!(
            pa.0, 0x7000_3000,
            "resume must continue at the handoff cursor"
        );
    }

    /// Inverted region: `base > end` would make `region()` report an inverted
    /// range to the DM-coverage candidate registration.
    #[test]
    #[should_panic(expected = "BootAlloc::resume")]
    fn test_resume_rejects_inverted_range() {
        let alloc = BootAlloc::new();
        alloc.resume(0x8000_0000, 0x8000_1000, 0x7000_0000);
    }

    /// Cursor below the base: `alloc` would hand out pages outside the
    /// declared region all the way up to `end`.
    #[test]
    #[should_panic(expected = "BootAlloc::resume")]
    fn test_resume_rejects_cursor_below_base() {
        let alloc = BootAlloc::new();
        alloc.resume(0x8000_0000, 0x7000_f000, 0x8000_1000);
    }

    /// Cursor past the end: the declared remainder is already exhausted, so
    /// the wire payload is inconsistent.
    #[test]
    #[should_panic(expected = "BootAlloc::resume")]
    fn test_resume_rejects_cursor_past_end() {
        let alloc = BootAlloc::new();
        alloc.resume(0x8000_0000, 0x8000_2000, 0x8000_1000);
    }

    /// `region()` re-checks consistency: a corrupted end below the base after
    /// a valid resume fails at the read site, not only at `resume`.
    #[test]
    #[should_panic(expected = "BootAlloc::region")]
    fn test_region_rejects_corrupted_inverted_range() {
        let alloc = BootAlloc::new();
        alloc.resume(0x9000_0000, 0x9000_0000, 0x9000_1000);
        alloc.end.store(0x8000_0000, Ordering::Relaxed);
        let _ = alloc.region();
    }

    #[test]
    #[should_panic(expected = "BootAlloc::region")]
    fn test_region_rejects_corrupted_zero_end() {
        let alloc = BootAlloc::new();
        alloc.resume(0x9000_0000, 0x9000_0000, 0x9000_1000);
        alloc.end.store(0, Ordering::Relaxed);
        let _ = alloc.region();
    }

    #[test]
    #[should_panic(expected = "BootAlloc::region")]
    fn test_region_rejects_cursor_past_end() {
        let a = BootAlloc::new(); a.resume(0xA000_0000, 0xA000_0000, 0xA000_2000);
        a.next.store(0xA000_3000, Ordering::Relaxed);
        let _ = a.region();
    }

    #[test]
    fn test_fresh_allocator_reports_uninitialized_and_zero() {
        let a = BootAlloc::new();
        assert_eq!(a.region(), None);
        assert_eq!(a.next(), 0);
        assert_eq!(a.used_bytes(), 0);
    }

    #[test]
    fn test_alloc_fails_closed_on_corrupted_cursor() {
        // A corrupted cursor inside the range but not 4 KiB aligned must be
        // rejected by the consistency guard (alloc_pages alone would hand it
        // to the unsafe zero-fill).
        let alloc = BootAlloc::new();
        alloc.resume(0xA000_0000, 0xA000_0000, 0xA000_2000);
        alloc.next.store(0xA000_0800, core::sync::atomic::Ordering::Relaxed);
        assert!(alloc.alloc().is_err());
        // Fail-closed must not advance the cursor: a rejected allocation
        // leaves the allocator state untouched for a later successful call.
        assert_eq!(alloc.next(), 0xA000_0800);
    }
}
