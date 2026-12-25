//! Paging extension traits
//!
//! Optional page table feature extensions, not supported by all architectures:
//! - `HugePages`: huge page support

use crate::arch::boot_arch::BootArch;
use crate::paging::{PageFlags, PageTableError, Paging};
use minix_types::{PhysBytes, VirBytes};

/// A page size expressed in bytes.
///
/// A distinct type instead of a bare `usize`: huge-page sizes travel through
/// capability queries, planning, and `map_huge`, and a bare integer let a
/// byte count be confused with a page count or a shift. Construction only
/// accepts a power of two no smaller than 4 KiB, and every conversion back to
/// `usize` is fallible; there is no silently truncating `as_usize`.
#[repr(transparent)]
#[derive(Debug, Clone, Copy, PartialEq, Eq, PartialOrd, Ord, Hash)]
pub struct PageSize(u64);

impl PageSize {
    pub const KIB_4: Self = Self(4096);
    pub const MIB_2: Self = Self(1 << 21);
    pub const GIB_1: Self = Self(1 << 30);

    /// The size in bytes.
    pub const fn bytes(self) -> u64 {
        self.0
    }

    /// Build a page size from a byte count. Only powers of two no smaller
    /// than 4 KiB are page sizes.
    pub const fn try_from_bytes(bytes: u64) -> Option<Self> {
        if bytes >= 4096 && bytes.is_power_of_two() {
            Some(Self(bytes))
        } else {
            None
        }
    }

    /// Build a page size from a `usize` byte count.
    pub const fn try_from_usize(bytes: usize) -> Option<Self> {
        // `usize` never exceeds `u64` on any supported target.
        Self::try_from_bytes(bytes as u64)
    }

    /// Convert back to `usize`, failing on targets where the value does not fit.
    /// Known limitation: the `None` arm is reachable only on 32-bit targets;
    /// all supported 64-bit targets can represent every valid `PageSize` and
    /// there is no 32-bit test leg in this repository.
    pub const fn try_as_usize(self) -> Option<usize> {
        if self.0 <= usize::MAX as u64 {
            Some(self.0 as usize)
        } else {
            None
        }
    }
}

/// Const check for the static huge-page configuration of one architecture.
///
/// `BootPageSupport::validate` only re-checks run-time facts; these static
/// size relations are checked next to every `HugePages` implementation.
pub const fn huge_page_layout_is_static(
    sizes: &[PageSize],
    preferred: PageSize,
    fallback: PageSize,
) -> bool {
    let mut i = 0;
    let mut preferred_listed = false;
    let mut fallback_listed = false;
    while i < sizes.len() {
        if sizes[i].bytes() == preferred.bytes() {
            preferred_listed = true;
        }
        if sizes[i].bytes() == fallback.bytes() {
            fallback_listed = true;
        }
        i += 1;
    }
    preferred_listed
        && fallback_listed
        && fallback.bytes() > PageSize::KIB_4.bytes()
        && preferred.bytes() > fallback.bytes()
}

/// Huge page support (optional trait)
///
/// Abstracts the MMU's huge page capabilities. Each architecture provides
/// the sizes it supports, fallback sizes for when the preferred size is
/// unavailable, and the PTE flags for huge page entries.
///
/// This trait is separate from `DirectMapArch` because huge page support
/// is an MMU hardware parameter, not an address space layout decision.
pub trait HugePages: Paging {
    /// Supported huge page sizes, sorted largest first.
    const HUGE_PAGE_SIZES: &'static [PageSize];

    /// Preferred huge page size for Direct Map.
    const HUGE_PAGE_SIZE: PageSize;

    /// Fallback huge page size when the preferred size is not available.
    const FALLBACK_HUGE_PAGE_SIZE: PageSize;

    fn map_huge(
        &mut self,
        vaddr: VirBytes,
        paddr: PhysBytes,
        size: PageSize,
        flags: PageFlags,
    ) -> Result<(), PageTableError>;

    /// Whether this architecture/CPU supports the given huge page size.
    ///
    /// No default: the capability is hardware- and translation-mode-specific,
    /// so every implementation answers for itself (x86-64 additionally probes
    /// CPUID.80000001H:EDX.GBPAGES).
    fn supports_huge_page(size: PageSize) -> bool;

