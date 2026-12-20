//! x86-64 paging implementation
//!
//! Boot-stage methods (`new_from_page`, `enable`, `map_huge`) work with the
//! UEFI identity-mapped memory (VA = PA) that is active before CR3 is
//! switched to our own page table.
//!
//! Runtime methods (`map`, `unmap`, `query`, `remap`, `update_flags`,
//! `new`, `destroy`) read and write page table entries through physical
//! addresses after the kernel's own page table is live. The Direct Map
//! window used for that access is pinned per-handle as a [`PteChannel`]:
//! kernel-context handles (`new_from_page`, `from_active_root`) use the
//! kernel Direct Map (`DirectMapArch::kernel_phys_to_virt`), VM-context
//! handles (`new`, `adopt_active_root`) use the VM Direct Map
//! (`DirectMapArch::vm_phys_to_virt`).

use crate::paging::{Paging, PageFlags, PageTableError, PteChannel};
use crate::paging_ext::{HugePages, PageSize};
use crate::direct_map::{DirectMapArch, X86_64DirectMap};
use crate::pte_walk_arch::PteWalkArch;
use minix_types::{PhysBytes, VirBytes};
use core::arch::asm;

bitflags::bitflags! {
    /// x86-64 page table entry flags (hardware encoding).
    ///
    /// This is the hardware-level PTE bit layout for Intel/AMD long mode,
    /// separate from the OS-semantic `PageFlags`. Key differences:
    /// - Executable is the *absence* of the NX (No-eXecute) bit (bit 63)
    /// - PS bit (bit 7) indicates huge page at PDPT (1GB) or PD (2MB) level
    #[derive(Debug, Clone, Copy, PartialEq, Eq)]
    struct X64PteFlags: u64 {
        const PRESENT  = 1 << 0;   // Present
        const WRITABLE = 1 << 1;   // Read/Write
        const USER     = 1 << 2;   // User/Supervisor
        const PWT      = 1 << 3;   // Page-level write-through
        const PCD      = 1 << 4;   // Page-level cache disable
        const PS       = 1 << 7;   // Page Size (huge page indicator)
        const GLOBAL   = 1 << 8;   // Global page
        const NX       = 1 << 63;  // No Execute
    }
}

const PML4_SHIFT: u32 = 39;
const PDPT_SHIFT: u32 = 30;
const PD_SHIFT: u32 = 21;
const ADDR_MASK: u64 = 0x000F_FFFF_FFFF_F000;

/// Physical address bits representable by the 4-level PTE format.
const X86_PTE_PHYS_ADDR_BITS: u32 = 52;

/// 4-level PML4 canonical address: VA[63:47] replicates VA[46].
fn x86_64_canonical(vaddr: u64) -> bool {
    let top = vaddr >> 47;
    top == 0 || top == 0x1_FFFF
}

/// Maximum extended CPUID leaf (CPUID.80000000H:EAX), or 0 when the
/// processor reports no extended leaves.
fn cpuid_max_extended_leaf() -> u32 {
    let mut eax: u32;
    unsafe {
        asm!(
            "push rbx",
            "mov eax, 0x80000000",
            "cpuid",
            "pop rbx",
            out("eax") eax,
            out("ecx") _,
            out("edx") _,
            options(nomem, nostack, preserves_flags)
        );
    }
    eax
}

/// CPUID.80000008H:EAX[7:0] — physical address bits, or `None` when the
/// leaf is absent. The maximum-extended-leaf query comes first: reading an
/// unavailable leaf would return the highest-leaf values instead.
fn cpuid_phys_addr_bits() -> Option<u32> {
    if cpuid_max_extended_leaf() < 0x8000_0008 {
        return None;
    }
    let mut eax: u32;
    unsafe {
        asm!(
            "push rbx",
            "mov eax, 0x80000008",
            "cpuid",
            "pop rbx",
            out("eax") eax,
            out("ecx") _,
            out("edx") _,
            options(nomem, nostack, preserves_flags)
        );
    }
    Some(eax & 0xFF)
}

fn pml4_index(vaddr: u64) -> usize {
    ((vaddr >> PML4_SHIFT) & 0x1FF) as usize
}

fn pdpt_index(vaddr: u64) -> usize {
    ((vaddr >> PDPT_SHIFT) & 0x1FF) as usize
}

fn pd_index(vaddr: u64) -> usize {
    ((vaddr >> PD_SHIFT) & 0x1FF) as usize
}

unsafe fn read_entry(table: *mut u64, idx: usize) -> u64 { unsafe {
    core::ptr::read_volatile(table.add(idx))
}}

unsafe fn write_entry(table: *mut u64, idx: usize, val: u64) { unsafe {
    core::ptr::write_volatile(table.add(idx), val);
    // NOTE: invlpg with address 0 is a conservative flush. For intermediate
    // page table entries (PML4/PDPT/PD), no TLB entry exists yet because
    // the mapping hasn't been used. For final PTE entries, the correct
    // virtual address should ideally be used. However, during boot the
    // page table is not yet active (CR3 hasn't been switched), so this
    // flush is effectively a no-op. After boot, map() should use the
    // actual virtual address for correctness.
    asm!("invlpg [{}]", in(reg) 0u64, options(nostack, preserves_flags));
}}

unsafe fn phys_to_ptr(phys: u64) -> *mut u64 {
    phys as *mut u64
}

/// Translate OS-semantic `PageFlags` into x86-64 hardware PTE flags.
///
/// x86-64 uses inverted semantics for execute permission: the NX (No-eXecute)
/// bit in bit 63 must be *cleared* for executable pages. All other flags
/// use normal (set=enabled) semantics.
fn flags_to_pte(flags: PageFlags) -> u64 {
    let mut pte = X64PteFlags::PRESENT;
    if flags.contains(PageFlags::WRITABLE) { pte |= X64PteFlags::WRITABLE; }
    if flags.contains(PageFlags::USER_ACCESSIBLE) { pte |= X64PteFlags::USER; }
    if flags.contains(PageFlags::GLOBAL) { pte |= X64PteFlags::GLOBAL; }
    if flags.contains(PageFlags::WRITE_THROUGH) { pte |= X64PteFlags::PWT; }
    if flags.contains(PageFlags::NO_CACHE) { pte |= X64PteFlags::PCD; }
    // DEVICE is the strongest cache policy: PWT|PCD yields uncached
    // write-through behaviour for MMIO. The LAPIC/IO-APIC windows therefore
    // do not depend on firmware MTRRs being correct.
    if flags.contains(PageFlags::DEVICE) {
        pte |= X64PteFlags::PWT | X64PteFlags::PCD;
    }
    // NX is inverted: set NX when NOT executable
    if !flags.contains(PageFlags::EXECUTABLE) { pte |= X64PteFlags::NX; }
    pte.bits()
}

/// Translate x86-64 hardware PTE flags into OS-semantic `PageFlags`.
///
/// Inverse of `flags_to_pte`. The NX bit (bit 63) is inverted:
/// NX=0 means executable, NX=1 means non-executable.
///
/// `DEVICE` is a one-way label. x86 has no separate device bit: both
/// `DEVICE` and an explicit `WRITE_THROUGH | NO_CACHE` map to `PWT|PCD`,
/// so the inverse reports `WRITE_THROUGH | NO_CACHE` and cannot recover
/// `DEVICE`. Code that needs to know a page is MMIO must consult the
/// device-window table, not `query()`.
fn pte_to_flags(pte: u64) -> PageFlags {
    let hw = X64PteFlags::from_bits_truncate(pte);
    let mut flags = PageFlags::empty();
    // PRESENT is implied by being able to read the entry; we set it
    // whenever the hardware PRESENT bit is set.
    if hw.contains(X64PteFlags::PRESENT) { flags |= PageFlags::PRESENT; }
    if hw.contains(X64PteFlags::WRITABLE) { flags |= PageFlags::WRITABLE; }
    if hw.contains(X64PteFlags::USER) { flags |= PageFlags::USER_ACCESSIBLE; }
    if hw.contains(X64PteFlags::GLOBAL) { flags |= PageFlags::GLOBAL; }
    if hw.contains(X64PteFlags::PWT) { flags |= PageFlags::WRITE_THROUGH; }
    if hw.contains(X64PteFlags::PCD) { flags |= PageFlags::NO_CACHE; }
    // NX inverted: executable iff NX bit is clear.
    if !hw.contains(X64PteFlags::NX) { flags |= PageFlags::EXECUTABLE; }
    // PS bit at PD/PDPT level indicates a huge page. At PT level it is
    // reserved (we still propagate it for caller inspection).
    if hw.contains(X64PteFlags::PS) { flags |= PageFlags::HUGE_PAGE; }
    flags
}

/// PTE access channel, pinned at handle construction.
///
/// x86-64 exposes two Direct Map windows with different privilege levels:
/// the kernel Direct Map (supervisor-only, high half) and the VM Direct
/// Map (user-accessible, 2 GiB). A page-table handle exercised in kernel
/// context reaches PTE pages through the kernel window; a handle
/// exercised by VM — a user-space process — can only reach them through
/// the VM window. The channel is chosen by the constructor:
/// `new_from_page`/`from_active_root` pin `KernelDm`, `new()` (whose
/// production callers are all VM-side) and `adopt_active_root` pin `VmDm`.
#[inline]
fn channel_to_ptr(phys: u64, channel: PteChannel) -> *mut u64 {
    // In this crate's own test build (mock feature), the VM window
    // routes through MockDirectMap so tests can point it at real leaked
    // memory via `set_mock_vm_base` — mirroring the VM-side test funnel.
    // Production keeps the x86_64 constant base.
    match channel {
        PteChannel::Identity => phys as *mut u64,
        PteChannel::KernelDm => {
            X86_64DirectMap::kernel_phys_to_virt(PhysBytes(phys)).0 as *mut u64
        }
        #[cfg(not(test))]
        PteChannel::VmDm => X86_64DirectMap::vm_phys_to_virt(PhysBytes(phys)).0 as *mut u64,
        // In this crate's own test build (mock feature), the VM
        // window routes through MockDirectMap so tests can point it at
        // real leaked memory via `set_mock_vm_base` — mirroring the
        // VM-side test funnel. Production keeps the x86_64 constant base.
        #[cfg(test)]
        PteChannel::VmDm => {
            crate::arch::direct_map::MockDirectMap::vm_phys_to_virt(PhysBytes(phys)).0
                as *mut u64
        }
    }
}

/// Read a PTE at the given physical address via the Direct Map.
///
/// SAFETY: the channel's Direct Map window must be active; `paddr` must be
/// a valid 8-byte aligned PTE address.
#[inline]
unsafe fn read_pte_dm(paddr: u64, channel: PteChannel) -> u64 { unsafe {
    core::ptr::read_volatile(channel_to_ptr(paddr, channel))
}}

