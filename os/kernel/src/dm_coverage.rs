//! Boot-time Direct Map coverage establishment (kernel boot path).
//!
//! Implements the coverage half of `07-paging_init_design` §6.1: after
//! paging is enabled on the bootstrap root, two DM windows are installed
//! into that same root —
//!
//! - **Kernel DM** first (supervisor RW, full PA span): the access backend
//!   for kernel-context `Paging` handles and general kernel PA access once
//!   the identity mapping is superseded.
//! - **VM DM** second (user RW, PA span clipped to `VM_DIRECT_MAP_SIZE`):
//!   the access backend for the VM server — self page-table walks, page
//!   zeroing, allocator metadata.
//!
//! Kernel DM is established first so that PA access to the superseded
//! identity range flows through the kernel channel from that point on
//! (§6.1 constraint ①).
//!
//! # Candidate union (five sources)
//!
//! Mapping candidates are the union of (the two-source union of §6.1,
//! extended by sources 3, 4 and 5):
//!
//! 1. **Resource-classified memmap ranges** — `KernelInfo.memmap`; the boot
//!    shim already restricts it to conventional RAM (the source of VM PMM
//!    RAM), so no additional type filtering happens here.
//! 2. **Explicit bootstrap PhysAccess ranges** — the VM self page-table
//!    tree: the root page and the boot bump region. Both are `LOADER_DATA`
//!    allocations that never appear in a conventional memmap; without
//!    explicit registration the self root could never become DM-covered
//!    (the §6.1 derivation gap).
//!
//! 3. **Boot module blobs** — `KernelInfo::boot_modules`; LOADER_DATA pages
//!    absent from the conventional memmap, read by VM `exec_bootproc`
//!    through the VM DM window.
//! 4. **Reserved (occupied) regions** — `KernelInfo::reserved_regions`; the
//!    UEFI allocations that are neither conventional RAM nor registered
//!    modules — including the pages the kernel image and stack land in.
//!    The boot identity windows cover the pre-DM execution footprint (shim,
//!    kernel LMA, bootstrap pool, firmware tables, device windows), so
//!    instruction and data fetches flow there, but a `kernel_phys_to_virt`
//!    (DM alias) access into a region outside sources 1–3 faults not-present
//!    when the PA falls in a gap between installed candidates.
//! 5. **Kernel image span** — `kern_phys_base`/`kern_size`, the
//!    reserved-class fact the kernel owns directly. It is installed as its
//!    own source so the DM alias of every image page exists even when the
//!    KernelInfo's memmap/reserved tables do not describe the image (the
//!    synthetic QEMU carriers).
//!
//! A candidate overlapping an earlier source is normalized by priority
//! interval difference: memmap is highest, then the bootstrap tree, boot
//! modules, the kernel image span, and finally reserved regions — each
//! source contributes only its non-overlapping remainders, so no leaf is
//! installed twice and no non-overlapping tail is dropped.
//! Source 5 is kernel-DM only. Source 4 is kernel-DM only as well (the VM
//! PMM eligibility filter keeps its memmap-based semantics).
//!
//! All PTE writes go through the bootstrap root's identity write channel
//! (`VA = PA`, the boot write-channel closure that establishes the DM); on
//! x86-64 the VM DM window
//! overlaps `PDPTE[2]` and its split path rewrites only VA [2 GiB, 3 GiB)
//! translation, orthogonal to the `VA < 1 GiB` write channel.
//!
//! # Window capacity note (riscv64)
//!
//! The Sv39 kernel half spans 256 GiB and the kernel DM base sits 1 GiB
//! above the high-half base, so the kernel DM window covers 255 GiB − 4 KiB
//! up to the canonical top. Current platforms stay far below that bound
//! (qemu virt RAM ≤ a few GiB); the VM PMM eligibility clip
//! (`VM_DIRECT_MAP_SIZE` = 16 GiB) caps the managed side at a much smaller
//! limit.

use crate::boot_alloc;
use minix_arch::arch::boot_arch::BootArch;
use minix_arch::arch::boot_dm::{
    DmPagePolicy, DmWindow, install_prevalidated_boot_dm_range, plan_dm_policy,
    preflight_boot_dm_range,
};
use minix_arch::paging::{PageFlags, PageTableError};
use minix_arch::paging_ext::PageSize;
use minix_arch::{CurrentDirectMap, DirectMapArch, DmRange};
use minix_boot::KernelInfo;
use minix_types::PhysBytes;

/// 4 KiB — the base leaf size of every current architecture.
const PAGE_SIZE: u64 = 4096;