    /// Split the huge-page leaf covering `vaddr` into 4 KiB leaves,
    /// preserving every translation inside it (same frames, same per-leaf
    /// flags), so individual pages become available to page-granular
    /// `unmap`/`remap`.
    ///
    /// Returns `Ok(true)` when a huge leaf was split, `Ok(false)` when
    /// `vaddr` is already backed by a 4 KiB leaf or by a hole (no change).
    /// Errors only on intermediate-table allocation failure. The default is
    /// `Err(NotSupported)`; the boot ELF loader evicts identity leftovers
    /// underneath user VAs on the adopted bootstrap root.
    fn split_huge(&mut self, _vaddr: VirBytes) -> Result<bool, PageTableError> {
        Err(PageTableError::NotSupported)
    }
}

/// One page-size capability answer: the size plus whether this platform can
/// use it.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct PageSupport {
    size: PageSize,
    supported: bool,
}

impl PageSupport {
    pub const fn new(size: PageSize, supported: bool) -> Self {
        Self { size, supported }
    }

    pub const fn size(&self) -> PageSize {
        self.size
    }

    pub const fn supported(&self) -> bool {
        self.supported
    }
}

/// System-level page-size facts for one boot.
///
/// This snapshot answers "what does this platform support", never "what this
/// boot chose". Planning consumes it and produces policies; the snapshot
/// itself carries no alignment or mapping decision. It is not a permanent
/// capability cache — runtime callers still query
/// [`HugePages::supports_huge_page`] directly.
pub struct BootPageSupport<A: BootArch> {
    base_page_size: PageSize,
    phys_addr_limit: u64,
    preferred: PageSupport,
    fallback: PageSupport,
    _arch: core::marker::PhantomData<fn() -> A>,
}

impl<A: BootArch> Copy for BootPageSupport<A> {}

impl<A: BootArch> Clone for BootPageSupport<A> {
    fn clone(&self) -> Self {
        *self
    }
}

impl<A: BootArch> core::fmt::Debug for BootPageSupport<A> {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        f.debug_struct("BootPageSupport")
            .field("base_page_size", &self.base_page_size)
            .field("phys_addr_limit", &self.phys_addr_limit)
            .field("preferred", &self.preferred)
            .field("fallback", &self.fallback)
            .finish()
    }
}

impl<A: BootArch> BootPageSupport<A> {
    /// Test-only constructor for run-time capability injection: host tests
    /// vary the capability answer and the physical-address bound, not the
    /// static architecture constants.
    #[cfg(any(test, feature = "test-support"))]
    pub const fn from_parts(
        base_page_size: PageSize,
        phys_addr_limit: u64,
        preferred: PageSupport,
        fallback: PageSupport,
    ) -> Self {
        Self {
            base_page_size,
            phys_addr_limit,
            preferred,
            fallback,
            _arch: core::marker::PhantomData,
        }
    }

    pub const fn base_page_size(&self) -> PageSize {
        self.base_page_size
    }

    pub const fn phys_addr_limit(&self) -> u64 {
        self.phys_addr_limit
    }

    pub const fn preferred(&self) -> PageSupport {
        self.preferred
    }

    pub const fn fallback(&self) -> PageSupport {
        self.fallback
    }

    /// Check the run-time capability fact behind this snapshot.
    ///
    /// Static page-size relations are compile-time constants of `A::Paging`
    /// and are asserted next to each `HugePages` implementation; re-checking
    /// them here would be a tautology. The platform physical-address bound is
    /// a run-time answer and can be untrusted, so it is checked here.
    pub fn validate(&self) -> Result<(), PageSupportError> {
        if self.phys_addr_limit == 0 {
            return Err(PageSupportError::InvalidPhysAddrLimit);
        }
        Ok(())
    }

}

/// Capability-fact errors. They describe whether the observed boot facts are
/// self-consistent; they carry no mapping-planning semantics.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PageSupportError {
    /// `Paging::PAGE_SIZE` is not a legal `PageSize` for the target.
    InvalidBasePageSize,
    /// No trustworthy platform physical-address bound, or the bound is zero.
    InvalidPhysAddrLimit,
}

impl core::fmt::Display for PageSupportError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Self::InvalidBasePageSize => write!(f, "invalid base page size"),
            Self::InvalidPhysAddrLimit => write!(f, "invalid physical address limit"),
        }
    }
}