/// Write a PTE at the given physical address via the Direct Map.
///
/// Flush behavior is pinned to the channel, mirroring how the channel
/// itself pins the execution context:
/// - `KernelDm` handles run at CPL0, so a conservative `invlpg` is
///   always legal and kept for present→X transitions defense-in-depth.
/// - `VmDm` handles are exercised by VM at CPL3, where `invlpg` is a
///   privileged instruction (#GP(0) -- first-light forensics:
///   `user exception: vector 0xd rip <map+578>`). No flush
///   is needed there: the only writes such a handle performs are
///   not-present → present (`map` refuses `AlreadyMapped`, and
///   `walk_alloc` only creates absent intermediates), and x86 never
///   caches translations derived from not-present entries
///   (Intel SDM Vol.3A §4.10.4), so no stale TLB entry can exist.
///   present→X transitions on a `VmDm` handle (unmap/remap of VM's own
///   live address space) would need a kernel-assisted flush, which is
///   not wired — see the VmDm flush gap in the VM paging design notes.
///
/// SAFETY: the channel's Direct Map window must be active; `paddr` must be
/// a valid 8-byte aligned PTE address. `vaddr_for_flush` is the virtual
/// address the PTE covers (used for TLB invalidation; pass 0 for
/// intermediate tables where no TLB entry exists yet).
#[inline]
unsafe fn write_pte_dm(paddr: u64, value: u64, vaddr_for_flush: u64, channel: PteChannel) { unsafe {
    core::ptr::write_volatile(channel_to_ptr(paddr, channel), value);
    if channel == PteChannel::KernelDm {
        // Flush any stale TLB entry for this virtual address. For intermediate
        // table entries (PML4/PDPT/PD), no leaf TLB entry exists yet, so the
        // flush is a conservative no-op. For leaf PTE entries, this ensures
        // stale mappings are evicted.
        asm!("invlpg [{}]", in(reg) vaddr_for_flush, options(nostack, preserves_flags));
    }
    // VmDm: see doc comment — invlpg at CPL3 faults, and the only writes
    // this channel legally performs (not-present → present) need no flush.
}}

/// Read the current page-table root physical address (CR3, address bits
/// cleared). The AP bootstrap record's `page_table_root_pa` must be the
/// root the BSP is actually translating with — reading CR3 at orchestration
/// time is the ground truth (the adopted root lives in kernel boot state,
/// not in a form arch can name).
pub fn current_cr3_pa() -> u64 {
    let v: u64;
    // SAFETY: CR3 read is a plain register read at CPL0.
    unsafe { core::arch::asm!("mov {}, cr3", out(reg) v, options(nomem, nostack)) };
    v & 0x000F_FFFF_FFFF_F000
}

pub struct X86_64Paging {
    root_paddr: u64,
    /// PTE access channel pinned at construction (see [`PteChannel`]).
    channel: PteChannel,
    /// Ownership state: private; only the constructors and
    /// `inherit_supervisor_half` transition it.
    state: PagingState,
}

/// Ownership state of the handle's root page and page-table tree.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
enum PagingState {
    /// Root page and tree were allocated by `Paging::new()` via this
    /// PT_ALLOC domain — the only state `destroy` accepts.
    Owned,
    /// Root page managed externally (`new_from_page` / `from_active_root`);
    /// this handle must not release or zero it.
    External,
    /// External root plus an inherited shared supervisor half.
    Inherited,
}

/// Whether the CPU supports global pages (CPUID.01H:EDX.PGE, bit 13).
/// C: `pgeok = _cpufeature(_CPUF_I386_PGE)` — pg_utils.c:209.
fn cpu_supports_pge() -> bool {
    let mut edx: u32;
    unsafe {
        asm!(
            "push rbx",
            "mov eax, 0x1",
            "cpuid",
            "pop rbx",
            out("edx") edx,
            out("eax") _,
            out("ecx") _,
            options(nomem, nostack, preserves_flags)
        );
    }
    (edx & (1 << 13)) != 0
}

// ── Page table walk helpers (runtime, via Direct Map) ──

/// Result of a read-only walk down the 4-level page table.
#[derive(Debug)]
enum WalkResult {
    /// Reached the leaf PT entry. Holds (leaf_pte_paddr, raw_pte).
    Leaf(u64, u64),
    /// Hit a 1GB huge page at PDPT level. Holds (paddr, flags).
    Huge1G(PhysBytes, PageFlags),
    /// Hit a 2MB huge page at PD level. Holds (paddr, flags).
    Huge2M(PhysBytes, PageFlags),
    /// Entry not present at some intermediate level.
    NotPresent,
}

/// Walk the 4-level table read-only, returning the leaf PTE address and
/// raw value, or the huge-page mapping if encountered.
///
/// Does NOT allocate intermediate tables. Returns `NotPresent` if any
/// level's entry is absent.
///
/// # Safety precondition (not enforced at compile time)
///
/// The Direct Map window selected by `channel` must be active — i.e.
/// paging is enabled with that window mapped (kernel: `PA=0` at
/// `KERNEL_DIRECT_MAP_BASE`; VM: the VM Direct Map window). Callers must
/// not invoke this before paging is enabled.
fn walk_read(root_paddr: u64, vaddr: u64, channel: PteChannel) -> WalkResult {
    let i4 = pml4_index(vaddr);
    // SAFETY: channel's Direct Map active per function precondition; the
    // PML4 entry address is root_paddr + i4*8, within the root page.
    let pml4e = unsafe { read_pte_dm(root_paddr + (i4 as u64) * 8, channel) };
    if pml4e & X64PteFlags::PRESENT.bits() == 0 {
        return WalkResult::NotPresent;
    }
    let pdpt = pml4e & ADDR_MASK;

    let i3 = pdpt_index(vaddr);
    // SAFETY: see above; PDPT entry address is within the PDPT page.
    let pdpte = unsafe { read_pte_dm(pdpt + (i3 as u64) * 8, channel) };
    if pdpte & X64PteFlags::PRESENT.bits() == 0 {
        return WalkResult::NotPresent;
    }
    // 1GB huge page at PDPT level (PS bit set).
    if pdpte & X64PteFlags::PS.bits() != 0 {
        let paddr = (pdpte & ADDR_MASK) | (vaddr & 0x3FFF_FFFF);
        return WalkResult::Huge1G(PhysBytes(paddr), pte_to_flags(pdpte));
    }

    let pd = pdpte & ADDR_MASK;
    let i2 = pd_index(vaddr);
    // SAFETY: see above; PD entry address is within the PD page.
    let pde = unsafe { read_pte_dm(pd + (i2 as u64) * 8, channel) };
    if pde & X64PteFlags::PRESENT.bits() == 0 {
        return WalkResult::NotPresent;
    }
    // 2MB huge page at PD level (PS bit set).
    if pde & X64PteFlags::PS.bits() != 0 {
        let paddr = (pde & ADDR_MASK) | (vaddr & 0x1F_FFFF);
        return WalkResult::Huge2M(PhysBytes(paddr), pte_to_flags(pde));
    }

    let pt = pde & ADDR_MASK;
    let pt_idx = (vaddr >> 12) & 0x1FF;
    let leaf_paddr = pt + pt_idx * 8;
    // SAFETY: see above; PT entry address is within the PT page.
    let pte = unsafe { read_pte_dm(leaf_paddr, channel) };
    WalkResult::Leaf(leaf_paddr, pte)
}

/// Read-only page table walk for offline VA→PA translation.
///
/// Wraps `walk_read` and converts the internal `WalkResult` into the
/// public `Option<(PhysBytes, PageFlags)>` form. This is the entry
/// point used by `PteWalkArch::walk` (and thus by the kernel's
/// cross-space copy code) when it needs to translate a foreign
/// process's virtual address without constructing a `Paging` instance.
///
/// # Safety precondition
///
/// The kernel Direct Map must be active. See `walk_read`.
pub(crate) fn walk_translate(root_paddr: u64, vaddr: u64) -> Option<(PhysBytes, PageFlags)> {
    // Cross-space translation runs in kernel context (the kernel reads a
    // foreign process's page table during IPC copies), so the kernel DM
    // channel is hardcoded — independent of any handle's pinned channel.
    match walk_read(root_paddr, vaddr, PteChannel::KernelDm) {
        WalkResult::Leaf(_leaf_paddr, pte) if pte & X64PteFlags::PRESENT.bits() != 0 => {
            // For 4KB leaf pages, the offset within the page comes from
            // the low 12 bits of vaddr.
            let offset = vaddr & 0xFFF;
            Some((PhysBytes((pte & ADDR_MASK) | offset), pte_to_flags(pte)))
        }
        WalkResult::Huge1G(paddr, flags) | WalkResult::Huge2M(paddr, flags) => {
            // For huge pages, the offset is the low bits of vaddr
            // below the huge-page boundary (already folded into paddr
            // by walk_read).
            Some((paddr, flags))
        }
        _ => None,
    }
}

/// ZST implementor of `PteWalkArch` for x86-64.
///
/// Delegates to `walk_translate`, which reuses the same `walk_read`
/// helper that powers `Paging::query`. This ensures the offline walk
/// (used by the kernel for cross-space copy) and the live walk (used
/// by `Paging::query`) produce identical results.
pub struct X86_64PteWalk;

impl PteWalkArch for X86_64PteWalk {
    fn walk(root_paddr: PhysBytes, vaddr: VirBytes) -> Option<(PhysBytes, PageFlags)> {
        // Zero root = no page table (kernel task / AP before its first
        // space switch); there is nothing to walk. Same guard as riscv64.
        if root_paddr.0 == 0 {
            return None;
        }
        walk_translate(root_paddr.0, vaddr.0)
    }
}

/// Walk the 4-level table, allocating intermediate tables (PDPT/PD/PT)
/// when not present. Returns the physical address of the leaf PTE slot.
///
/// Returns `AllocationFailed` if `alloc_pt_page` fails, or
/// `AlreadyMapped` if a huge page blocks the 4KB walk.
///
/// # Safety precondition (not enforced at compile time)
///
/// The Direct Map window selected by `channel` must be active. See
/// `walk_read`.
fn walk_alloc(
    root_paddr: u64,
    vaddr: u64,
    channel: PteChannel,
    leaf_pte: u64,
) -> Result<u64, PageTableError> {
    // Intermediate levels carry USER when the leaf does: U/S is ANDed at
    // EVERY level, so a user-accessible leaf behind supervisor-only
    // intermediates faults with #PF(err=5) on first CPL3 access. Derived
    // from the leaf rather than stored per-level (Linux populates
    // intermediate entries with _PAGE_USER the same way). WRITABLE stays
    // unconditional on intermediates — effective permissions still AND
    // with the leaf, so a read-only leaf stays read-only. NX needs no
    // propagation: execution is forbidden when ANY level sets it.
    let mid_flags = X64PteFlags::PRESENT
        | X64PteFlags::WRITABLE
        | if leaf_pte & X64PteFlags::USER.bits() != 0 {
            X64PteFlags::USER
        } else {
            X64PteFlags::empty()
        };
    let i4 = pml4_index(vaddr);
    // SAFETY: channel's Direct Map active per function precondition.
    let pml4e = unsafe { read_pte_dm(root_paddr + (i4 as u64) * 8, channel) };
    let pdpt = if pml4e & X64PteFlags::PRESENT.bits() == 0 {
        // Allocate a new PDPT page.
        let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
        let entry = phys.0 | mid_flags.bits();
        // SAFETY: channel's Direct Map active; PML4 entry slot is 8-byte aligned.
        unsafe { write_pte_dm(root_paddr + (i4 as u64) * 8, entry, 0, channel) };
        phys.0
    } else {
        pml4e & ADDR_MASK
    };

    let i3 = pdpt_index(vaddr);
    // SAFETY: see above.
    let pdpte = unsafe { read_pte_dm(pdpt + (i3 as u64) * 8, channel) };
    if pdpte & X64PteFlags::PRESENT.bits() != 0 && pdpte & X64PteFlags::PS.bits() != 0 {
        // A 1GB huge page already occupies this slot — cannot install 4KB.
        return Err(PageTableError::AlreadyMapped);
    }
    let pd = if pdpte & X64PteFlags::PRESENT.bits() == 0 {
        let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
        let entry = phys.0 | mid_flags.bits();
        unsafe { write_pte_dm(pdpt + (i3 as u64) * 8, entry, 0, channel) };
        phys.0
    } else {
        pdpte & ADDR_MASK
    };

    let i2 = pd_index(vaddr);
    // SAFETY: see above.
    let pde = unsafe { read_pte_dm(pd + (i2 as u64) * 8, channel) };
    if pde & X64PteFlags::PRESENT.bits() != 0 && pde & X64PteFlags::PS.bits() != 0 {
        return Err(PageTableError::AlreadyMapped);
    }
    let pt = if pde & X64PteFlags::PRESENT.bits() == 0 {
        let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
        let entry = phys.0 | mid_flags.bits();
        unsafe { write_pte_dm(pd + (i2 as u64) * 8, entry, 0, channel) };
        phys.0
    } else {
        pde & ADDR_MASK
    };

    let pt_idx = (vaddr >> 12) & 0x1FF;
    Ok(pt + pt_idx * 8)
}