/// Iterate every Direct Map candidate in the **semantic installation order**:
///
/// 1. kernel-window memmap
/// 2. kernel-window bootstrap tree
/// 3. VM-window memmap (clipped)
/// 4. VM-window bootstrap tree (clipped)
/// 5. per boot module: VM-window (clipped) then kernel-window
/// 6. kernel image span, kernel-window
/// 7. kernel-window reserved regions
///
/// Pass 1 (preflight) and pass 2 (install) MUST traverse this same sequence;
/// extracting it here guarantees they cannot drift apart.
/// `kernel_dm_pa_end` derives its upper bound from the same candidate set.
fn for_each_dm_candidate<A: BootArch, F>(
    kernel_info: &KernelInfo,
    root: PhysBytes,
    kernel_window: DmWindow<A>,
    vm_window: DmWindow<A>,
    mut f: F,
) -> Result<(), PageTableError>
where
    F: FnMut(DmRange, DmWindow<A>) -> Result<(), PageTableError>,
{
    let vm_capacity = vm_window.pa_capacity();
    // 1–2: kernel window
    for r in memmap_candidates(kernel_info) {
        f(r, kernel_window)?;
    }
    for r in bootstrap_tree_candidates(kernel_info, root)
        .into_iter()
        .flatten()
    {
        f(r, kernel_window)?;
    }
    // 3–4: VM window
    for r in memmap_candidates(kernel_info) {
        if let Some(clipped) = r.clipped_to(vm_capacity) {
            f(clipped, vm_window)?;
        }
    }
    for r in bootstrap_tree_candidates(kernel_info, root)
        .into_iter()
        .flatten()
    {
        if let Some(clipped) = r.clipped_to(vm_capacity) {
            f(clipped, vm_window)?;
        }
    }
    // 5: per boot module, VM first then kernel
    for r in boot_module_candidates(kernel_info, root) {
        if let Some(clipped) = r.clipped_to(vm_capacity) {
            f(clipped, vm_window)?;
        }
        f(r, kernel_window)?;
    }
    // 6: kernel image span (kernel window; the image is never a VM
    // resource, so it gets no VM-window alias)
    {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        let n = kernel_image_pieces(kernel_info, root, &mut out);
        for r in &out[..n] {
            f(*r, kernel_window)?;
        }
    }
    // 7: reserved regions, kernel window
    {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        for r in kernel_info.report.reserved_regions.iter() {
            let n = reserved_piece_count(
                kernel_info,
                root,
                DmRange::new(r.base.0, r.len as u64),
                &mut out,
            );
            for p in &out[..n] {
                f(*p, kernel_window)?;
            }
        }
    }
    Ok(())
}

/// Establish both DM windows on the bootstrap root.
///
/// Windows and page sizes come from one validated [`DmPagePolicy`]; this
/// function never re-derives either. All candidate geometry is preflighted
/// before the first leaf write. Any installation error is fatal for boot:
/// there is no rollback of partially written leaves, and a partial Direct
/// Map must not be handed to later phases.
///
/// # Safety
///
/// The caller must be in the single-threaded boot context, with the bootstrap
/// root active and reachable through the identity write channel, and every
/// page-table page inside the identity-mapped writable range.
pub unsafe fn establish_boot_dm<A: BootArch>(
    kernel_info: &KernelInfo,
    root: PhysBytes,
    policy: &DmPagePolicy<A>,
) -> Result<(), PageTableError> {
    let kernel_window = policy.kernel_window();
    let vm_window = policy.vm_window();

    // Pass 1: preflight every candidate of both windows before any write.
    // Candidate generators are pure functions of (kernel_info, root): they
    // never depend on the bump cursor, so pass 2 sees the same spans.
    for_each_dm_candidate(kernel_info, root, kernel_window, vm_window, |r, w| {
        preflight_boot_dm_range(r, w, policy)
    })?;

    // Pass 2: install the preflighted sequence in the same order.
    for_each_dm_candidate(kernel_info, root, kernel_window, vm_window, |r, w| {
        // SAFETY: pass 1 validated geometry; the caller owns the boot-context
        // contract.
        unsafe { install_prevalidated_boot_dm_range(root, r, w, policy) }
    })?;

    validate_bootstrap_tree(root);
    Ok(())
}
/// Highest PA the per-process window mapping must reach (handoff v5).
///
/// Reuses exactly the candidate set [`establish_boot_dm`] installs into
/// the kernel window (unlimited PA bound): memmap ∪ bootstrap tree ∪
/// boot modules ∪ reserved regions (source-4 candidates after the same
/// union filter). `build_vm_handoff` derives `kern_dm_pages` from this so
/// VM's `map_kernel` covers what the kernel actually accesses through
/// its Direct Map — a fixed 4-page sentinel would leave every address above
/// 16 KiB not-present after the first CR3 switch.
///
/// Returned value is page-rounded up (a `map()`-ready page count times
/// [`PAGE_SIZE`]); 0 only if there are no candidates at all (no real
/// boot shape). The contiguous mapping `[0, end)` VM builds is a
/// superset of the (possibly non-contiguous) candidate union — holes
/// gain supervisor-only translations to unbacked addresses nobody
/// touches.
pub fn kernel_dm_pa_end(kernel_info: &KernelInfo, root: PhysBytes) -> u64 {
    let mut max_end = 0u64;
    let mut note = |r: DmRange| {
        max_end = max_end.max(r.base.saturating_add(r.len));
    };
    for r in memmap_candidates(kernel_info) {
        note(r);
    }
    for r in bootstrap_tree_candidates(kernel_info, root)
        .into_iter()
        .flatten()
    {
        note(r);
    }
    for r in boot_module_candidates(kernel_info, root) {
        note(r);
    }
    {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        let n = kernel_image_pieces(kernel_info, root, &mut out);
        for r in &out[..n] {
            note(*r);
        }
    }
    {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        for r in kernel_info.report.reserved_regions.iter() {
            let n = reserved_piece_count(
                kernel_info,
                root,
                DmRange::new(r.base.0, r.len as u64),
                &mut out,
            );
            for p in &out[..n] {
                note(*p);
            }
        }
    }
    max_end.div_ceil(PAGE_SIZE) * PAGE_SIZE
}