/// Collect this boot's capability facts.
///
/// Reads the target translation configuration's static sizes, the
/// platform-level physical-address bound, and the hardware capability answers.
/// It does not read the kernel image layout, does not check alignment, and
/// does not choose a page size.
pub fn detect_boot_page_support<A: BootArch>() -> Result<BootPageSupport<A>, PageSupportError> {
    let base_page_size = PageSize::try_from_usize(A::Paging::PAGE_SIZE)
        .ok_or(PageSupportError::InvalidBasePageSize)?;
    let phys_addr_limit = A::Paging::phys_addr_limit()
        .map_err(|_| PageSupportError::InvalidPhysAddrLimit)?;
    let support = BootPageSupport {
        base_page_size,
        phys_addr_limit,
        preferred: PageSupport::new(
            A::Paging::HUGE_PAGE_SIZE,
            A::Paging::supports_huge_page(A::Paging::HUGE_PAGE_SIZE),
        ),
        fallback: PageSupport::new(
            A::Paging::FALLBACK_HUGE_PAGE_SIZE,
            A::Paging::supports_huge_page(A::Paging::FALLBACK_HUGE_PAGE_SIZE),
        ),
        _arch: core::marker::PhantomData,
    };
    // Defensive re-check; MockBootArch constants are legal, so tests validate() directly.
    support.validate()?;
    Ok(support)
}

#[cfg(test)]
mod page_size_tests {
    use super::PageSize;

    #[test]
    fn named_sizes_have_their_byte_values() {
        assert_eq!(PageSize::KIB_4.bytes(), 4096);
        assert_eq!(PageSize::MIB_2.bytes(), 1 << 21);
        assert_eq!(PageSize::GIB_1.bytes(), 1 << 30);
    }

    #[test]
    fn construction_rejects_non_powers_of_two_and_sub_page_sizes() {
        assert_eq!(PageSize::try_from_bytes(0), None);
        assert_eq!(PageSize::try_from_bytes(2048), None);
        assert_eq!(PageSize::try_from_bytes(3000), None);
        assert_eq!(PageSize::try_from_bytes(4095), None);
        assert_eq!(PageSize::try_from_bytes(6144), None);
        assert_eq!(PageSize::try_from_bytes(4096), Some(PageSize::KIB_4));
        assert_eq!(PageSize::try_from_bytes(8192), Some(PageSize(8192)));
    }

    #[cfg(feature = "runtime-window")]
    #[test]
    fn detect_reports_the_mock_platform_facts() {
        use super::{detect_boot_page_support, BootPageSupport};
        use crate::arch::boot_arch::MockBootArch;

        let support: BootPageSupport<MockBootArch> =
            detect_boot_page_support::<MockBootArch>().unwrap();
        assert_eq!(support.base_page_size(), PageSize::KIB_4);
        assert_eq!(support.phys_addr_limit(), 1u64 << 52);
        assert_eq!(support.preferred().size(), PageSize::GIB_1);
        assert!(support.preferred().supported());
        assert_eq!(support.fallback().size(), PageSize::MIB_2);
        assert!(support.fallback().supported());
        assert_eq!(support.validate(), Ok(()));
    }

    #[cfg(feature = "runtime-window")]
    #[test]
    fn detect_rejects_untrusted_phys_addr_limit() {
        use super::{PageSupportError, detect_boot_page_support};
        use crate::arch::boot_arch::MockBootArch;
        use crate::arch::paging::mock::set_phys_addr_limit_failure;

        set_phys_addr_limit_failure(true);
        let result = detect_boot_page_support::<MockBootArch>();
        set_phys_addr_limit_failure(false);
        assert_eq!(result.err(), Some(PageSupportError::InvalidPhysAddrLimit));
    }

    #[test]
    fn usize_round_trip_is_checked_not_truncating() {
        for size in [PageSize::KIB_4, PageSize::MIB_2, PageSize::GIB_1] {
            assert_eq!(
                PageSize::try_from_usize(size.bytes() as usize),
                Some(size)
            );
            assert_eq!(size.try_as_usize(), Some(size.bytes() as usize));
        }
        assert_eq!(PageSize::try_from_usize(0), None);
        // On 64-bit hosts every valid PageSize fits usize, so no host test
        // can distinguish the guard from an unconditional `Some`; the `None`
        // arm stays a documented known limitation for 32-bit targets.
    }