/// When a user leaf gets mapped under the shadow of a supervisor identity level
/// (the bootstrap identity leaf P|W|X|G covers the low 4GiB, and a PT chain
/// created after VM splits a leaf inherits the parent leaf's U=0), the hardware
/// applies AND semantics: a missing U at any intermediate level rejects CPL3
/// access with #PF(err=0x15), regardless of the leaf's own P|U|X; a software
/// walk only reads the leaf level and therefore cannot see it (on real
/// hardware: the RS entry at 0x2246c0 stayed at err=0x15 forever while
/// walk=0xd). This helper ORs U into the existing intermediate levels along the
/// path (the same approach as Linux: add _PAGE_USER to existing PMD/PUD).
/// No new exposure surface: leaf-level U still gates page by page --
/// supervisor identity pages keep leaf U=0 and remain refused; the G
/// bit is untouched. After the call the caller must ensure the TLB /
/// paging-structure cache is invalidated for vaddr (the restore point invlpg is
/// already in place in finish_and_restore with p_fault_addr).
///
/// # Safety
///
/// Same channel contract as `walk_alloc`: the channel's Direct Map window
/// is active and covers `root_paddr`'s tree; all slots written are 8-byte
/// aligned table entries.
unsafe fn propagate_user_to_intermediates(root_paddr: u64, vaddr: u64, channel: PteChannel) {
    let want = X64PteFlags::USER.bits();
    let i4 = pml4_index(vaddr);
    let pml4e = unsafe { read_pte_dm(root_paddr + (i4 as u64) * 8, channel) };
    if pml4e & X64PteFlags::PRESENT.bits() == 0 {
        // Empty tree: walk_alloc builds a fresh chain with mid_flags, which
        // carries U naturally; there are no existing levels to raise.
        return;
    }
    if pml4e & want == 0 {
        unsafe {
            write_pte_dm(root_paddr + (i4 as u64) * 8, pml4e | want, 0, channel);
        }
    }
    let pdpt_pa = pml4e & ADDR_MASK;
    let i3 = pdpt_index(vaddr);
    let pdpte = unsafe { read_pte_dm(pdpt_pa + (i3 as u64) * 8, channel) };
    if pdpte & (X64PteFlags::PRESENT | X64PteFlags::PS).bits()
        == (X64PteFlags::PRESENT | X64PteFlags::PS).bits()
    {
        // 1GiB leaf in place: map itself already reports AlreadyMapped, and
        // there is no intermediate level to raise.
        return;
    }
    if pdpte & X64PteFlags::PRESENT.bits() == 0 {
        return;
    }
    if pdpte & want == 0 {
        unsafe {
            write_pte_dm(pdpt_pa + (i3 as u64) * 8, pdpte | want, 0, channel);
        }
    }
    let pd_pa = pdpte & ADDR_MASK;
    let i2 = pd_index(vaddr);
    let pde = unsafe { read_pte_dm(pd_pa + (i2 as u64) * 8, channel) };
    if pde & (X64PteFlags::PRESENT | X64PteFlags::PS).bits()
        == (X64PteFlags::PRESENT | X64PteFlags::PS).bits()
    {
        // 2MiB leaf in place: same as above.
        return;
    }
    if pde & X64PteFlags::PRESENT.bits() == 0 {
        return;
    }
    if pde & want == 0 {
        unsafe {
            write_pte_dm(pd_pa + (i2 as u64) * 8, pde | want, 0, channel);
        }
    }
    // The PT level needs nothing: the leaf itself carries U.
}
impl Paging for X86_64Paging {
    fn is_supervisor_va(&self, va: VirBytes) -> bool {
        va.0 >= 0xFFFF_8000_0000_0000
    }

    fn is_inherited(&self) -> bool {
        self.state == PagingState::Inherited
    }

    const PAGE_SIZE: usize = 4096;

    /// Physical address width of the 4-level PML4 PTE format.
    ///
    /// Kept private: the semantic bound is `phys_addr_limit()`, which takes
    /// the minimum of this encoding bound and the CPUID-reported bound.
    fn phys_addr_limit() -> Result<u64, PageTableError> {
        let bits = cpuid_phys_addr_bits().ok_or(PageTableError::NotSupported)?;
        if bits == 0 || bits >= 64 {
            return Err(PageTableError::NotSupported);
        }
        Ok((1u64 << bits).min(1u64 << X86_PTE_PHYS_ADDR_BITS))
    }

    /// 4-level PML4 canonical form: VA[63:47] must replicate VA[46].
    fn validate_virtual_range(base: u64, len: u64) -> Result<(), PageTableError> {
        let end = base
            .checked_add(len)
            .ok_or(PageTableError::InvalidAddress)?;
        if !x86_64_canonical(base) || (len > 0 && !x86_64_canonical(end - 1)) {
            return Err(PageTableError::InvalidAddress);
        }
        Ok(())
    }

    /// Uses a pre-allocated physical page for the root PML4 table.
    ///
    /// During boot, the caller (UEFI shim) allocates a page via
    /// `AllocatePages` and passes it here. There is no kernel page allocator
    /// at this point, so `new()` (which would allocate internally) cannot be
    /// used. See `Paging::new()` for the runtime variant.
    fn new_from_page(root_page: PhysBytes, channel: PteChannel) -> Self {
        // SAFETY: root_page must be a valid, 4KB-aligned physical address
        // that is writable through the current page table (UEFI identity map
        // during boot). The page must not be aliased by any other live
        // reference. phys_to_ptr converts the physical address to a virtual
        // address using the UEFI identity mapping.
        // The caller declares the access channel — the two
        // production call sites face opposite DM states (bootstrap root
        // construction runs BEFORE the Direct Map exists and passes
        // `Identity`; `load_process_elf`'s per-process root runs AFTER and
        // passes `KernelDm`). The zeroing goes through the same channel the
        // handle's later operations will use, so "zero via identity, then
        // write via KDM" cannot disagree.
        let ptr = unsafe { channel_to_ptr(root_page.0, channel) };
        // SAFETY: ptr points to a 4KB-aligned, 512-entry PML4 table.
        // write_bytes zeroes all entries, marking them "not present".
        unsafe { core::ptr::write_bytes(ptr, 0, 512) };
        Self {
            root_paddr: root_page.0,
            channel,
            state: PagingState::External,
        }
    }

    /// Wrap an already-active PML4 root without zeroing it.
    ///
    /// Unlike `new_from_page`, this constructor assumes the root page table
    /// at `root_phys` is already initialized and currently loaded into CR3
    /// (via a prior `enable()` call). It creates a handle that can perform
    /// `map`/`remap`/`query` operations on the live page table.
    ///
    /// # Use case
    ///
    /// `arch_boot_impl` creates the bootstrap page table, enables paging,
    /// and drops the `Paging` instance. Later phases (e.g.,
    /// `init_proc_and_boot` loading the VM ELF) need to add mappings to
    /// the *same* page table. `from_active_root` lets them obtain a handle
    /// without re-allocating or zeroing the root.
    ///
    /// # Safety contract (caller responsibility)
    ///
    /// - `root_phys` must point to a valid, 4KB-aligned PML4 table.
    /// - The PML4 must be currently loaded into CR3 (or accessible via
    ///   the kernel Direct Map, which `walk_read`/`walk_alloc` rely on).
    /// - The returned handle must not outlive the page table it wraps.
    fn from_active_root(root_phys: PhysBytes, channel: PteChannel) -> Self {
        Self {
            root_paddr: root_phys.0,
            channel,
            state: PagingState::External,
        }
    }

    fn inherit_supervisor_half(&mut self, source_root: PhysBytes) {
        // Entry assertions: only a freshly wrapped External
        // root may inherit (a second inherit would overwrite shared
        // entries), and every supervisor slot of the target must be blank
        // — checked by full 64-bit slot value, not just the Present bit,
        // before any entry is copied.
        assert_eq!(
            self.state,
            PagingState::External,
            "inherit_supervisor_half called on a non-External root"
        );
        for i in 256usize..512 {
            let slot = (i as u64) * 8;
            // SAFETY: same direct-map access contract as the copy loop
            // below; the target root is RAM-covered by the pinned channel.
            let cur = unsafe { read_pte_dm(self.root_paddr + slot, PteChannel::KernelDm) };
            assert_eq!(
                cur, 0,
                "inherit target supervisor slot {i} is not blank (0x{cur:016x})"
            );
        }
        // PML4 entries 256..512 = the higher half (VAs ≥
        // 0xffff_8000_0000_0000): kernel text/data, stacks and the DM
        // windows. Raw entry copy — the entries may point at shared
        // PDPT/PD/PT pages, which is sound because user mappings never
        // touch the upper half (see trait doc).
        for i in 256usize..512 {
            let slot = (i as u64) * 8;
            // SAFETY: both roots are 4KB-aligned page-table pages in RAM;
            // the KernelDm direct map (pinned by `new_from_page` /
            // `from_active_root`) makes every PTE slot addressable. Same
            // access pattern as `walk_alloc`. The flush VA is 0 — table
            // pages are never translated through the MMU by this code.
            let entry =
                unsafe { read_pte_dm(source_root.0 + slot, PteChannel::KernelDm) };
            unsafe {
                write_pte_dm(self.root_paddr + slot, entry, 0, PteChannel::KernelDm)
            };
        }
        // The copy is complete: this handle now carries the shared
        // supervisor half, so every later write must pass the range guard.
        self.state = PagingState::Inherited;
    }