/// Source 3: boot module blobs (`boot-shim: 12 boot modules loaded`).
///
/// The shim loads each module via `allocate_pages(LOADER_DATA)`, so the
/// final pre-EBS conventional-only memmap snapshot excludes those pages
/// (that is exactly how the VM PMM never hands out blob memory). But the
/// VM's `exec_bootproc` reads each image straight through the VM Direct
/// Map (`vm_server.rs` "no copy needed, unlike C") — an un-covered blob
/// page is a DM hole and the first ELF-magic read #PFs at CPL3 (first-light
/// forensics 2026-09-21: cr2 0x9de0e000 = DM of PA
/// 0x1de0e000, a module blob page).
///
/// Coverage is PTE-only and does not alter memmap semantics: the pages
/// stay invisible to PMM resource qualification (exclusion unchanged).
/// Module ranges beyond the VM window's PA limit are clipped by
/// `install_boot_dm_range` and stay outside VM DM representability — same
/// treatment as out-of-window memmap ranges.
///
/// Union semantics: a module range overlapping an earlier candidate
/// (memmap, root/bump) is dropped — re-installing the same window slot
/// is an `AlreadyMapped` boot refusal, not a silent overwrite. Real UEFI
/// layouts are disjoint (every allocation is a distinct `AllocatePages`
/// result); the filter guards fallback/test shapes.
///
/// Heap-free by necessity: this runs inside `arch_boot` before the kernel
/// heap exists — a `collect` here is a 64-byte `handle_alloc_error` boot
/// failure. Keep this path allocation-free.
fn boot_module_candidates<'a>(
    kernel_info: &'a KernelInfo,
    root: PhysBytes,
) -> impl Iterator<Item = DmRange> + 'a {
    let source2 = bootstrap_tree_candidates(kernel_info, root);
    kernel_info
        .report.boot_modules
        .iter()
        .map(|m| {
            // The shim allocates whole pages for each module but records the
            // exact byte length. DM ranges are page-granular by contract, and
            // coverage must include the padding pages the module occupies.
            let start = m.start.0;
            let len = m.len as u64;
            let len = len
                .checked_add(PAGE_SIZE - 1)
                .map(|v| v & !(PAGE_SIZE - 1))
                .unwrap_or(len);
            DmRange::new(start, len)
        })
        .filter(move |r| {
            let overlaps = |o: DmRange| r.base < o.base + o.len && o.base < r.base + r.len;
            !memmap_candidates(kernel_info).any(overlaps)
                && !source2.into_iter().flatten().any(overlaps)
        })
}

/// Upper bound on the piece count one priority-interval difference can
/// produce: each subtracted range splits at most one existing piece, so
/// `1 + candidates` pieces. The candidate sources are wire-bounded
/// (memmap ≤ 128, bootstrap tree ≤ 2, boot modules ≤ 12) plus the image
/// span itself, so 160 leaves headroom with no allocator involved.
const MAX_DM_PIECES: usize = 160;

/// The higher-priority candidate sources, in installation order: memmap,
/// the bootstrap tree and the boot modules. Source 5 (the kernel image
/// span) appends itself where it is the range being subtracted; a caller
/// subtracting *from* source 5 must not include it.
fn higher_priority_subs<'a>(
    kernel_info: &'a KernelInfo,
    root: PhysBytes,
) -> impl Iterator<Item = DmRange> + 'a {
    memmap_candidates(kernel_info)
        .chain(
            bootstrap_tree_candidates(kernel_info, root)
                .into_iter()
                .flatten(),
        )
        .chain(boot_module_candidates(kernel_info, root))
}

/// The raw kernel image span (`kern_phys_base`/`kern_size`).
fn kernel_image_range(kernel_info: &KernelInfo) -> DmRange {
    DmRange::new(kernel_info.report.kern_phys_base.0, kernel_info.report.kern_size)
}

/// Compute `range − subs` into `out`, returning the piece count.
///
/// This is the priority-interval difference: the subtracted union may
/// touch a range anywhere, and the non-overlapping remainders must survive
/// as their own segments instead of the whole range being dropped.
///
/// **Allocation-free by necessity**: this runs inside `arch_boot` before
/// the kernel's runtime heap exists. Both the working set and the scratch
/// copy are fixed arrays; an over-budget piece count is a fail-closed
/// assert, never a silent truncation of coverage.
fn subtract_into(
    range: DmRange,
    subs: impl Iterator<Item = DmRange>,
    out: &mut [DmRange; MAX_DM_PIECES],
) -> usize {
    let mut scratch = [DmRange::new(0, 0); MAX_DM_PIECES];
    let mut n = 1usize;
    out[0] = range;
    // Push with an explicit budget check: the piece count is bounded by
    // `1 + candidate count`, but a fail-closed panic is cheaper than
    // trusting that arithmetic across future candidate sources.
    let mut push = |buf: &mut [DmRange; MAX_DM_PIECES], m: &mut usize, p: DmRange| {
        assert!(
            *m < MAX_DM_PIECES,
            "dm_coverage: candidate piece budget exceeded (raise MAX_DM_PIECES)"
        );
        buf[*m] = p;
        *m += 1;
    };
    for s in subs {
        let s_end = s.base + s.len;
        let mut m = 0usize;
        for i in 0..n {
            let p = out[i];
            let p_end = p.base + p.len;
            // No overlap: piece survives unchanged.
            if s_end <= p.base || s.base >= p_end {
                push(&mut scratch, &mut m, p);
                continue;
            }
            // Head remainder [p.base, s.base) survives when the subtraction
            // starts inside the piece.
            if s.base > p.base {
                push(&mut scratch, &mut m, DmRange::new(p.base, s.base - p.base));
            }
            // Tail remainder [s_end, p_end) survives when the subtraction
            // ends before the piece does.
            if s_end < p_end {
                push(&mut scratch, &mut m, DmRange::new(s_end, p_end - s_end));
            }
        }
        out[..m].copy_from_slice(&scratch[..m]);
        n = m;
        if n == 0 {
            return 0;
        }
    }
    // Drop zero-length pieces (`DmRange` requires non-zero lengths).
    let mut k = 0usize;
    for i in 0..n {
        if out[i].len > 0 {
            out[k] = out[i];
            k += 1;
        }
    }
    k
}