    #[cfg(feature = "runtime-window")]
    #[test]
    fn validate_rejects_zero_phys_addr_limit() {
        use super::{BootPageSupport, PageSize, PageSupport, PageSupportError};
        use crate::arch::boot_arch::MockBootArch;
        let support = BootPageSupport::<MockBootArch>::from_parts(
            PageSize::KIB_4,
            0,
            PageSupport::new(PageSize::GIB_1, true),
            PageSupport::new(PageSize::MIB_2, true),
        );
        assert_eq!(
            support.validate(),
            Err(PageSupportError::InvalidPhysAddrLimit)
        );
    }

    #[test]
    fn huge_page_layout_checks_all_four_static_conditions() {
        use super::{huge_page_layout_is_static, PageSize};
        // Fallback missing from the declared list.
        assert!(!huge_page_layout_is_static(
            &[PageSize::GIB_1],
            PageSize::GIB_1,
            PageSize::MIB_2
        ));
        assert!(huge_page_layout_is_static(
            &[PageSize::GIB_1, PageSize::MIB_2],
            PageSize::GIB_1,
            PageSize::MIB_2
        ));
        // Preferred missing from the declared list.
        assert!(!huge_page_layout_is_static(
            &[PageSize::MIB_2, PageSize::KIB_4],
            PageSize::GIB_1,
            PageSize::MIB_2
        ));
        // Fallback equal to the base page is not a huge page.
        assert!(!huge_page_layout_is_static(
            &[PageSize::GIB_1, PageSize::KIB_4],
            PageSize::GIB_1,
            PageSize::KIB_4
        ));
        // Preferred equal to fallback is not a strictly ordered pair.
        assert!(!huge_page_layout_is_static(
            &[PageSize::GIB_1],
            PageSize::GIB_1,
            PageSize::GIB_1
        ));
        // Preferred smaller than fallback (reversed ordering).
        assert!(!huge_page_layout_is_static(
            &[PageSize::GIB_1, PageSize::MIB_2],
            PageSize::MIB_2,
            PageSize::GIB_1
        ));
    }

    #[cfg(feature = "runtime-window")]
    #[test]
    fn default_split_huge_reports_not_supported() {
        use super::HugePages;
        use crate::arch::paging::mock::MockPaging;
        use crate::paging::{PageTableError, Paging, PteChannel};
        use minix_types::{PhysBytes, VirBytes};
        let mut p = MockPaging::new_from_page(PhysBytes(0x1000), PteChannel::Identity);
        assert_eq!(
            p.split_huge(VirBytes(0x2000)).err(),
            Some(PageTableError::NotSupported)
        );
    }


    #[cfg(feature = "runtime-window")]
    mod bad_base_arch {
        use super::super::{detect_boot_page_support, HugePages, PageSize, PageSupportError};
        use crate::arch::boot_arch::BootArch;
        use crate::arch::boot_dm::mock::MockBootDmInstaller;
        use crate::arch::direct_map::MockDirectMap;
        use crate::arch::paging::mock::MockPaging;
        use crate::paging::{PageFlags, PageTableError, Paging, PteChannel};
        use minix_types::{PhysBytes, VirBytes};

        struct BadBasePaging(MockPaging);

        impl Paging for BadBasePaging {
            const PAGE_SIZE: usize = 3000;