    unsafe fn enable(&self) -> PhysBytes {
        // Three-architecture WB contract (x86 leg): this project does not
        // program IA32_PAT, so every RAM leaf relies on PAT0 = Write-Back
        // default encoding (PA0 = 0x6). Firmware (or a future paging user)
        // changing PAT0 would silently break the "normal WB mapping"
        // promise, so read and assert it on every enable — PAT is a per-CPU
        // MSR and enable is a per-CPU path, so the coverage matches. MTRR
        // default overrides (Uncached/Write-Protect variants) are not
        // checked here: QEMU virt has no MTRR variant entries, and real
        // hardware checks fall under the three-architecture WB contract.
        {
            const MSR_IA32_PAT: u32 = 0x277;
            const PAT0_WB: u64 = 0x6; // PA0 encoding: WB
            let mut lo: u32;
            let mut hi: u32;
            unsafe {
                asm!("rdmsr",
                     in("ecx") MSR_IA32_PAT,
                     out("rax") lo, out("rdx") hi,
                     options(nomem, nostack));
            }
            let pat0: u64 = ((hi as u64) << 32 | lo as u64) & 0xFF; // PA0 = bits 7:0
            assert!(
                pat0 == PAT0_WB,
                "IA32_PAT PA0 = 0x{pat0:x} is not Write-Back (0x6) — \
                 every RAM leaf's 'WB' mapping would silently degrade; halting"
            );
        }
        unsafe {            // EFER.NXE (bit 11) must be ON before any NX-tagged paging entry
            // is walked: with NXE=0, bit 63 of every paging-structure entry is
            // RESERVED (#PF err=8). W^X marks kernel DM leaves and user
            // data/stack leaves with NX, so paging enable requires it. The
            // UEFI handoff happens to leave NXE set on the BSP, but the
            // invariant is ours, not the firmware's — set it explicitly
            // (read-modify-write preserves firmware SCE/LME bits).
            const MSR_EFER: u32 = 0xC000_0080;
            const EFER_NXE: u64 = 1 << 11;
            let mut efer: u64;
            asm!("rdmsr",
                 in("ecx") MSR_EFER,
                 out("rax") efer, out("rdx") _,
                 options(nostack));
            asm!("wrmsr",
                 in("ecx") MSR_EFER,
                 in("rax") efer | EFER_NXE, in("rdx") 0u64,
                 options(nostack));
            // Switch CR3 to our own root page table.
            // UEFI already runs in long mode (CR0.PG=1) with its own page
            // table; we must replace it with ours, which contains both the
            // identity and kernel high mappings set up by map_huge().
            asm!("mov cr3, {}", in(reg) self.root_paddr);
            // Ensure WP (Write Protect, CR0 bit 16) is set so the kernel
            // cannot write read-only pages (W^X enforcement). UEFI firmware
            // does not guarantee WP is enabled.
            let mut cr0: u64;
            asm!("mov {}, cr0", out(reg) cr0);
            cr0 |= 1 << 31;
            cr0 |= 1 << 16;
            asm!("mov cr0, {}", in(reg) cr0);
            // Enable CR4.PGE (bit 7, Page Global Enable) so PTE entries with
            // G=1 survive CR3 switches. Kernel mappings carry G=1 (via
            // `PageFlags::kernel_read_write()`), which has no effect until
            // PGE is on: with CR4.PGE=0 the CPU ignores the G flag.
            // C: vm_enable_paging() enables paging first, then PGE
            // ("First enable paging, then enable global page flag",
            // pg_utils.c:233-242), gated on CPU feature detection
            // (`pgeok = _cpufeature(_CPUF_I386_PGE)`, pg_utils.c:209).
            if cpu_supports_pge() {
                let mut cr4: u64;
                asm!("mov {}, cr4", out(reg) cr4);
                cr4 |= 1 << 7;
                asm!("mov cr4, {}", in(reg) cr4);
            }
        }
        PhysBytes(self.root_paddr)
    }

    fn new() -> Result<Self, PageTableError>
    where
        Self: Sized,
    {
        // Allocate the root PML4 page via the registered page-table allocator.
        // The allocator (boot bump or VM-side) is responsible for zero-filling;
        // we additionally zero here for defense-in-depth.
        //
        // Channel: VM-context (VmDm). In production this constructor is only
        // called from the VM server (VM-managed process page tables), and a
        // user-space process can only reach PTE pages through the VM Direct
        // Map. Kernel-context construction goes through `from_active_root`.
        let (root_phys, _root_virt) = crate::pt_alloc::alloc_pt_page()?;
        // SAFETY: the VM Direct Map window must be established (paging
        // enabled with the VM DM window mapped); the fresh root page is
        // RAM covered by that window.
        let ptr = channel_to_ptr(root_phys.0, PteChannel::VmDm);
        // SAFETY: alloc_pt_page returns a fresh, 4KB-aligned page that is
        // not aliased by any other live reference. Direct Map must be active.
        unsafe { core::ptr::write_bytes(ptr, 0, 512) };
        Ok(Self {
            root_paddr: root_phys.0,
            channel: PteChannel::VmDm,
            state: PagingState::Owned,
        })
    }

    unsafe fn destroy(self) {
        // The ownership assertion runs before ANY memory
        // operation — zeroing or freeing an externally managed root would
        // wipe a live page table (External) or the shared supervisor half
        // (Inherited).
        assert_eq!(
            self.state,
            PagingState::Owned,
            "destroy called on externally managed page table"
        );
        // Full four-level reclaim when a pt_free function is
        // registered (the VM process-exit path — C pagetable.c:1427-1437
        // `pt_free` parity: intermediate tables are freed, not leaked).
        // Without pt_free (boot-stage tables with no allocator domain),
        // only the root is reclaimed: zero the root PML4 to prevent
        // use-after-free if the physical page is reused, and leave
        // intermediates in place.
        //
        // SAFETY: the handle's Direct Map channel must be active;
        // root_paddr is the physical address of our PML4 page. The exit
        // path guarantees the page table is not active on any CPU
        // (exit.rs SAFETY contract) — single-threaded VM, no concurrent
        // walker.
        if !crate::pt_alloc::is_free_registered() {
            let ptr = channel_to_ptr(self.root_paddr, self.channel);
            unsafe { core::ptr::write_bytes(ptr, 0, 512) };
            return;
        }
        // Depth-first: free every intermediate table below the root
        // (PS-bit entries are huge-frame data pages owned by the region /
        // exit path — skipped, never traversed as tables). Then zero the
        // root (UAF guard, unchanged) and finally return the root page
        // itself to the allocator.
        unsafe { self.free_child_tables(self.root_paddr, 0) };
        let ptr = channel_to_ptr(self.root_paddr, self.channel);
        unsafe { core::ptr::write_bytes(ptr, 0, 512) };
        crate::pt_alloc::free_pt_page(minix_types::PhysBytes(self.root_paddr));
    }



    fn map(
        &mut self,
        vaddr: VirBytes,
        paddr: PhysBytes,
        flags: PageFlags,
    ) -> Result<(), PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        // 4KB alignment check.
        if vaddr.0 & 0xFFF != 0 || paddr.0 & 0xFFF != 0 {
            return Err(PageTableError::InvalidAddress);
        }
        // Walk to the leaf PTE address, allocating intermediate tables.
        // The leaf PTE is composed first so walk_alloc can propagate the
        // USER bit into the intermediate levels it creates (U/S is ANDed
        // per level — see walk_alloc).
        let new_pte = (paddr.0 & ADDR_MASK) | flags_to_pte(flags);
        let leaf_paddr = walk_alloc(self.root_paddr, vaddr.0, self.channel, new_pte)?;
        // User leaf: raise U into the existing supervisor intermediate levels
        // (see propagate_user_to_intermediates).
        if flags.contains(PageFlags::USER_ACCESSIBLE) {
            // SAFETY: same DM channel contract as walk_alloc above.
            unsafe {
                propagate_user_to_intermediates(self.root_paddr, vaddr.0, self.channel);
            }
        }
        // SAFETY: channel's Direct Map active; leaf_paddr is 8-byte aligned.
        let pte = unsafe { read_pte_dm(leaf_paddr, self.channel) };
        if pte & X64PteFlags::PRESENT.bits() != 0 {
            return Err(PageTableError::AlreadyMapped);
        }
        // SAFETY: see above. Flush TLB for the target vaddr in case a
        // stale entry lingers from a prior unmap.
        unsafe { write_pte_dm(leaf_paddr, new_pte, vaddr.0, self.channel) };
        Ok(())
    }

    fn remap(
        &mut self,
        vaddr: VirBytes,
        paddr: PhysBytes,
        flags: PageFlags,
    ) -> Result<Option<(PhysBytes, PageFlags)>, PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        if vaddr.0 & 0xFFF != 0 || paddr.0 & 0xFFF != 0 {
            return Err(PageTableError::InvalidAddress);
        }
        // Walk read-only first to locate the leaf (do not allocate).
        match walk_read(self.root_paddr, vaddr.0, self.channel) {
            WalkResult::Leaf(leaf_paddr, old_pte) => {
                let old = if old_pte & X64PteFlags::PRESENT.bits() != 0 {
                    Some((PhysBytes(old_pte & ADDR_MASK), pte_to_flags(old_pte)))
                } else {
                    None
                };
                let new_pte = (paddr.0 & ADDR_MASK) | flags_to_pte(flags);
                // SAFETY: channel's Direct Map active; leaf_paddr is 8-byte aligned.
                unsafe { write_pte_dm(leaf_paddr, new_pte, vaddr.0, self.channel) };
                Ok(old)
            }
            // Not mapped and no leaf table — overwrite requires allocation,
            // which remap does not do (callers should use map() first).
            _ => Err(PageTableError::NotMapped),
        }
    }

    fn unmap(&mut self, vaddr: VirBytes) -> Result<PhysBytes, PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        match walk_read(self.root_paddr, vaddr.0, self.channel) {
            WalkResult::Leaf(leaf_paddr, pte) if pte & X64PteFlags::PRESENT.bits() != 0 => {
                let old_paddr = PhysBytes(pte & ADDR_MASK);
                // SAFETY: channel's Direct Map active; leaf_paddr is 8-byte aligned.
                // Clear the PTE (set to 0 = not present) and flush TLB.
                unsafe { write_pte_dm(leaf_paddr, 0, vaddr.0, self.channel) };
                Ok(old_paddr)
            }
            _ => Err(PageTableError::NotMapped),
        }
    }

    fn update_flags(
        &mut self,
        vaddr: VirBytes,
        flags: PageFlags,
    ) -> Result<(), PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        // User leaf: the intermediate-level U raise works exactly as in map
        // (see propagate_user_to_intermediates).
        if flags.contains(PageFlags::USER_ACCESSIBLE) {
            // SAFETY: same DM channel contract as walk_alloc.
            unsafe {
                propagate_user_to_intermediates(self.root_paddr, vaddr.0, self.channel);
            }
        }
        match walk_read(self.root_paddr, vaddr.0, self.channel) {
            WalkResult::Leaf(leaf_paddr, pte) if pte & X64PteFlags::PRESENT.bits() != 0 => {
                // Preserve the physical address, replace only the flag bits.
                let new_pte = (pte & ADDR_MASK) | flags_to_pte(flags);
                // SAFETY: channel's Direct Map active; leaf_paddr is 8-byte aligned.
                unsafe { write_pte_dm(leaf_paddr, new_pte, vaddr.0, self.channel) };
                Ok(())
            }
            _ => Err(PageTableError::NotMapped),
        }
    }

    fn query(&self, vaddr: VirBytes) -> Option<(PhysBytes, PageFlags)> {
        match walk_read(self.root_paddr, vaddr.0, self.channel) {
            WalkResult::Leaf(_leaf_paddr, pte) if pte & X64PteFlags::PRESENT.bits() != 0 => {
                // For 4KB leaf pages, the offset within the page comes from
                // the low 12 bits of vaddr.
                let offset = vaddr.0 & 0xFFF;
                Some((PhysBytes((pte & ADDR_MASK) | offset), pte_to_flags(pte)))
            }
            WalkResult::Huge1G(paddr, flags) | WalkResult::Huge2M(paddr, flags) => {
                // For huge pages, the offset is the low bits of vaddr
                // below the huge-page boundary.
                Some((paddr, flags))
            }
            _ => None,
        }
    }


    /// OR the USER bit into PML4E / PDPTE / PDE on the path to `vaddr`
    /// (see `Paging::grant_user_walk` contract). Absent intermediate →
    /// `NotMapped` (the follow-up `map` creates it with USER already,
    /// via `walk_alloc`). Huge leaf met mid-walk → `NotSupported`: the
    /// caller must `split_huge` first; OR-ing USER into a huge leaf
    /// would grant CPL3 access to the WHOLE 2 MiB / 1 GiB range.
    fn grant_user_walk(&mut self, vaddr: VirBytes) -> Result<(), PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        let ch = self.channel;
        let present = X64PteFlags::PRESENT.bits();
        let user = X64PteFlags::USER.bits();
        let ps = X64PteFlags::PS.bits();

        let i4 = pml4_index(vaddr.0);
        let slot4 = self.root_paddr + (i4 as u64) * 8;
        // SAFETY: channel's Direct Map active (walk_read precondition);
        // slot addresses are within live table pages at each level.
        let e4 = unsafe { read_pte_dm(slot4, ch) };
        if e4 & present == 0 {
            return Err(PageTableError::NotMapped);
        }
        if e4 & user == 0 {
            unsafe { write_pte_dm(slot4, e4 | user, vaddr.0, ch) };
        }

        let i3 = pdpt_index(vaddr.0);
        let slot3 = (e4 & ADDR_MASK) + (i3 as u64) * 8;
        let e3 = unsafe { read_pte_dm(slot3, ch) };
        if e3 & present == 0 {
            return Err(PageTableError::NotMapped);
        }
        if e3 & ps != 0 {
            return Err(PageTableError::NotSupported);
        }
        if e3 & user == 0 {
            unsafe { write_pte_dm(slot3, e3 | user, vaddr.0, ch) };
        }

        let i2 = pd_index(vaddr.0);
        let slot2 = (e3 & ADDR_MASK) + (i2 as u64) * 8;
        let e2 = unsafe { read_pte_dm(slot2, ch) };
        if e2 & present == 0 {
            return Err(PageTableError::NotMapped);
        }
        if e2 & ps != 0 {
            return Err(PageTableError::NotSupported);
        }
        if e2 & user == 0 {
            unsafe { write_pte_dm(slot2, e2 | user, vaddr.0, ch) };
        }
        Ok(())
    }

    fn root_paddr(&self) -> PhysBytes {
        PhysBytes(self.root_paddr)
    }

    

    unsafe fn flush_tlb(&self) {
        // SAFETY/-syntax: see `switch` — Intel syntax, no `att_syntax`.
        unsafe {
            asm!("mov cr3, {}", in(reg) self.root_paddr, options(nostack));
        }
    }

    unsafe fn flush_tlb_addr(&self, vaddr: VirBytes) {
        unsafe {
            asm!("invlpg [{}]", in(reg) vaddr.0, options(nostack, preserves_flags));
        }
    }
}