/// Source 5 pieces: the kernel image span minus the higher-priority
/// sources, written into `out`.
///
/// In the UEFI legs the image is LOADER_DATA above the conventional
/// memmap. The production shim surfaces those pages through
/// `reserved_regions`, but that list is a *derived* view of a firmware
/// snapshot: a carrier may legitimately hand the kernel a KernelInfo
/// whose memmap and reserved table do not describe the image at all
/// (the `test-sysboot` carrier declares a synthetic 128 MiB memmap while
/// OVMF loads the image at ~218 MiB, with `reserved_regions` empty).
/// The DM alias of an image page is not optional, though: the
/// cross-space copy destination for kernel-memory endpoints resolves a
/// kernel-stack local through `kernel_phys_to_virt`, whose DM leaf then
/// must exist. A1 forensics (2026-11-21) caught exactly that shape —
/// `dispatch_diagctl` returned DstPageFault for the stack PA
/// `0x0dfffcc8` while the source walk was healthy.
///
/// Priority: lower than memmap / bootstrap tree / boot modules (those are
/// installed first and subtracted out), higher than `reserved_regions`
/// (which subtracts this span in turn). A module blob embedded in the
/// image (the QEMU carriers embed their user ELFs as static blobs) is
/// already installed by source 3 and therefore excluded from the image
/// remainders; `install_boot_dm_range` never sees the same leaf twice.
fn kernel_image_pieces(
    kernel_info: &KernelInfo,
    root: PhysBytes,
    out: &mut [DmRange; MAX_DM_PIECES],
) -> usize {
    let image = kernel_image_range(kernel_info);
    if image.len == 0 {
        return 0;
    }
    subtract_into(image, higher_priority_subs(kernel_info, root), out)
}

/// The surviving remainders of one reserved descriptor: subtract the
/// higher-priority sources and the raw kernel image span, write the pieces
/// into `out`, return the count.
fn reserved_piece_count(
    kernel_info: &KernelInfo,
    root: PhysBytes,
    reserved: DmRange,
    out: &mut [DmRange; MAX_DM_PIECES],
) -> usize {
    let image = kernel_image_range(kernel_info);
    subtract_into(
        reserved,
        higher_priority_subs(kernel_info, root).chain(core::iter::once(image)),
        out,
    )
}

/// Source 4: reserved (occupied) physical regions — the kernel's own
/// runtime footprint plus firmware/bootloader allocations.
///
/// The shim's `build_memmaps` partitions the UEFI memory map into
/// conventional RAM (source 1) and firmware-owned ranges that stay reachable
/// through the direct map (`KernelInfo:: reserved_regions`,
/// `boot-shim/src/uefi_helpers.rs`). Membership of the second table is decided
/// by each descriptor's type and access attributes, not by an address ceiling:
/// loader, boot-services and reclaimable-ACPI data that the firmware marks
/// write-back cacheable are listed, while ranges firmware declares unusable and
/// device apertures are left out of both tables. The kernel image
/// and stack are `EVR/loader`-allocated memory: absent from the
/// conventional memmap, not registered as boot modules (source 3), not the
/// bootstrap tree (source 2) — under sources 1–3 alone their DM aliases
/// were never installed, while the boot identity windows kept
/// instruction/data fetches alive. Any access
/// through `kernel_phys_to_virt` (e.g. interrupt-path copies reading a
/// stack slot) then faulted not-present whenever the UEFI allocator had
/// landed the stack in a gap between installed candidates — the exact
/// `covered_by=NONE` CR2s observed from the crashing rounds
/// (`0x5d96360`/`0x5d92360`).
///
/// Priority-interval difference (coverage-loss gate): a reserved
/// range is laid against the union of the earlier candidates (memmap ∪
/// root/bump ∪ surviving modules ∪ the image span) and only its
/// non-overlapping remainders are installed as their own segments.
/// Earlier candidates keep their crisp ranges; the reserved descriptor no
/// longer vanishes whole the moment it touches one of them, so its
/// unrelated tails stop losing their kernel-DM leaf. The remainders are
/// pairwise disjoint by construction, which is what
/// `install_boot_dm_range`'s `AlreadyMapped` refusal needs. Real-machine
/// proof of the restored tails stays on the real-machine gate chain; the
/// host-side invariant is `test_reserved_regions_candidates_union`.
///
/// A reserved∩reserved overlap would double-install the same slot: the
/// shim emits one entry per descriptor from a single `GetMemoryMap`
/// snapshot, whose descriptors are disjoint by construction, so that shape
/// cannot arise from the partition itself. Should a future producer
/// violate it, the install pass fails closed with `AlreadyMapped` (boot
/// refusal), never silent corruption.
///
/// Kernel DM only: the VM DM intentionally stays on sources 1–5 so PMM
/// resource qualification semantics are unchanged (§6.1 eligibility
/// filtering).

/// Source 1: conventional RAM ranges (the boot shim already type-filtered).
fn memmap_candidates(kernel_info: &KernelInfo) -> impl Iterator<Item = DmRange> + '_ {
    kernel_info
        .report.memmap
        .iter()
        .map(|r| DmRange::new(r.base.0, r.len as u64))
}