            fn phys_addr_limit() -> Result<u64, PageTableError> {
                MockPaging::phys_addr_limit()
            }
            fn validate_virtual_range(base: u64, len: u64) -> Result<(), PageTableError> {
                MockPaging::validate_virtual_range(base, len)
            }
            fn new() -> Result<Self, PageTableError> {
                Ok(Self(MockPaging::new()?))
            }
            fn new_from_page(root_page: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::new_from_page(root_page, channel))
            }
            fn from_active_root(root_phys: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::from_active_root(root_phys, channel))
            }
            unsafe fn enable(&self) -> PhysBytes {
                self.0.enable()
            }
            unsafe fn destroy(self) {
                self.0.destroy()
            }
            fn is_supervisor_va(&self, va: VirBytes) -> bool {
                self.0.is_supervisor_va(va)
            }
            fn is_inherited(&self) -> bool {
                self.0.is_inherited()
            }
            fn map(&mut self, v: VirBytes, p: PhysBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.map(v, p, f)
            }
            fn remap(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                f: PageFlags,
            ) -> Result<Option<(PhysBytes, PageFlags)>, PageTableError> {
                self.0.remap(v, p, f)
            }
            fn unmap(&mut self, v: VirBytes) -> Result<PhysBytes, PageTableError> {
                self.0.unmap(v)
            }
            fn update_flags(&mut self, v: VirBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.update_flags(v, f)
            }
            fn query(&self, v: VirBytes) -> Option<(PhysBytes, PageFlags)> {
                self.0.query(v)
            }
            fn root_paddr(&self) -> PhysBytes {
                self.0.root_paddr()
            }
            unsafe fn flush_tlb(&self) {
                self.0.flush_tlb()
            }
            unsafe fn flush_tlb_addr(&self, v: VirBytes) {
                self.0.flush_tlb_addr(v)
            }
        }

        impl HugePages for BadBasePaging {
            const HUGE_PAGE_SIZES: &'static [PageSize] =
                &[PageSize::GIB_1, PageSize::MIB_2];
            const HUGE_PAGE_SIZE: PageSize = PageSize::GIB_1;
            const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize::MIB_2;
            fn map_huge(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                s: PageSize,
                f: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.map_huge(v, p, s, f)
            }
            fn supports_huge_page(size: PageSize) -> bool {
                MockPaging::supports_huge_page(size)
            }
        }

        struct BadBaseArch;
        impl BootArch for BadBaseArch {
            type Paging = BadBasePaging;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        #[test]
        fn detect_rejects_non_page_size_base() {
            assert_eq!(
                detect_boot_page_support::<BadBaseArch>().err(),
                Some(PageSupportError::InvalidBasePageSize)
            );
        }
    }

    #[cfg(feature = "runtime-window")]
    mod unsupported_preferred {
        use super::super::{detect_boot_page_support, HugePages, PageSize};
        use crate::arch::boot_arch::BootArch;
        use crate::arch::boot_dm::mock::MockBootDmInstaller;
        use crate::arch::direct_map::MockDirectMap;
        use crate::arch::paging::mock::MockPaging;
        use crate::paging::{PageFlags, PageTableError, Paging, PteChannel};
        use minix_types::{PhysBytes, VirBytes};

        struct NoGibPaging(MockPaging);

        impl Paging for NoGibPaging {
            const PAGE_SIZE: usize = MockPaging::PAGE_SIZE;

            fn phys_addr_limit() -> Result<u64, PageTableError> {
                MockPaging::phys_addr_limit()
            }
            fn validate_virtual_range(base: u64, len: u64) -> Result<(), PageTableError> {
                MockPaging::validate_virtual_range(base, len)
            }
            fn new() -> Result<Self, PageTableError> {
                Ok(Self(MockPaging::new()?))
            }
            fn new_from_page(root_page: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::new_from_page(root_page, channel))
            }
            fn from_active_root(root_phys: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::from_active_root(root_phys, channel))
            }
            unsafe fn enable(&self) -> PhysBytes {
                self.0.enable()
            }
            unsafe fn destroy(self) {
                self.0.destroy()
            }
            fn is_supervisor_va(&self, va: VirBytes) -> bool {
                self.0.is_supervisor_va(va)
            }
            fn is_inherited(&self) -> bool {
                self.0.is_inherited()
            }
            fn map(&mut self, v: VirBytes, p: PhysBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.map(v, p, f)
            }
            fn remap(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                f: PageFlags,
            ) -> Result<Option<(PhysBytes, PageFlags)>, PageTableError> {
                self.0.remap(v, p, f)
            }
            fn unmap(&mut self, v: VirBytes) -> Result<PhysBytes, PageTableError> {
                self.0.unmap(v)
            }
            fn update_flags(&mut self, v: VirBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.update_flags(v, f)
            }
            fn query(&self, v: VirBytes) -> Option<(PhysBytes, PageFlags)> {
                self.0.query(v)
            }
            fn root_paddr(&self) -> PhysBytes {
                self.0.root_paddr()
            }
            unsafe fn flush_tlb(&self) {
                self.0.flush_tlb()
            }
            unsafe fn flush_tlb_addr(&self, v: VirBytes) {
                self.0.flush_tlb_addr(v)
            }
        }

        impl HugePages for NoGibPaging {
            const HUGE_PAGE_SIZES: &'static [PageSize] =
                &[PageSize::GIB_1, PageSize::MIB_2];
            const HUGE_PAGE_SIZE: PageSize = PageSize::GIB_1;
            const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize::MIB_2;
            fn map_huge(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                s: PageSize,
                f: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.map_huge(v, p, s, f)
            }
            fn supports_huge_page(size: PageSize) -> bool {
                size == PageSize::MIB_2
            }
        }

        struct NoGibArch;
        impl BootArch for NoGibArch {
            type Paging = NoGibPaging;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        #[test]
        fn detect_reports_unsupported_preferred_with_supported_fallback() {
            let support = detect_boot_page_support::<NoGibArch>().unwrap();
            assert!(!support.preferred().supported());
            assert!(support.fallback().supported());
        }
    }

    #[cfg(feature = "runtime-window")]
    mod zero_limit {
        use super::super::{detect_boot_page_support, HugePages, PageSize, PageSupportError};
        use crate::arch::boot_arch::BootArch;
        use crate::arch::boot_dm::mock::MockBootDmInstaller;
        use crate::arch::direct_map::MockDirectMap;
        use crate::arch::paging::mock::MockPaging;
        use crate::paging::{PageFlags, PageTableError, Paging, PteChannel};
        use minix_types::{PhysBytes, VirBytes};

        struct ZeroLimitPaging(MockPaging);

        impl Paging for ZeroLimitPaging {
            const PAGE_SIZE: usize = MockPaging::PAGE_SIZE;

            fn phys_addr_limit() -> Result<u64, PageTableError> {
                Ok(0)
            }
            fn validate_virtual_range(base: u64, len: u64) -> Result<(), PageTableError> {
                MockPaging::validate_virtual_range(base, len)
            }
            fn new() -> Result<Self, PageTableError> {
                Ok(Self(MockPaging::new()?))
            }
            fn new_from_page(root_page: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::new_from_page(root_page, channel))
            }
            fn from_active_root(root_phys: PhysBytes, channel: PteChannel) -> Self {
                Self(MockPaging::from_active_root(root_phys, channel))
            }
            unsafe fn enable(&self) -> PhysBytes {
                self.0.enable()
            }
            unsafe fn destroy(self) {
                self.0.destroy()
            }
            fn is_supervisor_va(&self, va: VirBytes) -> bool {
                self.0.is_supervisor_va(va)
            }
            fn is_inherited(&self) -> bool {
                self.0.is_inherited()
            }
            fn map(&mut self, v: VirBytes, p: PhysBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.map(v, p, f)
            }
            fn remap(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                f: PageFlags,
            ) -> Result<Option<(PhysBytes, PageFlags)>, PageTableError> {
                self.0.remap(v, p, f)
            }
            fn unmap(&mut self, v: VirBytes) -> Result<PhysBytes, PageTableError> {
                self.0.unmap(v)
            }
            fn update_flags(&mut self, v: VirBytes, f: PageFlags) -> Result<(), PageTableError> {
                self.0.update_flags(v, f)
            }
            fn query(&self, v: VirBytes) -> Option<(PhysBytes, PageFlags)> {
                self.0.query(v)
            }
            fn root_paddr(&self) -> PhysBytes {
                self.0.root_paddr()
            }
            unsafe fn flush_tlb(&self) {
                self.0.flush_tlb()
            }
            unsafe fn flush_tlb_addr(&self, v: VirBytes) {
                self.0.flush_tlb_addr(v)
            }
        }

        impl HugePages for ZeroLimitPaging {
            const HUGE_PAGE_SIZES: &'static [PageSize] =
                &[PageSize::GIB_1, PageSize::MIB_2];
            const HUGE_PAGE_SIZE: PageSize = PageSize::GIB_1;
            const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize::MIB_2;
            fn map_huge(
                &mut self,
                v: VirBytes,
                p: PhysBytes,
                s: PageSize,
                f: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.map_huge(v, p, s, f)
            }
            fn supports_huge_page(size: PageSize) -> bool {
                MockPaging::supports_huge_page(size)
            }
        }

        struct ZeroLimitArch;
        impl BootArch for ZeroLimitArch {
            type Paging = ZeroLimitPaging;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        #[test]
        fn detect_rejects_zero_phys_addr_limit_from_platform() {
            assert_eq!(
                detect_boot_page_support::<ZeroLimitArch>().err(),
                Some(PageSupportError::InvalidPhysAddrLimit)
            );
        }
    }
}