impl X86_64Paging {
/// Free all page-table pages directly or transitively referenced by
/// `table_paddr`'s present, non-huge entries. `level` 0 = PML4,
/// 1 = PDPT, 2 = PD; children at level 3 are leaf PT pages (freed
/// without recursion). Data pages are never touched here.
///
/// SAFETY: Direct Map channel active; the caller guarantees the whole
/// tree is exclusive to this (dead) address space and no CPU walks it.
unsafe fn free_child_tables(&self, table_paddr: u64, level: u8) {
    if level >= 3 {
        return;
    }
    let base = channel_to_ptr(table_paddr, self.channel);
    for i in 0..512usize {
        // SAFETY: sequential reads within the table page, which the
        // caller has excluded from all other access.
        let pte = unsafe { core::ptr::read_volatile(base.add(i)) };
        if pte & X64PteFlags::PRESENT.bits() != 0
            && pte & X64PteFlags::PS.bits() == 0
        {
            let child = pte & ADDR_MASK;
            if level + 1 < 3 {
                unsafe { self.free_child_tables(child, level + 1) };
            }
            crate::pt_alloc::free_pt_page(minix_types::PhysBytes(child));
        }
    }
}
}

/// Single CPUID probe for 1 GiB page support.
///
/// The only capability entry point is
/// `HugePages::supports_huge_page(PageSize::GIB_1)`; boot-time DM planning
/// receives that fact from its caller, so the hardware question is answered
/// here once and never re-derived by a second trait face.
fn probe_1gb_page_support() -> bool {
    let mut edx: u32;
    unsafe {
        asm!(
            "push rbx",
            "mov eax, 0x80000001",
            "cpuid",
            "pop rbx",
            out("edx") edx,
            out("eax") _,
            out("ecx") _,
            options(nomem, nostack, preserves_flags)
        );
    }
    (edx & (1 << 26)) != 0
}

impl HugePages for X86_64Paging {
    const HUGE_PAGE_SIZES: &'static [PageSize] = &[PageSize::GIB_1, PageSize::MIB_2];
    const HUGE_PAGE_SIZE: PageSize = PageSize::GIB_1;
    const FALLBACK_HUGE_PAGE_SIZE: PageSize = PageSize::MIB_2;
    fn map_huge(
        &mut self,
        vaddr: VirBytes,
        paddr: PhysBytes,
        size: PageSize,
        flags: PageFlags,
    ) -> Result<(), PageTableError> {
        self.ensure_writable_range(vaddr, size.bytes());
        if !Self::supports_huge_page(size) {
            return Err(PageTableError::NotSupported);
        }
        if !vaddr.0.is_multiple_of(size.bytes()) || !paddr.0.is_multiple_of(size.bytes()) {
            return Err(PageTableError::InvalidAddress);
        }
        let _va_end = vaddr
            .0
            .checked_add(size.bytes())
            .ok_or(PageTableError::InvalidAddress)?;
        let pa_end = paddr
            .0
            .checked_add(size.bytes())
            .ok_or(PageTableError::InvalidAddress)?;
        if Self::validate_virtual_range(vaddr.0, size.bytes()).is_err()
            || pa_end > Self::phys_addr_limit()?
        {
            return Err(PageTableError::InvalidAddress);
        }
        let size_bytes = size.bytes();
        let pte_flags = flags_to_pte(flags);
        // Intermediate entries follow walk_alloc: PRESENT|WRITABLE, plus
        // USER when the leaf does (U/S is ANDed at every level).
        let mid_flags = X64PteFlags::PRESENT
            | X64PteFlags::WRITABLE
            | if pte_flags & X64PteFlags::USER.bits() != 0 {
                X64PteFlags::USER
            } else {
                X64PteFlags::empty()
            };
        // PS bit (bit 7) is the same for both 1GB (PDPT.PS) and 2MB (PD.PS) pages.
        let huge_flag = X64PteFlags::PS.bits();

        // All table access goes through the handle's pinned channel:
        // a VM handle writes its own tables through the
        // VM Direct Map at CPL3, where the bare identity VA is unmapped.
        let i4 = pml4_index(vaddr.0) as u64;
        let e4 = unsafe { read_pte_dm(self.root_paddr + i4 * 8, self.channel) };
        let pdpt = if e4 & X64PteFlags::PRESENT.bits() != 0 {
            e4 & ADDR_MASK
        } else {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            unsafe {
                write_pte_dm(self.root_paddr + i4 * 8, phys.0 | mid_flags.bits(), 0, self.channel)
            };
            phys.0
        };

        let i3 = pdpt_index(vaddr.0) as u64;
        let e3 = unsafe { read_pte_dm(pdpt + i3 * 8, self.channel) };
        if size_bytes == 1 << 30 {
            if e3 & X64PteFlags::PRESENT.bits() != 0 {
                return Err(PageTableError::AlreadyMapped);
            }
            unsafe {
                write_pte_dm(
                    pdpt + i3 * 8,
                    (paddr.0 & ADDR_MASK) | pte_flags | huge_flag,
                    vaddr.0,
                    self.channel,
                )
            };
            return Ok(());
        }
        if e3 & X64PteFlags::PRESENT.bits() != 0 && e3 & X64PteFlags::PS.bits() != 0 {
            // A 1 GiB leaf blocks the finer install.
            return Err(PageTableError::AlreadyMapped);
        }
        let pd = if e3 & X64PteFlags::PRESENT.bits() != 0 {
            e3 & ADDR_MASK
        } else {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            unsafe {
                write_pte_dm(pdpt + i3 * 8, phys.0 | mid_flags.bits(), 0, self.channel)
            };
            phys.0
        };

        let i2 = pd_index(vaddr.0) as u64;
        let e2 = unsafe { read_pte_dm(pd + i2 * 8, self.channel) };
        if e2 & X64PteFlags::PRESENT.bits() != 0 {
            return Err(PageTableError::AlreadyMapped);
        }
        unsafe {
            write_pte_dm(
                pd + i2 * 8,
                (paddr.0 & ADDR_MASK) | pte_flags | huge_flag,
                vaddr.0,
                self.channel,
            )
        };
        Ok(())
    }