/// Source 2: the bootstrap page-table tree — root page + boot bump region.
///
/// Ranges overlapping a memmap candidate are dropped (union semantics:
/// the fallback/test paths allocate the bump region inside conventional
/// RAM, where source 1 already maps every page).
///
/// The root page and the bump region overlap in two shapes:
///
/// - **Root allocated from the bump** (ascending: root is the first bump
///   page): the two source-2 candidates overlap; the bump candidate is
///   front-trimmed past the root so the root leaf installs exactly once.
/// - **Root allocated separately, above the bump** (the UEFI shim's
///   `MaxAddress` allocations descend: `alloc_root_page` runs first and
///   lands at the top of free low memory, the bump below it): the ranges
///   are disjoint, so the FULL bump range needs its own coverage. The trim
///   must be conditional: an unconditional `max(base, root_end)` underflows
///   when the root is above the bump, `end − start` wraps below base, and
///   the candidate becomes a silent zero-iteration no-op — every
///   runtime-allocated page-table page would then fall outside the kernel
///   DM window.
///
/// A root page strictly inside the bump (neither first nor disjoint) would
/// split the bump into two disjoint coverage ranges; no current allocator
/// produces that shape, and the `DmRange` slot pair cannot express it —
/// the middle piece is emitted as `[base, root_base)` and the remainder
/// above the root is skipped with the shape documented here.
fn bootstrap_tree_candidates(kernel_info: &KernelInfo, root: PhysBytes) -> [Option<DmRange>; 2] {
    let in_memmap = |r: &DmRange| {
        memmap_candidates(kernel_info).any(|m| r.base < m.base + m.len && m.base < r.base + r.len)
    };

    let root_range = DmRange::new(root.0, PAGE_SIZE);
    let root_end = root.0 + PAGE_SIZE;
    let bump_range = boot_alloc::boot_alloc_region().and_then(|(base, end)| {
        if root.0 >= base && root.0 < end {
            // Root inside the bump: front-trim past the root page. The trim
            // is guarded (start < end) so an empty remainder stays `None`
            // instead of wrapping into a bogus giant range.
            let start = core::cmp::max(base, root_end);
            (start < end).then(|| DmRange::new(start, end - start))
        } else {
            // Disjoint allocations: the whole bump range needs coverage.
            Some(DmRange::new(base, end - base))
        }
    });

    let mut out = [None, None];
    if !in_memmap(&root_range) {
        out[0] = Some(root_range);
    }
    if let Some(r) = bump_range.filter(|r| !in_memmap(r)) {
        out[1] = Some(r);
    }
    out
}

/// Boot-time validation (§6.1 eligibility filtering, condition 2): the
/// bootstrap tree must be
/// representable in both windows — the boot identity windows include the
/// root/bump pages, and VM self page-table walks read/write the
/// root and PT pages through the VM DM window. Violation refuses boot.
///
/// `IDENTITY_MAP_END` remains the VA ceiling for the boot windows; asserting
/// it here keeps the kernel side independent of shim-side enforcement.
fn validate_bootstrap_tree(root: PhysBytes) {
    let bound = core::cmp::min(IDENTITY_MAP_END, CurrentDirectMap::VM_DIRECT_MAP_SIZE);
    assert!(
        root.0
            .checked_add(PAGE_SIZE)
            .is_some_and(|end| end <= bound),
        "boot DM: bootstrap root {:#x} outside DM-admissible bound {:#x}",
        root.0,
        bound
    );
    if let Some((base, end)) = boot_alloc::boot_alloc_region() {
        assert!(
            end <= bound,
            "boot DM: boot bump region [{base:#x}, {end:#x}) outside DM-admissible bound {bound:#x}"
        );
    }
}

use crate::IDENTITY_MAP_END;

#[cfg(test)]
mod tests {
    use alloc::vec::Vec;

    /// Source-5 pieces for tests (`Vec` is fine on the host).
    fn image_pieces_vec(info: &KernelInfo, root: PhysBytes) -> Vec<DmRange> {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        let n = kernel_image_pieces(info, root, &mut out);
        out[..n].to_vec()
    }

    /// Source-4 remainders for tests.
    fn reserved_pieces_vec(info: &KernelInfo, root: PhysBytes) -> Vec<DmRange> {
        let mut out = [DmRange::new(0, 0); MAX_DM_PIECES];
        let mut v = Vec::new();
        for r in info.report.reserved_regions.iter() {
            let n =
                reserved_piece_count(info, root, DmRange::new(r.base.0, r.len as u64), &mut out);
            v.extend_from_slice(&out[..n]);
        }
        v
    }

    use super::*;

    #[cfg(feature = "mock")]
    fn mock_dm_policy() -> DmPagePolicy<minix_arch::arch::boot_arch::MockBootArch> {
        use minix_arch::arch::boot_arch::MockBootArch;
        use minix_arch::arch::direct_map::DirectMapLayout;
        use minix_arch::paging_ext::detect_boot_page_support;
        let support = detect_boot_page_support::<MockBootArch>().unwrap();
        plan_dm_policy::<MockBootArch>(&support, &DirectMapLayout::from_arch()).unwrap()
    }

    use minix_boot::{BootReport, KernelInfo, MemoryRegion};
    use minix_types::{USER_STACK_TOP, VirBytes};

