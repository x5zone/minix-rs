//! Paging extension traits
//!
//! Optional page table feature extensions, not supported by all architectures:
//! - `HugePages`: huge page support
//!
//! # Future extensions
//!
//! The following features will be added to this module when actual demand arises:
//!
//! - **`clear_dirty()`**: Page replacement algorithms (Clock/LRU) need to periodically
//!   clear the dirty bit to detect pages that have been re-written. Currently this can
//!   be done via `update_flags()`, but a dedicated method could use atomic RMW
//!   operations on x86-64 (e.g., `LOCK CMPXCHG16B`), avoiding loss of hardware
//!   updates during the read-modify-write cycle.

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
    /// Test-only constructor for controlled capability injection.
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

    /// Check the static page-size configuration behind this snapshot.
    ///
    /// Planning calls this again even for injected snapshots, so a test
    /// cannot smuggle an impossible size into the policy layer. The exact
    /// architecture-size conjuncts reject first; the ordering conjuncts
    /// (`fallback.size() <= base`, `preferred.size() <= fallback.size()`)
    /// are defensive cross-checks for an architecture whose constants might
    /// overlap and are unreachable under the current constants.
    pub fn validate(&self) -> Result<(), PageSupportError> {
        let base = PageSize::try_from_usize(A::Paging::PAGE_SIZE)
            .ok_or(PageSupportError::InvalidBasePageSize)?;
        if self.base_page_size != base {
            return Err(PageSupportError::InvalidBasePageSize);
        }
        if self.phys_addr_limit == 0 {
            return Err(PageSupportError::InvalidPhysAddrLimit);
        }
        if self.fallback.size() != A::Paging::FALLBACK_HUGE_PAGE_SIZE
            || !A::Paging::HUGE_PAGE_SIZES.contains(&self.fallback.size())
            || self.fallback.size() <= base
        {
            return Err(PageSupportError::InvalidFallback);
        }
        if self.preferred.size() != A::Paging::HUGE_PAGE_SIZE
            || !A::Paging::HUGE_PAGE_SIZES.contains(&self.preferred.size())
            || self.preferred.size() <= self.fallback.size()
        {
            return Err(PageSupportError::InvalidPreferred);
        }
        Ok(())
    }
}

/// Capability-fact errors. They describe whether the observed boot facts are
/// self-consistent; they carry no mapping-planning semantics.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum PageSupportError {
    /// `Paging::PAGE_SIZE` is not a legal `PageSize`, or disagrees with the
    /// snapshot.
    InvalidBasePageSize,
    /// No trustworthy platform physical-address bound, or the bound is zero.
    InvalidPhysAddrLimit,
    /// The fallback size is not the architecture constant, is outside the
    /// declared size set, or is not larger than the base page.
    InvalidFallback,
    /// The preferred size is not the architecture constant, is outside the
    /// declared size set, or is not larger than the fallback.
    InvalidPreferred,
}