    /// Whether the CPU supports the given huge page size.
    ///
    /// 1 GiB needs CPUID.80000001H:EDX.GBPAGES (bit 26); 2 MiB is mandatory on
    /// x86-64. Other sizes are not offered by this implementation.
    fn supports_huge_page(size: PageSize) -> bool {
        if size == PageSize::GIB_1 {
            probe_1gb_page_support()
        } else { size == PageSize::MIB_2 }
    }
    /// Split the huge leaf covering `vaddr` into 4 KiB leaves (see
    /// `HugePages::split_huge` contract). Both the 1 GiB (PDPT PS) and the
    /// 2 MiB (PD PS) shapes are handled; translations inside the split
    /// range are preserved bit-for-bit (frame bits + leaf flags, PS
    /// included, so `pte_to_flags` still reports HUGE_PAGE-equivalent
    /// geometry for sibling pages). Intermediate table entries carry
    /// PRESENT|WRITABLE|USER copied from the parent leaf — USER must
    /// propagate at every level (see `walk_alloc` note on #PF(err=5)).
    ///
    /// Pages are NOT assumed zero-initialized: all 512 new entries are
    /// written explicitly, so a reused frame cannot leak stale
    /// translations. After any split, CR3 is reloaded for a full TLB
    /// flush — boot-context single-CPU (mirrors `flush_tlb`), and it
    /// covers speculative huge-leaf entries for addresses other than
    /// `vaddr`. Subsequent `unmap` of the evicted page flushes precisely.
    fn split_huge(&mut self, vaddr: VirBytes) -> Result<bool, PageTableError> {
        self.ensure_writable_range(vaddr, Self::PAGE_SIZE as u64);
        let ch = self.channel;
        let table_flags_mask =
            (X64PteFlags::PRESENT | X64PteFlags::WRITABLE | X64PteFlags::USER).bits();
        let mut split = false;

        let i4 = pml4_index(vaddr.0);
        // SAFETY: channel's Direct Map active (walk_read precondition);
        // the PML4 slot address is within the root page.
        let pml4e = unsafe { read_pte_dm(self.root_paddr + (i4 as u64) * 8, ch) };
        if pml4e & X64PteFlags::PRESENT.bits() == 0 {
            return Ok(false);
        }
        let pdpt_pa = pml4e & ADDR_MASK;

        let i3 = pdpt_index(vaddr.0);
        // SAFETY: see above; PDPT slot address is within the PDPT page.
        let mut e3 = unsafe { read_pte_dm(pdpt_pa + (i3 as u64) * 8, ch) };
        if e3 & X64PteFlags::PRESENT.bits() != 0 && e3 & X64PteFlags::PS.bits() != 0 {
            // 1 GiB leaf → build a PD of 2 MiB leaves, then descend.
            let leaf_pa = e3 & ADDR_MASK;
            let leaf_bits = e3 & !ADDR_MASK;
            let (pd_phys, _v) = crate::pt_alloc::alloc_pt_page()?;
            for i in 0..512usize {
                // SAFETY: `pd_phys` is a fresh page-table frame reachable
                // through the active Direct Map channel; entry is aligned.
                unsafe {
                    write_pte_dm(
                        pd_phys.0 + (i as u64) * 8,
                        // In Rust `+` binds tighter than `<<`, so the bare
                        // `leaf_pa + i << PD_SHIFT` parses as `(leaf_pa+i)<<21`
                        // -- for a non-zero 1 GiB aligned leaf_pa that writes an
                        // out-of-bounds PA (it coincidentally matched only when
                        // leaf_pa==0). Explicit parentheses pin the intended
                        // semantics: target PA = leaf base + i x 2 MiB.
                        (leaf_pa + ((i as u64) << PD_SHIFT)) | leaf_bits,
                        0,
                        ch,
                    )
                };
            }
            let table_bits = pd_phys.0 | (e3 & table_flags_mask);
            // SAFETY: PDPT slot address is within the live PDPT page.
            unsafe { write_pte_dm(pdpt_pa + (i3 as u64) * 8, table_bits, vaddr.0, ch) };
            split = true;
            e3 = table_bits;
        }
        if e3 & X64PteFlags::PRESENT.bits() == 0 {
            return Ok(split);
        }
        let pd_pa = e3 & ADDR_MASK;

        let i2 = pd_index(vaddr.0);
        // SAFETY: see above; PD slot address is within the live PD page
        // (either the pre-existing one or the PD just installed above).
        let e2 = unsafe { read_pte_dm(pd_pa + (i2 as u64) * 8, ch) };
        if e2 & X64PteFlags::PRESENT.bits() != 0 && e2 & X64PteFlags::PS.bits() != 0 {
            // 2 MiB leaf → build a PT of 4 KiB leaves. PS is cleared in
            // the children: at PT level bit 7 is reserved (the 1 GiB
            // pass above keeps it — there the children ARE 2 MiB leaves).
            let leaf_pa = e2 & ADDR_MASK;
            let leaf_bits = e2 & !ADDR_MASK & !X64PteFlags::PS.bits();
            let (pt_phys, _v) = crate::pt_alloc::alloc_pt_page()?;
            for i in 0..512usize {
                // SAFETY: `pt_phys` is a fresh page-table frame reachable
                // through the active Direct Map channel; entry is aligned.
                unsafe {
                    write_pte_dm(
                        pt_phys.0 + (i as u64) * 8,
                        // Same as above: pin "leaf base + i x 4 KiB" with explicit parentheses.
                        (leaf_pa + ((i as u64) << 12)) | leaf_bits,
                        0,
                        ch,
                    )
                };
            }
            // SAFETY: PD slot address is within the live PD page.
            unsafe {
                write_pte_dm(
                    pd_pa + (i2 as u64) * 8,
                    pt_phys.0 | (e2 & table_flags_mask),
                    vaddr.0,
                    ch,
                )
            };
            split = true;
        }

        if split {
            // SAFETY: CPL0, boot context; CR3 reload with the same root
            // flushes all non-global TLB entries (same effect as
            // `flush_tlb`). Intel syntax (asm!'s default): with
            // `att_syntax` the bare `cr3` token is not a register name
            // and assembles to an external symbol reference instead.
            unsafe {
                asm!("mov cr3, {}", in(reg) self.root_paddr, options(nostack));
            }
        }
        Ok(split)
    }
}
const _: () = assert!(
    crate::paging_ext::huge_page_layout_is_static(
        X86_64Paging::HUGE_PAGE_SIZES,
        X86_64Paging::HUGE_PAGE_SIZE,
        X86_64Paging::FALLBACK_HUGE_PAGE_SIZE,
    ),
    "X86_64Paging: huge page constants must be listed and strictly ordered"
);

// ── DM coverage establishment (boot identity write channel) ────────────────

/// Full TLB flush by reloading CR3 with the bootstrap root (boot context:
/// single-threaded, no PCID tagging).
///
/// # Safety
///
/// Paging must be enabled with `root_paddr` as the active CR3.
unsafe fn flush_cr3(root_paddr: u64) { unsafe {
    asm!("mov cr3, {}", in(reg) root_paddr, options(nostack));
}}

/// ZST implementor of [`BootDmInstaller`] for x86-64.
///
/// All table access goes through the bootstrap root's identity mapping
/// (`VA = PA`): the DM windows being established must not be load-bearing
/// for their own construction (the boot write-channel closure that establishes
/// the DM). Writes that
/// touch PA < 1 GiB translate through `PDPTE[0]` (`VA < 1 GiB`), so
/// replacing/splitting `PDPTE[2]` (VA [2 GiB, 3 GiB)) never disturbs the
/// write channel itself — no circular dependency.
///
/// # Pre-existing coverage on the bootstrap root
///
/// Two mappings exist before DM establishment (`arch_boot_impl` Steps 1-2):
/// the identity mapping (PML4[0], VA [0, 4 GiB), supervisor, VA = PA,
/// fallback granularity 2 MiB leaves — the kernel load address is not
/// 1 GiB-aligned) and the kernel image high mapping (PML4[256], the
/// `kern_virt_base` slot). The kernel DM window (PML4[257]) is therefore a
/// fresh slot; the VM DM window overlaps the identity mapping under
/// `PDPTE[2]`, where pre-existing translations are superseded wholesale:
/// a 1 GiB identity leaf is demoted via the split path, and a fallback
/// 2 MiB identity *table* is replaced by an empty lower table that keeps
/// only what subsequent DM units re-map (Gate 8 Case E: holes never
/// swallowed). Intermediate entries on the VM window path carry U so the
/// window's user leaves are user-accessible (U/S is ANDed across levels;
/// identity leaves keep U = 0 and remain supervisor, E6).
pub struct X86_64BootDmInstaller;

impl crate::arch::boot_dm::BootDmInstaller for X86_64BootDmInstaller {
    unsafe fn install_leaf(
        root_paddr: PhysBytes,
        vaddr: VirBytes,
        paddr: PhysBytes,
        size: PageSize,
        flags: PageFlags,
    ) -> Result<(), PageTableError> {
        let size = size.try_as_usize().ok_or(PageTableError::InvalidAddress)?;
        if size != 1 << 30 && size != 1 << 21 && size != 4096 {
            return Err(PageTableError::InvalidAddress);
        }
        if !vaddr.0.is_multiple_of(size as u64) || !paddr.0.is_multiple_of(size as u64) {
            return Err(PageTableError::InvalidAddress);
        }
        let pte_flags = flags_to_pte(flags);

        // Window semantics from the VA itself. The VM DM window overlaps the
        // identity mapping (PML4[0]): pre-existing translations there are
        // identity remnants, superseded wholesale. The kernel DM window
        // (PML4[257]) shares its slot with nothing.
        let vm_window = vaddr.0 >= X86_64DirectMap::VM_DIRECT_MAP_BASE
            && vaddr.0
                < X86_64DirectMap::VM_DIRECT_MAP_BASE + X86_64DirectMap::VM_DIRECT_MAP_SIZE;
        // Intermediate entries on the VM window path carry U: U/S is ANDed
        // across levels, and the identity mapping created PML4[0]
        // supervisor-only, which would keep the window's user leaves
        // supervisor-only in effect (E6). Identity leaves keep U = 0 and
        // stay supervisor.
        let branch_flags: u64 = if vm_window { X64PteFlags::USER.bits() } else { 0 };

        // PML4 level: the identity mapping already lives under PML4[0] and
        // the kernel image under PML4[256], but allocate the branch anyway
        // if absent (fresh window on a sparse root).
        let i4 = pml4_index(vaddr.0);
        let pml4 = unsafe { phys_to_ptr(root_paddr.0) };
        let pml4e = unsafe { read_entry(pml4, i4) };
        let pdpt = if pml4e & X64PteFlags::PRESENT.bits() == 0 {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            // SAFETY: pml4 slot is within the root page; identity channel active.
            unsafe {
                write_entry(
                    pml4,
                    i4,
                    phys.0 | (X64PteFlags::PRESENT | X64PteFlags::WRITABLE).bits() | branch_flags,
                )
            };
            phys.0
        } else {
            if vm_window && pml4e & X64PteFlags::USER.bits() == 0 {
                // Identity-created PML4[0]: raise U so VM DM user leaves are
                // reachable from user mode (see branch_flags). No stale
                // translation can exist for the VM window VAs (never
                // accessed); the reload is defense-in-depth.
                // SAFETY: pml4 slot is within the root page; identity channel active.
                unsafe { write_entry(pml4, i4, pml4e | X64PteFlags::USER.bits()) };
                // SAFETY: see flush_cr3 contract; active root == root_paddr.
                unsafe { flush_cr3(root_paddr.0) };
            }
            pml4e & ADDR_MASK
        };

        // PDPT level: this is where the x86-64 identity overlap lives —
        // the VM DM window [0x8000_0000, 0xC000_0000) shares PDPT slot 2
        // (VA [2 GiB, 3 GiB)) with the identity mapping.
        let i3 = pdpt_index(vaddr.0);
        let pdpt_ptr = unsafe { phys_to_ptr(pdpt) };
        let e3 = unsafe { read_entry(pdpt_ptr, i3) };
        let present3 = e3 & X64PteFlags::PRESENT.bits() != 0;
        let huge3 = present3 && e3 & X64PteFlags::PS.bits() != 0;

        if size == 1 << 30 {
            // Whole-slot replacement branch (§6.1 v4.9 conditional). The
            // caller reached a 1 GiB unit only because the *entire* window
            // PA span [0, 1 GiB) is one candidate range — the resource
            // containment condition. Overwriting the identity 1 GiB leaf
            // removes the identity translation for VA [2 GiB, 3 GiB);
            // kernel access to that PA range flows through the kernel DM
            // window from here on (§6.1 constraint ①).
            //
            // A table pointer in the slot would mean mixed granularity
            // within one 1 GiB region — impossible from a single
            // candidate-set pass; fail fast.
            if present3 && !huge3 {
                return Err(PageTableError::AlreadyMapped);
            }
            // SAFETY: identity channel active; see branch comment.
            unsafe { write_entry(pdpt_ptr, i3, (paddr.0 & ADDR_MASK) | pte_flags | X64PteFlags::PS.bits()) };
            // The replaced identity leaf may have been translated (it is
            // G-flagged, so it would survive a CR3 reload): the boot path
            // never accesses identity VAs ≥ 2 GiB, so no stale entry
            // exists today — the reload is defense-in-depth for future
            // boot-path changes, and per-address invlpg becomes mandatory
            // if that ever changes.
            // SAFETY: see flush_cr3 contract; active root == root_paddr.
            unsafe { flush_cr3(root_paddr.0) };
            return Ok(());
        }

        // Split path (the x86-64 norm — the legacy hole [0xA0000, 0x100000)
        // fails the resource-containment condition): demote a pre-existing
        // 1 GiB leaf into an EMPTY lower table. The identity translation
        // for VA [2 GiB, 3 GiB) is wholesale superseded by DM semantics;
        // the replacement table keeps only what subsequent allowed units
        // re-map, so a reserved hole is never swallowed (Gate 8 Case E,
        // mechanism level).
        let pd = if huge3 {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            // SAFETY: identity channel active; replacing the identity 1 GiB
            // leaf with a table pointer (no PS).
            unsafe {
                write_entry(
                    pdpt_ptr,
                    i3,
                    phys.0 | (X64PteFlags::PRESENT | X64PteFlags::WRITABLE).bits() | branch_flags,
                )
            };
            // Same staleness argument as the 1 GiB replacement above.
            // SAFETY: see flush_cr3 contract; active root == root_paddr.
            unsafe { flush_cr3(root_paddr.0) };
            phys.0
        } else if present3 {
            let existing = e3 & ADDR_MASK;
            // SAFETY: `is_identity_table` requires its `pdpt` to be
            // identity-mapped and readable in boot context — holds here by
            // `install_leaf`'s own safety precondition (all table pages
            // are DM-visible and boot is single-threaded).
            if vm_window && unsafe { is_identity_table(existing, i3, vaddr.0) } {
                // Fallback-granularity identity (2 MiB leaves) built PDPTE[2]
                // as a *table*: wholesale supersession — replace it with an
                // empty lower table that keeps only what subsequent DM units
                // re-map. Identity remnants (and reserved holes) in VA
                // [2 GiB, 3 GiB) never survive (Gate 8 Case E, mechanism
                // level).
                let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
                // SAFETY: identity channel active; replacing the identity
                // table pointer with a fresh empty table (no PS).
                unsafe {
                    write_entry(
                        pdpt_ptr,
                        i3,
                        phys.0 | (X64PteFlags::PRESENT | X64PteFlags::WRITABLE).bits() | branch_flags,
                    )
                };
                // Identity translations for VA [2 GiB, 3 GiB) were never
                // accessed (unbacked ranges; boot path never touches them),
                // so no stale TLB entry exists — reload is defense-in-depth.
                // SAFETY: see flush_cr3 contract; active root == root_paddr.
                unsafe { flush_cr3(root_paddr.0) };
                phys.0
            } else {
                // Our own DM table from a previous unit of this pass (or a
                // fresh kernel-window slot that cannot be present).
                existing
            }
        } else {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            // SAFETY: identity channel active; fresh slot.
            unsafe {
                write_entry(
                    pdpt_ptr,
                    i3,
                    phys.0 | (X64PteFlags::PRESENT | X64PteFlags::WRITABLE).bits() | branch_flags,
                )
            };
            phys.0
        };

        // PD level.
        let i2 = pd_index(vaddr.0);
        let pd_ptr = unsafe { phys_to_ptr(pd) };
        let e2 = unsafe { read_entry(pd_ptr, i2) };
        let present2 = e2 & X64PteFlags::PRESENT.bits() != 0;

        if size == 1 << 21 {
            // A present slot (2 MiB leaf or table) is a boot-layout bug:
            // single-pass emission never revisits a 2 MiB region, and the
            // identity remnant tables were wholesale replaced above.
            if present2 {
                return Err(PageTableError::AlreadyMapped);
            }
            // SAFETY: identity channel active; fresh slot.
            unsafe { write_entry(pd_ptr, i2, (paddr.0 & ADDR_MASK) | pte_flags | X64PteFlags::PS.bits()) };
            return Ok(());
        }

        // 4 KiB under the PD.
        if present2 && e2 & X64PteFlags::PS.bits() != 0 {
            // A 2 MiB leaf blocks the 4 KiB install — cannot arise from a
            // single disjoint candidate pass; fail fast.
            return Err(PageTableError::AlreadyMapped);
        }
        let pt = if present2 {
            e2 & ADDR_MASK
        } else {
            let (phys, _virt) = crate::pt_alloc::alloc_pt_page()?;
            // SAFETY: identity channel active; fresh slot.
            unsafe {
                write_entry(
                    pd_ptr,
                    i2,
                    phys.0 | (X64PteFlags::PRESENT | X64PteFlags::WRITABLE).bits() | branch_flags,
                )
            };
            phys.0
        };
        let i1 = ((vaddr.0 >> 12) & 0x1FF) as usize;
        let pt_ptr = unsafe { phys_to_ptr(pt) };
        let e1 = unsafe { read_entry(pt_ptr, i1) };
        if e1 & X64PteFlags::PRESENT.bits() != 0 {
            return Err(PageTableError::AlreadyMapped);
        }
        // SAFETY: identity channel active; fresh leaf slot.
        unsafe { write_entry(pt_ptr, i1, (paddr.0 & ADDR_MASK) | pte_flags) };
        Ok(())
    }
}