    /// Mock-mode regression: establishment over a synthetic memmap runs
    /// through the registry-backed MockBootDmInstaller without touching real
    /// tables, and the union drops the bump candidate that sits inside a
    /// memmap range.
    #[test]
    #[cfg(feature = "mock")]
    fn test_union_drops_in_memmap_bump() {
        // Mutates BOOT_ALLOC (process-global) — serialize with the boot-flow
        // tests that read it (`crate::test_sync::lock_boot_globals`).
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::MemoryRegion;

        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0x10_0000),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        // Bump inside the memmap range → dropped by union semantics.
        boot_alloc::init_boot_pt_alloc(0x20_0000, 0x21_0000);
        let cands = bootstrap_tree_candidates(&info, PhysBytes(0x11_0000));
        assert!(cands[0].is_none(), "root inside memmap must be dropped");
        assert!(cands[1].is_none(), "bump inside memmap must be dropped");

        // Bump outside any memmap range → kept as an explicit candidate.
        boot_alloc::init_boot_pt_alloc(0x9000_0000, 0x9000_4000);
        let cands = bootstrap_tree_candidates(&info, PhysBytes(0x9000_0000));
        assert_eq!(cands[0], Some(DmRange::new(0x9000_0000, PAGE_SIZE)));
        assert_eq!(
            cands[1],
            Some(DmRange::new(0x9000_0000 + PAGE_SIZE, 0x3000))
        );
    }

    /// Disjoint shape (UEFI shim): `alloc_root_page` runs first with
    /// `MaxAddress` and lands ABOVE the later-allocated bump region, so the
    /// root page is not inside the bump at all. The full bump range must
    /// survive as a candidate; the trim must be conditional, otherwise
    /// `end − start` wraps and the candidate establishes nothing.
    #[test]
    #[cfg(feature = "mock")]
    fn test_union_keeps_full_bump_when_root_above_bump() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::MemoryRegion;

        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x800_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        // Real test-user-trap numbers: bump [0x0dfaf000, 0x0dfef000) (64
        // pages), root page 0x0e789000 — above the bump end, outside the
        // 128 MiB memmap.
        boot_alloc::init_boot_pt_alloc(0x0dfa_f000, 0x0dfe_f000);
        let cands = bootstrap_tree_candidates(&info, PhysBytes(0x0e78_9000));
        assert_eq!(cands[0], Some(DmRange::new(0x0e78_9000, PAGE_SIZE)));
        assert_eq!(
            cands[1],
            Some(DmRange::new(0x0dfa_f000, 0x0dfe_f000 - 0x0dfa_f000)),
            "disjoint bump must be covered in full, not trimmed/underflowed"
        );
    }

    // ── Boot-flow integration: arch_boot_impl Step 4 establishes DM coverage ──

    /// Boot module blobs are LOADER_DATA (absent from the
    /// conventional-only memmap) yet the VM reads them through the VM DM
    /// window (`exec_bootproc` "no copy needed, unlike C"). They must
    /// surface as explicit candidates; a module overlapping an earlier
    /// candidate is dropped (union semantics, no double install).
    #[test]
    #[cfg(feature = "mock")]
    fn test_boot_module_candidates_union() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::{BootModule, MemoryRegion};

        let mk = |modules: &'static [BootModule]| KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: modules,
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        // Real-world shape (blob at PA 0x1de0e000, above the 16 MiB
        // memmap) plus a hypothetical in-memmap module (dropped).
        static MODS: &[BootModule] = &[
            BootModule {
                name: "rs",
                start: PhysBytes(0x1de0_e000),
                len: 0x42_000,
            },
            BootModule {
                name: "overlap",
                start: PhysBytes(0x80_0000),
                len: 0x1000,
            },
        ];
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000); // bump inside memmap → dropped by source 2 too
        let cands: alloc::vec::Vec<DmRange> =
            boot_module_candidates(&mk(MODS), PhysBytes(0x1000)).collect();
        assert_eq!(
            cands,
            alloc::vec![DmRange::new(0x1de0_e000, 0x42_000)],
            "out-of-memmap module kept, overlapping module dropped"
        );
    }

    /// `kernel_dm_pa_end` returns the page-rounded highest end of
    /// the same candidate union `establish_boot_dm` installs into the
    /// kernel window — here the out-of-memmap module blob (0x1de0e000 +
    /// 0x42000).
    #[test]
    #[cfg(feature = "mock")]
    fn test_kernel_dm_pa_end_covers_all_sources() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::{BootModule, MemoryRegion};

        static MODS: &[BootModule] = &[BootModule {
            name: "rs",
            start: PhysBytes(0x1de0_e000),
            len: 0x42_000,
        }];
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: MODS,
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000); // inside memmap → dropped
        assert_eq!(
            kernel_dm_pa_end(&info, PhysBytes(0x1000)),
            0x1de5_0000,
            "module end 0x1de0e000+0x42000=0x1de50000 is the highest candidate"
        );
    }

    /// Source 5: the kernel image span is DM-covered even when the
    /// KernelInfo tables do not describe it — the synthetic QEMU carriers
    /// declare a 128 MiB memmap while OVMF loads the image above it and
    /// `reserved_regions` is empty. This is the A1 `dispatch_diagctl`
    /// shape: the kernel-stack local at image offset 0x5ffcc8 resolved to
    /// PA 0x0dfffcc8 and the destination guard found no DM leaf.
    /// An embedded module blob (the carriers embed their user ELFs as
    /// static blobs inside the image) keeps its source-3 leaf and is
    /// subtracted from the image remainders.
    #[test]
    #[cfg(feature = "mock")]
    fn test_kernel_image_candidates_fill_dm_gap() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::{BootModule, MemoryRegion};

        static MODS: &[BootModule] = &[BootModule {
            name: "tx",
            start: PhysBytes(0x0db0_0000),
            len: 0x42_000,
        }];
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x800_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x0da0_0000),
                kern_size: 0x00c0_0000,
                boot_modules: MODS,
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000); // inside memmap → dropped
        let cands = image_pieces_vec(&info, PhysBytes(0x1000));
        assert_eq!(
            cands,
            alloc::vec![
                DmRange::new(0x0da0_0000, 0x10_0000),
                DmRange::new(0x0db4_2000, 0x0e60_0000 - 0x0db4_2000),
            ],
            "image minus the embedded module blob"
        );
        const STACK_PA: u64 = 0x0dff_fcc8;
        assert!(
            cands
                .iter()
                .any(|r| STACK_PA >= r.base && STACK_PA < r.base + r.len),
            "the A1 destination PA must fall inside an image candidate"
        );
        assert_eq!(
            kernel_dm_pa_end(&info, PhysBytes(0x1000)),
            0x0e60_0000,
            "kernel_dm_pa_end must follow source 5 above the declared memmap"
        );

        // A reserved descriptor containing the image (the production UEFI
        // loader-data shape) must not re-install the image leaves.
        let its = KernelInfo {
            report: BootReport {
                reserved_regions: &[minix_boot::MemoryRegion {
                    base: PhysBytes(0x0d80_0000),
                    len: 0x1000_0000,
                }],
                ..info.report
            },
            authority: info.authority,
        };
        let reserved = reserved_pieces_vec(&its, PhysBytes(0x1000));
        assert_eq!(
            reserved,
            alloc::vec![
                DmRange::new(0x0d80_0000, 0x20_0000),
                DmRange::new(0x0e60_0000, 0x0f20_0000),
            ],
            "reserved keeps only its non-image remainders"
        );
    }

    /// Reserved regions (source 4) fill the kernel-DM gap that the
    /// three-source union left open — the shape behind the crash rounds
    /// (stack PAs in `[bump end, next conventional block)`). A reserved
    /// range outside every earlier candidate is kept; ranges overlapping
    /// the memmap or a surviving module are dropped whole (union
    /// semantics, `AlreadyMapped` refusal guard).
    #[test]
    #[cfg(feature = "mock")]
    fn test_reserved_regions_candidates_union() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_boot::{BootModule, MemoryRegion};

        static MODS: &[BootModule] = &[BootModule {
            name: "rs",
            start: PhysBytes(0x1de0_e000),
            len: 0x42_000,
        }];
        static RESERVED: &[MemoryRegion] = &[
            // crash-gap shape: above the memmap, outside every
            // other source — must be kept.
            MemoryRegion {
                base: PhysBytes(0x1f00_0000),
                len: 0x4000,
            },
            // inside the conventional memmap — dropped.
            MemoryRegion {
                base: PhysBytes(0x80_0000),
                len: 0x1000,
            },
            // partially overlapping the module blob — dropped whole.
            MemoryRegion {
                base: PhysBytes(0x1de4_d000),
                len: 0x4000,
            },
        ];
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: MODS,
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: RESERVED,
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000); // inside memmap → source 2 drops
        let cands = reserved_pieces_vec(&info, PhysBytes(0x1000));
        // Coverage-loss gate semantics: the memmap-contained range
        // vanishes entirely (union), the module-overlapping range survives
        // as its NON-OVERLAPPING TAIL ([0x1de5_0000, 0x1de5_1000) — the
        // part the module candidate does not already cover), and the gap
        // range is kept verbatim.
        assert_eq!(
            cands,
            alloc::vec![
                DmRange::new(0x1f00_0000, 0x4000),
                DmRange::new(0x1de5_0000, 0x1000),
            ],
            "gap kept; memmap-contained vanishes; module-overlap keeps its tail"
        );
    }

    /// Leaf-set proof: establishing the kernel window over the
    /// source-4 candidates installs the gap range's DM alias as a leaf and
    /// double-installs nothing (no `AlreadyMapped`); the dropped overlap
    /// range gains no separate leaf (its surviving coverage comes from the
    /// module candidate itself).
    #[test]
    #[cfg(feature = "mock")]
    fn test_reserved_kernel_dm_installs_gap_leaf() {
        // `lock_boot_globals` clears the MockBootDmInstaller registry on
        // acquisition (process-global leaf set shared by boot-flow tests).
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_arch::CurrentDirectMap;
        use minix_boot::MemoryRegion;

        static RESERVED: &[MemoryRegion] = &[
            MemoryRegion {
                base: PhysBytes(0x1f00_0000),
                len: 0x4000,
            },
            MemoryRegion {
                base: PhysBytes(0x80_0000),
                len: 0x1000,
            },
        ];
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: RESERVED,
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000);
        let root = PhysBytes(0x1000);
        let policy = mock_dm_policy();
        let window = policy.kernel_window();
        for r in reserved_pieces_vec(&info, root) {
            preflight_boot_dm_range(r, window, &policy)
                .expect("mock kernel window reserved coverage preflight");
            // SAFETY: host test mock records leaves; no page tables are touched.
            unsafe { install_prevalidated_boot_dm_range(root, r, window, &policy) }
                .expect("mock kernel window reserved coverage");
        }
        let leaves = minix_arch::arch::boot_dm::mock::mock_dm_leaves();
        let base = CurrentDirectMap::KERNEL_DIRECT_MAP_BASE;
        assert!(
            leaves.contains_key(&(base + 0x1f00_0000)),
            "gap reserved range must install its kernel-DM alias leaf"
        );
        assert!(
            !leaves.contains_key(&(base + 0x80_0000)),
            "memmap-overlapping reserved range must be dropped (no double install)"
        );
    }

    /// End-to-end guard on `establish_boot_dm` itself for
    /// the two load-bearing source-4 semantics the candidate-level tests
    /// cannot see — reserved ranges stay out of the **VM** DM (PMM resource
    /// qualification keeps its memmap-based meaning), and `kernel_dm_pa_end`
    /// follows source 4 (it derives `kern_dm_pages`, so VM `map_kernel` must
    /// cover exactly the leaf set the kernel window installed). Moving the
    /// source-4 loop into the VM window, or dropping it from
    /// `kernel_dm_pa_end`, fails this test; neither was caught before.
    /// Also pins the source-2 overlap drop (reserved covering a live bump
    /// candidate), the branch real machines hit most often.
    #[test]
    #[cfg(feature = "mock")]
    fn test_establish_boot_dm_reserved_is_kernel_window_only() {
        let _boot = crate::test_sync::lock_boot_globals();
        use minix_arch::CurrentDirectMap;
        use minix_boot::MemoryRegion;

        static RESERVED: &[MemoryRegion] = &[
            // crash-gap shape: no other source covers it.
            MemoryRegion {
                base: PhysBytes(0x1f00_0000),
                len: 0x4000,
            },
            // spans the bump region below, which source 2 installs → drop.
            MemoryRegion {
                base: PhysBytes(0x200_0000),
                len: 0x10_0000,
            },
        ];
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0),
                    len: 0x100_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: RESERVED,
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        // Bump entirely above the memmap → a live source-2 candidate, so the
        // second reserved range overlaps it and must be dropped.
        boot_alloc::init_boot_pt_alloc(0x200_0000, 0x210_0000);
        let root = PhysBytes(0x1_0000); // inside the memmap → source-2 root drops

        let policy = mock_dm_policy();
        // SAFETY: host test mock records leaves; no page tables are touched.
        unsafe {
            establish_boot_dm::<minix_arch::arch::boot_arch::MockBootArch>(&info, root, &policy)
        }
        .expect("mock establish_boot_dm");

        let leaves = minix_arch::arch::boot_dm::mock::mock_dm_leaves();
        assert!(
            leaves.contains_key(&(CurrentDirectMap::KERNEL_DIRECT_MAP_BASE + 0x1f00_0000)),
            "reserved gap range must be installed in the kernel window"
        );
        assert!(
            !leaves.contains_key(&(CurrentDirectMap::VM_DIRECT_MAP_BASE + 0x1f00_0000)),
            "source 4 must stay out of the VM window — non-conventional memory \
             has to remain unrepresentable to VM PMM qualification"
        );
        assert!(
            kernel_dm_pa_end(&info, root) >= 0x1f00_0000 + 0x4000,
            "kernel_dm_pa_end must follow source 4 so the handoff's kern_dm_pages \
             covers the installed kernel-window leaf set"
        );
        let cands = reserved_pieces_vec(&info, root);
        assert_eq!(
            cands,
            alloc::vec![DmRange::new(0x1f00_0000, 0x4000)],
            "reserved range overlapping the live bump candidate must drop"
        );
    }

    /// Boot-shim contract simulation: the bump region must sit inside the
    /// DM-admissible bound `min(IDENTITY_MAP_END, VM window)`; the aarch64
    /// memmap base (0x4000_0000) is at/above the 1 GiB mock VM window, so
    /// the kernel fallback would be non-admissible and the shim must
    /// pre-register an in-bound region (Phase 2.5).
    fn boot_dm_test_preconditions() {
        boot_alloc::init_boot_pt_alloc(0x2000, 0x100_0000);
    }

    #[test]
    #[cfg(feature = "mock")]
    fn test_boot_dm_x86_64_style_params() {
        let _boot = crate::test_sync::lock_boot_globals();
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0x100000),
                    len: 0x1000000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x200_000),
                kern_size: 0x200000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        let info_ref = crate::arch_boot_impl::<minix_arch::arch::boot_arch::MockBootArch>(
            &info,
            PhysBytes(0x1000),
        );
        assert_eq!(
            info_ref.report.kern_virt_base.0, info.report.kern_virt_base.0,
            "returned KernelInfo should match input"
        );
    }

    #[test]
    #[cfg(feature = "mock")]
    fn test_boot_dm_aarch64_style_params() {
        let _boot = crate::test_sync::lock_boot_globals();
        boot_dm_test_preconditions();
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0x4000_0000),
                    len: 0x800_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0000_0000),
                kern_phys_base: PhysBytes(0x4020_0000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        let info_ref = crate::arch_boot_impl::<minix_arch::arch::boot_arch::MockBootArch>(
            &info,
            PhysBytes(0x1000),
        );
        assert_eq!(info_ref.report.kern_phys_base.0, 0x4020_0000);
    }

    #[test]
    #[cfg(feature = "mock")]
    fn test_boot_dm_riscv64_style_params() {
        let _boot = crate::test_sync::lock_boot_globals();
        boot_dm_test_preconditions();
        let info = KernelInfo {
            report: BootReport {
                memmap: &[MemoryRegion {
                    base: PhysBytes(0x8000_0000),
                    len: 0x800_0000,
                }],
                kern_virt_base: VirBytes(0xFFFF_8000_0800_0000),
                kern_phys_base: PhysBytes(0x8000_0000),
                kern_size: 0x200_000,
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                reserved_regions: &[],
                source_records: &[],
            },
            authority: minix_boot::RamAuthority::UEFI,
        };
        let info_ref = crate::arch_boot_impl::<minix_arch::arch::boot_arch::MockBootArch>(
            &info,
            PhysBytes(0x1000),
        );
        assert_eq!(info_ref.report.kern_phys_base.0, 0x8000_0000);
    }
}