impl core::fmt::Display for PageSupportError {
    fn fmt(&self, f: &mut core::fmt::Formatter<'_>) -> core::fmt::Result {
        match self {
            Self::InvalidBasePageSize => write!(f, "invalid base page size"),
            Self::InvalidPhysAddrLimit => write!(f, "invalid physical address limit"),
            Self::InvalidFallback => write!(f, "invalid fallback huge page size"),
            Self::InvalidPreferred => write!(f, "invalid preferred huge page size"),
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

    #[cfg(feature = "runtime-window")]
    #[test]
    fn validate_rejects_impossible_static_configurations() {
        use super::{BootPageSupport, PageSupport, PageSupportError};
        use crate::arch::boot_arch::MockBootArch;

        let base = PageSize::KIB_4;
        let fallback = PageSupport::new(PageSize::MIB_2, true);
        let preferred = PageSupport::new(PageSize::GIB_1, true);

        let zero_limit =
            BootPageSupport::<MockBootArch>::from_parts(base, 0, preferred, fallback);
        assert_eq!(
            zero_limit.validate(),
            Err(PageSupportError::InvalidPhysAddrLimit)
        );

        let wrong_base = BootPageSupport::<MockBootArch>::from_parts(
            PageSize::MIB_2,
            1 << 52,
            preferred,
            fallback,
        );
        assert_eq!(
            wrong_base.validate(),
            Err(PageSupportError::InvalidBasePageSize)
        );

        // Pin the named error variants: without these cases, changing either
        // arm to the other error would leave every host test green.
        let bad_fallback = BootPageSupport::<MockBootArch>::from_parts(
            base,
            1 << 52,
            preferred,
            PageSupport::new(PageSize::GIB_1, true),
        );
        assert_eq!(
            bad_fallback.validate(),
            Err(PageSupportError::InvalidFallback)
        );
        let bad_preferred = BootPageSupport::<MockBootArch>::from_parts(
            base,
            1 << 52,
            PageSupport::new(PageSize::MIB_2, true),
            fallback,
        );
        assert_eq!(
            bad_preferred.validate(),
            Err(PageSupportError::InvalidPreferred)
        );

        // The two ordering conjuncts in `validate` are static cross-checks
        // for architectures with different constants; they are unreachable
        // under MockBootArch and documented in `validate`, not asserted here.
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
    mod overlapping_constants {
        use super::super::{BootPageSupport, HugePages, PageSize, PageSupport, PageSupportError};
        use crate::arch::boot_arch::BootArch;
        use crate::arch::boot_dm::mock::MockBootDmInstaller;
        use crate::arch::direct_map::MockDirectMap;
        use crate::arch::paging::mock::MockPaging;
        use crate::paging::{PageFlags, PageTableError, Paging, PteChannel};
        use minix_types::{PhysBytes, VirBytes};

        struct OverlapPaging<const PREFERRED: u64, const FALLBACK: u64, const LIST: u8>(MockPaging);

        impl<const P: u64, const F: u64, const LIST: u8> Paging for OverlapPaging<P, F, LIST> {
            const PAGE_SIZE: usize = 4096;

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
            fn map(
                &mut self,
                vaddr: VirBytes,
                paddr: PhysBytes,
                flags: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.map(vaddr, paddr, flags)
            }
            fn remap(
                &mut self,
                vaddr: VirBytes,
                paddr: PhysBytes,
                flags: PageFlags,
            ) -> Result<Option<(PhysBytes, PageFlags)>, PageTableError> {
                self.0.remap(vaddr, paddr, flags)
            }
            fn unmap(&mut self, vaddr: VirBytes) -> Result<PhysBytes, PageTableError> {
                self.0.unmap(vaddr)
            }
            fn update_flags(
                &mut self,
                vaddr: VirBytes,
                flags: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.update_flags(vaddr, flags)
            }
            fn query(&self, vaddr: VirBytes) -> Option<(PhysBytes, PageFlags)> {
                self.0.query(vaddr)
            }
            fn root_paddr(&self) -> PhysBytes {
                self.0.root_paddr()
            }
            unsafe fn flush_tlb(&self) {
                self.0.flush_tlb()
            }
            unsafe fn flush_tlb_addr(&self, vaddr: VirBytes) {
                self.0.flush_tlb_addr(vaddr)
            }
        }

        impl<const P: u64, const F: u64, const LIST: u8> HugePages for OverlapPaging<P, F, LIST> {
            const HUGE_PAGE_SIZES: &'static [PageSize] = match LIST {
                0 => &[PageSize::GIB_1, PageSize::MIB_2, PageSize::KIB_4],
                1 => &[PageSize::KIB_4],
                _ => &[PageSize::MIB_2, PageSize::KIB_4],
            };
            const HUGE_PAGE_SIZE: PageSize = PageSize(P);
            const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize(F);

            fn map_huge(
                &mut self,
                vaddr: VirBytes,
                paddr: PhysBytes,
                size: PageSize,
                flags: PageFlags,
            ) -> Result<(), PageTableError> {
                self.0.map_huge(vaddr, paddr, size, flags)
            }
            fn supports_huge_page(size: PageSize) -> bool {
                MockPaging::supports_huge_page(size)
            }
        }

        struct FallbackOverlapArch;
        impl BootArch for FallbackOverlapArch {
            type Paging = OverlapPaging<{ 1 << 30 }, { 4096 }, 0>;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        struct PreferredOverlapArch;
        impl BootArch for PreferredOverlapArch {
            type Paging = OverlapPaging<{ 1 << 21 }, { 1 << 30 }, 0>;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        struct MissingFallbackArch;
        impl BootArch for MissingFallbackArch {
            type Paging = OverlapPaging<{ 1 << 30 }, { 1 << 21 }, 1>;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        struct MissingPreferredArch;
        impl BootArch for MissingPreferredArch {
            type Paging = OverlapPaging<{ 1 << 30 }, { 1 << 21 }, 2>;
            type DirectMap = MockDirectMap;
            type DmInstaller = MockBootDmInstaller;
        }

        #[test]
        fn validate_rejects_sizes_outside_the_huge_page_list() {
            let fallback = BootPageSupport::<MissingFallbackArch>::from_parts(
                PageSize::KIB_4,
                1 << 52,
                PageSupport::new(PageSize::GIB_1, true),
                PageSupport::new(PageSize::MIB_2, true),
            );
            assert_eq!(
                fallback.validate(),
                Err(PageSupportError::InvalidFallback)
            );
            let preferred = BootPageSupport::<MissingPreferredArch>::from_parts(
                PageSize::KIB_4,
                1 << 52,
                PageSupport::new(PageSize::GIB_1, true),
                PageSupport::new(PageSize::MIB_2, true),
            );
            assert_eq!(
                preferred.validate(),
                Err(PageSupportError::InvalidPreferred)
            );
        }

        #[test]
        fn validate_rejects_overlapping_ordering_conjuncts() {
            let fallback = BootPageSupport::<FallbackOverlapArch>::from_parts(
                PageSize::KIB_4,
                1 << 52,
                PageSupport::new(PageSize::GIB_1, true),
                PageSupport::new(PageSize::KIB_4, true),
            );
            assert_eq!(
                fallback.validate(),
                Err(PageSupportError::InvalidFallback)
            );
            let preferred = BootPageSupport::<PreferredOverlapArch>::from_parts(
                PageSize::KIB_4,
                1 << 52,
                PageSupport::new(PageSize::MIB_2, true),
                PageSupport::new(PageSize::GIB_1, true),
            );
            assert_eq!(
                preferred.validate(),
                Err(PageSupportError::InvalidPreferred)
            );
        }
    }
}