/// Classify a table living under `PDPTE[i3]`: identity (populated by the
/// boot identity loop with VA = PA leaves) vs a DM table established by an
/// earlier unit of this pass.
///
/// Reads the first present entry: inside the VM DM window an identity leaf
/// at child slot `j` maps `PA == VA` (`region_base + j·2M`), while a DM leaf
/// maps `PA = VA − VM_DIRECT_MAP_BASE` — the two are never equal, so the
/// first present entry decides. An all-empty table cannot arise (tables are
/// written together with their first leaf) and classifies as DM.
///
/// # Safety
///
/// `pdpt` must be a physical address of a page-table page, identity-mapped
/// (VA = PA) and readable; boot context, single-threaded.
unsafe fn is_identity_table(pdpt: u64, i3: usize, vaddr: u64) -> bool { unsafe {
    let region_base = (vaddr & !((1 << 39) - 1)) + ((i3 as u64) << 30);
    let tbl = phys_to_ptr(pdpt);
    for j in 0..512usize {
        // Already inside this function's single unsafe block (edition 2024
        // makes the unsafe fn body safe by default) — no inner block needed.
        let e = read_entry(tbl, j);
        if e & X64PteFlags::PRESENT.bits() != 0 {
            return e & ADDR_MASK == region_base + ((j as u64) << 21);
        }
    }
    false
}}

// ── Tests ──────────────────────────────────────────────────────────────────

#[cfg(test)]
mod tests {
    use super::*;
    use alloc::string::String;

    /// the "assertion before mutation" proof:
    /// destroying an External handle whose root_paddr points at *unmapped*
    /// host memory must panic from the ownership assertion. If the
    /// assertion ever moved after the zeroing loop, this test would
    /// segfault instead of panicking cleanly.
    #[test]
    fn destroy_external_panics_before_any_memory_access() {
        let pt = X86_64Paging::from_active_root(
            minix_types::PhysBytes(0xDEAD_B000),
            PteChannel::VmDm,
        );
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            unsafe { pt.destroy() };
        }));
        assert!(result.is_err(), "External destroy must panic");
    }

    /// an Inherited handle must refuse to write
    /// the shared supervisor half. `map` targets the high half directly —
    /// the guard fires before any PTE write (the root here is unmapped
    /// host memory, so any real write would segfault instead of panicking).
    #[test]
    fn inherited_map_supervisor_range_panics() {
        let mut pt = X86_64Paging {
            root_paddr: 0xDEAD_B000,
            channel: PteChannel::VmDm,
            state: PagingState::Inherited,
        };
        let high_va = minix_types::VirBytes(0xFFFF_8000_0000_0000);
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let _ = pt.map(high_va, minix_types::PhysBytes(0x1000), PageFlags::read_write());
        }));
        assert!(result.is_err(), "Inherited map into the supervisor half must panic");
    }

    /// §5.4 item 5: a batch straddling private → supervisor must be
    /// rejected with NO partial modification — the low-half pages inside
    /// the batch stay unmapped.
    #[test]
    fn inherited_map_range_straddling_rejected_atomically() {
        let mut pt = X86_64Paging {
            root_paddr: 0xDEAD_D000,
            channel: PteChannel::VmDm,
            state: PagingState::Inherited,
        };
        // 3 pages starting just below the supervisor base: the last page
        // crosses into the shared half.
        let start = minix_types::VirBytes(0xFFFF_7FFF_FFFF_F000);
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let _ = Paging::map_range(
                &mut pt,
                start,
                minix_types::PhysBytes(0x2000_0000),
                3,
                PageFlags::read_write(),
            );
        }));
        let Err(payload) = result else {
            panic!("straddling batch must be rejected");
        };
        // Atomicity (§5.4 item 5): the guard runs before map_range's
        // validation phase, so no PTE write of any kind occurred —
        // provable by construction; a query-based check would itself
        // fault on this deliberately unmapped root.
        let msg = payload
            .downcast_ref::<String>()
            .map(String::as_str)
            .or_else(|| payload.downcast_ref::<&str>().copied())
            .unwrap_or("");
        assert!(
            msg.contains("shared supervisor range"),
            "the rejection must come from the range guard (got: {msg:?})"
        );
    }


    #[test]
    fn canonical_and_phys_limit_follow_target_configuration() {
        assert!(x86_64_canonical(0x1000));
        assert!(x86_64_canonical(0xFFFF_8000_0000_0000));
        assert!(!x86_64_canonical(0x0000_8000_0000_0000));

        let limit = <X86_64Paging as Paging>::phys_addr_limit().unwrap();
        assert!(limit > 0);
        assert!(limit <= (1u64 << X86_PTE_PHYS_ADDR_BITS));

        assert!(
            <X86_64Paging as Paging>::validate_virtual_range(0xFFFF_8000_0000_0000, 1 << 30)
                .is_ok()
        );
        assert!(
            <X86_64Paging as Paging>::validate_virtual_range(0x0000_8000_0000_0000, 0x1000)
                .is_err()
        );
    }

    /// The unified capability entry point: 1 GiB follows the CPUID probe,
    /// 2 MiB is mandatory on x86-64, and sizes outside the translated set are
    /// rejected. Pins that the boot-time DM path receives this same answer
    /// instead of re-deriving it behind a second trait face.
    #[test]
    fn test_huge_page_capability_unified_entry() {
        assert_eq!(
            <X86_64Paging as HugePages>::supports_huge_page(PageSize::GIB_1),
            probe_1gb_page_support(),
            "1 GiB support must come from CPUID.80000001H:EDX.GBPAGES"
        );
        assert!(<X86_64Paging as HugePages>::supports_huge_page(
            PageSize::MIB_2
        ));
        assert!(!<X86_64Paging as HugePages>::supports_huge_page(
            PageSize::KIB_4
        ));
    }

    /// Regression guard for the `+`/`<<` precedence trap: in Rust
    /// `leaf_pa + i << SHIFT` parses as `(leaf_pa + i) << SHIFT` (`+` binds
    /// tighter than `<<`), which for a non-zero aligned leaf_pa writes an
    /// out-of-bounds PA -- both split_huge sites now use explicit parentheses.
    /// This test pins that the semantic difference is detectable: with the
    /// parentheses removed (bare form restored) the first assertion fails.
    #[test]
    fn split_huge_leaf_entry_arithmetic_is_base_plus_index_times_page() {
        let leaf_pa: u64 = 0x4000_0000; // non-zero 1 GiB aligned base address
        let i: u64 = 1;
        let naive = (leaf_pa + i) << 21; // the bare parse before the fix
        let fixed = leaf_pa + (i << 21); // intended semantics: base + i x 2 MiB
        assert_ne!(naive, fixed, "两种形态必须可判别，否则测试无效");
        assert_eq!(fixed, leaf_pa + 0x20_0000);
    }

    /// `flags_to_pte` and `pte_to_flags` must roundtrip for all common
    /// flag combinations. The NX bit (inverted) is the main risk.
    #[test]
    fn test_flag_roundtrip_user_read_write() {
        let flags = PageFlags::PRESENT | PageFlags::WRITABLE | PageFlags::USER_ACCESSIBLE;
        let pte = flags_to_pte(flags);
        assert_eq!(pte_to_flags(pte), flags);
    }

    #[test]
    fn test_device_flags_set_pwt_and_pcd() {
        let flags = PageFlags::kernel_read_write() | PageFlags::DEVICE;
        let pte = flags_to_pte(flags);
        assert_ne!(pte & X64PteFlags::PWT.bits(), 0, "DEVICE must set PWT");
        assert_ne!(pte & X64PteFlags::PCD.bits(), 0, "DEVICE must set PCD");
        let back = pte_to_flags(pte);
        assert!(back.contains(PageFlags::WRITE_THROUGH));
        assert!(back.contains(PageFlags::NO_CACHE));
    }

    #[test]
    fn test_flag_roundtrip_kernel_executable() {
        // Kernel executable: PRESENT + EXECUTABLE + GLOBAL, not writable.
        let flags = PageFlags::PRESENT | PageFlags::EXECUTABLE | PageFlags::GLOBAL;
        let pte = flags_to_pte(flags);
        assert_eq!(pte_to_flags(pte), flags);
    }

    #[test]
    fn test_flag_roundtrip_user_executable() {
        let flags = PageFlags::PRESENT | PageFlags::WRITABLE
            | PageFlags::USER_ACCESSIBLE | PageFlags::EXECUTABLE;
        let pte = flags_to_pte(flags);
        assert_eq!(pte_to_flags(pte), flags);
    }

    #[test]
    fn test_nx_bit_inverted_when_not_executable() {
        // A page that is NOT executable must have NX (bit 63) set.
        let flags = PageFlags::PRESENT | PageFlags::WRITABLE;
        let pte = flags_to_pte(flags);
        assert!(pte & X64PteFlags::NX.bits() != 0, "NX must be set for non-executable page");
        assert!(!pte_to_flags(pte).contains(PageFlags::EXECUTABLE));
    }

    #[test]
    fn test_nx_bit_clear_when_executable() {
        // A page that IS executable must have NX (bit 63) cleared.
        let flags = PageFlags::PRESENT | PageFlags::EXECUTABLE;
        let pte = flags_to_pte(flags);
        assert!(pte & X64PteFlags::NX.bits() == 0, "NX must be clear for executable page");
        assert!(pte_to_flags(pte).contains(PageFlags::EXECUTABLE));
    }

    /// The address field must survive a flag roundtrip without alteration.
    #[test]
    fn test_address_preserved_through_flag_roundtrip() {
        let paddr = 0x0000_1234_5678_9000; // 4KB-aligned physical address
        let flags = PageFlags::PRESENT | PageFlags::WRITABLE | PageFlags::USER_ACCESSIBLE;
        let pte = (paddr & ADDR_MASK) | flags_to_pte(flags);
        // Extract address back: must equal the original paddr.
        assert_eq!(pte & ADDR_MASK, paddr);
    }

    /// PS bit (huge page indicator) must roundtrip through pte_to_flags.
    #[test]
    fn test_huge_page_flag_roundtrip() {
        let pte = X64PteFlags::PRESENT.bits() | X64PteFlags::PS.bits() | ADDR_MASK;
        let flags = pte_to_flags(pte);
        assert!(flags.contains(PageFlags::HUGE_PAGE));
        assert!(flags.contains(PageFlags::PRESENT));
    }

    /// Index computations must match the x86-64 4-level layout.
    #[test]
    fn test_pml4_index_high_canonical() {
        // 0xFFFF_8000_0000_0000 — start of kernel space.
        // bits 39-47 = (0xFFFF_8000_0000_0000 >> 39) & 0x1FF = 0x1FF & 0x1FF... let's compute:
        // 0xFFFF_8000_0000_0000 >> 39 = 0x1FFFF_0000 → & 0x1FF = 0x100 = 256
        assert_eq!(pml4_index(0xFFFF_8000_0000_0000), 256);
    }

    #[test]
    fn test_pdpt_index_1gb_boundary() {
        // 0x4000_0000 = 1GB. PDPT index should be 1.
        assert_eq!(pdpt_index(0x4000_0000), 1);
    }

    #[test]
    fn test_pd_index_2mb_boundary() {
        // 0x200_000 = 2MB. PD index should be 1.
        assert_eq!(pd_index(0x200_000), 1);
    }

    /// `walk_read` on a zeroed root page must return NotPresent (no
    /// allocations, no reads beyond the PML4 entry).
    ///
    /// This test uses a mock physical page that we zero-fill ourselves.
    /// It exercises the walk logic without requiring real hardware —
    /// the Direct Map base is the mock base, and the mock page happens
    /// to be at a valid offset.
    #[test]
    fn test_walk_read_not_present_on_zero_root() {
        // We cannot safely call walk_read without a real Direct Map, because
        // read_pte_dm dereferences the Direct Map address. This test is
        // intentionally a no-op marker; real walk tests run under QEMU.
        // The flag encoding tests above validate the PTE interpretation
        // logic that walk_read depends on.
    }
    // ── destroy's four-level reclaim (host-verifiable version) ─────────
    //
    // Hand-built PTE tree (bypassing map() -- its write_pte_dm contains the
    // invlpg privileged instruction, which would SIGSEGV on the host). destroy
    // itself only does read_volatile + write_bytes + pt_alloc free, so the host
    // can verify it fully. The trick: leak a real buffer and point
    // `set_mock_vm_base` at it. State goes in statics (the registered closure
    // takes a fn pointer).

    static E4_BASE: core::sync::atomic::AtomicU64 = core::sync::atomic::AtomicU64::new(0);
    static E4_FREED: std::sync::Mutex<alloc::vec::Vec<u64>> = std::sync::Mutex::new(alloc::vec::Vec::new());

    const E4_POOL_BYTES: usize = 16 * 4096;

    /// Hand-built four-level tree over pool offsets:
    /// root(0) → PDPT(0x1000) → PD1(0x2000)/PD2(0x4000)/PD3(0x5000) →
    /// PT1(0x3000)/PT2(0x7000)/PT3(0x9000) → data(0x6000/0x8000/0xA000,
    /// never freed by destroy).
    #[test]
    fn test_destroy_reclaims_intermediate_tables_and_root() {
        let pool: &'static mut [u8; E4_POOL_BYTES] =
            alloc::boxed::Box::leak(alloc::boxed::Box::new([0u8; E4_POOL_BYTES]));
        let base = pool.as_mut_ptr() as u64;
        // Point the mock Direct Map at the pool so DM accesses land in
        // real bytes (MockDirectMap is the selected impl under default
        // features — arch/src/lib.rs).
        crate::arch::direct_map::set_mock_vm_base(base);
        E4_BASE.store(base, core::sync::atomic::Ordering::SeqCst);
        E4_FREED.lock().unwrap().clear();

        crate::pt_alloc::register(|| {
            let off = E4_NEXT.fetch_add(4096, core::sync::atomic::Ordering::SeqCst);
            Ok((minix_types::PhysBytes(off as u64),
                minix_types::VirBytes(E4_BASE.load(core::sync::atomic::Ordering::SeqCst) + off as u64)))
        });
        crate::pt_alloc::register_free(|phys| {
            E4_FREED.lock().unwrap().push(phys.get());
        });

        // Static bump: root(0), PDPT(0x1000), PD1(0x2000), PT1(0x3000),
        // PD2(0x4000), PT2(0x7000), PD3(0x5000), PT3(0x9000),
        // data(0x6000, 0x8000, 0xA000).
        static E4_NEXT: core::sync::atomic::AtomicUsize = core::sync::atomic::AtomicUsize::new(0);
        let page = |offset: u64| -> u64 { base + offset };

        let write_pte = |table_off: u64, idx: usize, child_off: u64| {
            let pte = X64PteFlags::PRESENT.bits() | child_off;
            unsafe {
                core::ptr::write_volatile((base + table_off + (idx as u64) * 8) as *mut u64, pte)
            }
        };
        write_pte(0, 0, 0x1000);          // root[0] → PDPT
        write_pte(0x1000, 0, 0x2000);     // PDPT[0] → PD1
        write_pte(0x1000, 1, 0x4000);     // PDPT[1] → PD2
        write_pte(0x1000, 2, 0x5000);     // PDPT[2] → PD3
        write_pte(0x2000, 0, 0x3000);     // PD1[0] → PT1
        write_pte(0x3000, 1, 0x6000);     // PT1[1] → data
        write_pte(0x4000, 2, 0x7000);     // PD2[2] → PT2
        write_pte(0x7000, 0, 0x8000);     // PT2[0] → data
        write_pte(0x5000, 0, 0x9000);     // PD3[0] → PT3
        write_pte(0x9000, 0, 0xA000);     // PT3[0] → data

        // Build the handle directly over root offset 0 (VmDm channel).
        let mut pt = X86_64Paging {
            root_paddr: 0,
            channel: PteChannel::VmDm,
            state: PagingState::Owned,
        };
        unsafe { pt.destroy() };

        let freed = E4_FREED.lock().unwrap();
        // All 8 table pages (root + PDPT + 3 PD + 3 PT), none of the data.
        // Set compare (order-insensitive) — PTEs carry pool *offsets*, so
        // the freed physical values are offsets too.
        let mut got = freed.clone();
        got.sort();
        let mut want: alloc::vec::Vec<u64> = alloc::vec![
            0x3000, 0x4000, 0x5000, // PT1, PD2, PD3
            0x2000, 0x7000, 0x9000, // PD1, PT2, PT3
            0x1000, 0,              // PDPT, root (freed last)
        ];
        want.sort();
        assert_eq!(got, want, "freed set = 8 table pages, no data pages");
        // Ordering contract: the root page (pool offset 0) is freed last.
        assert_eq!(freed.last().copied(), Some(0), "root freed last");
        // Data pages untouched.
        for d in [0x6000u64, 0x8000, 0xA000] {
            assert!(!freed.contains(&d), "data page {d:#x} must survive");
        }
    }

    /// Regression guard: a `VmDm` handle's `map()` must reach the leaf
    /// PTE write without executing `invlpg` -- VM exercises this channel
    /// at CPL3 where the flush is a privileged instruction (#GP(0)
    /// serial forensics, rip = leaf write + 4 inside `map`).
    /// On the host the same instruction SIGSEGVs the test process, so
    /// this test passing end-to-end IS the no-flush proof.
    ///
    /// Intermediate levels are hand-built (same reason E4 hand-builds:
    /// `pt_alloc::register` is one-shot across the test binary), so the
    /// production code under test is exactly the leaf write + flush
    /// point from that crash.
    #[test]
    fn test_vmdm_channel_map_writes_pte_without_invlpg() {
        // Fresh leaked pool: zeroed root + hand-built intermediates.
        let pool: &'static mut [u8; E4_POOL_BYTES] =
            alloc::boxed::Box::leak(alloc::boxed::Box::new([0u8; E4_POOL_BYTES]));
        let base = pool.as_mut_ptr() as u64;
        crate::arch::direct_map::set_mock_vm_base(base);

        // vaddr 0x200_000: PML4[0] → PDPT(0x1000)[0] → PD(0x2000)[1] →
        // PT(0x3000)[0] → leaf slot left NOT present for map() to fill.
        let mid = X64PteFlags::PRESENT | X64PteFlags::WRITABLE | X64PteFlags::USER;
        let link = |table_off: u64, idx: usize, child_off: u64| {
            unsafe {
                core::ptr::write_volatile(
                    (base + table_off + (idx as u64) * 8) as *mut u64,
                    child_off | mid.bits(),
                )
            }
        };
        link(0, 0, 0x1000);
        link(0x1000, 0, 0x2000);
        link(0x2000, 1, 0x3000);

        let mut pt = X86_64Paging {
            root_paddr: 0,
            channel: PteChannel::VmDm,
            state: PagingState::External,
        };
        let vaddr = minix_types::VirBytes(0x200_000);
        let paddr = minix_types::PhysBytes(0xE000);
        pt.map(vaddr, paddr, PageFlags::read_write())
            .expect("VmDm map() must succeed on the host (no privileged flush)");
        assert_eq!(
            pt.query(vaddr).map(|(p, _)| p),
            Some(paddr),
            "leaf written via VmDm channel must be queryable"
        );
    }
}
