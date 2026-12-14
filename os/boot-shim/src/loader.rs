//! Firmware-agnostic kernel/module loading.
//!
//! Both UEFI and OpenSBI+U-Boot paths need to do exactly the same thing
//! once "file bytes" are available:
//!   1. Read kernel.elf bytes.
//!   2. Parse PT_LOAD via `minix_elf`.
//!   3. Copy each segment to its physical address and zero-fill BSS.
//!   4. Read each module's bytes.
//!   5. Place module bytes in physical memory and record `BootModule`.
//!
//! What differs is **only** how raw file bytes are obtained:
//! - UEFI uses the `SimpleFileSystem` protocol on the ESP.
//! - U-Boot pre-loads files into RAM with `fatload`; the shim builds its own
//!   `BootFileTable` (in `.bss`, from the shared layout constants) describing
//!   where each file lives.
//!
//! We capture that difference in the [`FileLoader`] trait, and then write
//! the loading logic **once**, generically over `L: FileLoader`. Both
//! firmware paths invoke the exact same code path; only the loader value
//! differs.

use alloc::string::String;
use alloc::vec::Vec;
use minix_boot::BootModule;
use minix_types::{PhysBytes, VirBytes};

/// Path to the kernel ELF (same convention for UEFI ESP and U-Boot FAT).
///
/// Uses forward slashes as the canonical format. The `UefiFileLoader`
/// converts to backslashes before passing to UEFI's `SimpleFileSystem`.
pub const KERNEL_PATH: &str = "/EFI/minix/kernel.elf";

/// Platform DTB descriptor blob (optional): when present on the ESP it takes
/// part in the memmap out-of-bounds gate and in source printing; when absent
/// the behavior is unchanged. On the build side it is injected by
/// `xtask image` (once that side is free to do so) or by a test-script
/// mcopy, and originates from
/// `qemu-system-aarch64 -machine virt,dumpdtb=`.
pub const DUMPDTB_PATH: &str = "/dumpdtb.dtb";

/// Directory containing boot modules (same convention for both paths).
pub const MODULES_DIR: &str = "/EFI/minix/modules";

/// Boot modules to load, **in the order the kernel consumes them**.
///
/// The kernel reads these modules positionally: the `i`-th entry here becomes
/// the `i`-th [`BootModule`] in `kernel_info.boot_modules`, which the kernel
/// maps to process slot `BOOT_MODULE_PROC_NRS[i]` while building the process
/// table (see `BOOT_MODULE_PROC_NRS` in `os/kernel/src/proc.rs`). The kernel
/// also asserts at boot that the number of modules equals `NR_BOOT_MODULES`
/// (12) (see the `expected {} boot modules` assert there). So **both the
/// order and the count of
/// this list are load-bearing** — they are not free to reorder, and a missing
/// entry is a boot-time failure, not a cosmetic gap.
///
/// The authoritative source is the C kernel boot image table
/// `minix3/minix/kernel/table.c` (`struct boot_image image[]`). Its
/// user-space section, in order, is: `ds, rs, pm, sched, vfs, memory, tty,
/// mib, vm, pfs, mfs, init`. This list reproduces exactly that order. Note
/// that a module's process number is **not** its position — `BOOT_MODULE_PROC_NRS`
/// maps position to the fixed `com.h` number (e.g. `ds` is position 0 but
/// process number 6).
///
/// Each name doubles as the file the boot-shim reads under [`MODULES_DIR`] and
/// as the `p_name` the booted process carries, so the image-packaging step
/// must install a file with this exact name.
/// The shared canonical list lives in `minix-boot` so the kernel's strict
/// gate can compare `BootModule.name` against the same positions without
/// depending on boot-shim. The array's type pins the count at
/// compile time, so a count change fails both sides.
pub use minix_boot::MODULE_NAMES;

/// Result of computing the kernel's load layout from its ELF header.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct KernelLoadResult {
    /// Lowest physical address across all PT_LOAD segments.
    pub kern_phys_base: PhysBytes,
    /// Lowest virtual address across all PT_LOAD segments.
    pub kern_virt_base: VirBytes,
    /// Total span from lowest paddr to highest `paddr + memsz`.
    pub kern_size: u64,
    /// Kernel entry point (`e_entry` from ELF header).
    pub entry_point: u64,
}

/// Bytes of one boot file, as either a borrow of loader-owned storage or an
/// owned read buffer.
///
/// The explicit enum states ownership: the loader says which side owns
/// the bytes instead of forcing every read to copy into a `Vec`. The U-Boot
/// leg already holds the file in RAM (U-Boot `fatload`ed it), so it returns
/// [`FileBytes::Borrowed`]; the UEFI leg must read through the firmware
/// protocol and returns [`FileBytes::Owned`]. While a `Borrowed` value is
/// alive the loader's backing storage must not be overwritten (the UEFI flow
/// never borrows; the U-Boot table is written before the shim runs and is not
/// modified afterwards).
///
/// Not `Cow<'a, [u8]>`: the shapes are isomorphic, but `Cow` exposes
/// `to_mut`/`make_mut`/`From`, which let a call site silently turn the
/// U-Boot borrowed leg into a heap copy. This enum has no mutation API, so
/// each leg's ownership contract stays visible where the bytes are read.
pub enum FileBytes<'a> {
    /// Bytes owned by the loader / firmware staging area.
    Borrowed(&'a [u8]),
    /// Bytes read into a fresh buffer by the loader.
    Owned(Vec<u8>),
}

impl<'a> FileBytes<'a> {
    /// The bytes, regardless of ownership.
    pub fn as_slice(&self) -> &[u8] {
        match self {
            Self::Borrowed(bytes) => bytes,
            Self::Owned(bytes) => bytes,
        }
    }

    /// Take an owned buffer, copying only when the bytes are borrowed.
    pub fn into_owned(self) -> Vec<u8> {
        match self {
            Self::Owned(bytes) => bytes,
            Self::Borrowed(bytes) => bytes.to_vec(),
        }
    }
}

/// Firmware-agnostic file access.
///
/// Implementations:
/// - `UefiFileLoader` — calls `SimpleFileSystem::read()` via the `uefi` crate.
/// - `UbootFileLoader` — looks up pre-loaded files in a `BootFileTable`
///   placed in physical memory by U-Boot's `fatload` commands.
///
/// Both implementations return [`FileBytes`] so the caller (the shared loader
/// code) can process the bytes without caring about ownership or the data
/// source; only the firmware-specific leg decides whether a copy is needed.
///
/// `read` returns `None` when the file is absent (non-fatal for optional
/// modules) or unreadable. Callers use `read_required` to make absence
/// fatal (e.g. for the kernel itself).
///
/// @semantic Abstract source of boot file bytes so one loader serves UEFI and U-Boot paths.
/// @c-anchor [ARCH: no C equivalent; Minix3 C boot path does not use this loader abstraction]
/// @owner Implemented by firmware-specific loader; borrowed by shared boot-shim loading routine.
/// @failure `read` returns `None` on missing/unreadable file; `read_required` panics.
/// @test `os/boot-shim` loader tests (module/file-loader paths) and boot-shim integration use
pub trait FileLoader {
    /// Read a file by path. Returns `None` if the file does not exist or
    /// cannot be read.
    fn read<'a>(&'a self, path: &str) -> Option<FileBytes<'a>>;

    /// Read a file that must exist. Default panics with a useful message.
    fn read_required<'a>(&'a self, path: &str) -> FileBytes<'a> {
        match self.read(path) {
            Some(d) => d,
            None => panic!("boot-shim: required file not found: {}", path),
        }
    }
}

/// Strategy for placing loaded module bytes in physical memory.
///
/// UEFI uses `boot::allocate_pages(LOADER_DATA)`; U-Boot has no dynamic
/// allocator at this point, so the OpenSBI path uses a small bump allocator
/// over a region carved from DRAM. We hide that behind a function pointer
/// to keep the shared loading logic single-source.
///
/// The allocator must return a page-aligned physical address that points
/// to `num_pages` contiguous, writable pages reserved for module data.
pub type PageAllocator = fn(num_pages: usize) -> Option<u64>;

/// Parsed kernel ELF: the segment table, the original bytes, and the layout
/// computed from them.
///
/// The bytes and segments travel together so a caller cannot compute a
/// layout from one image and then copy segments out of another. Loading is a
/// separate step behind [`KernelImage::validate`]: only a
/// [`ValidatedKernelImage`] is accepted by the physical-address loader.
pub struct KernelImage<'a> {
    elf_data: &'a [u8],
    segments: Vec<minix_elf::LoadSegment>,
    layout: KernelLoadResult,
}

impl<'a> KernelImage<'a> {
    /// The computed layout (bases, span, entry point).
    pub fn layout(&self) -> KernelLoadResult {
        self.layout
    }

    /// Check the destination-side invariants that do not depend on the
    /// destination memory's contents: no two PT_LOAD destinations overlap,
    /// and no destination span covers any segment's file bytes.
    ///
    /// On success the returned value is the only ticket accepted by
    /// [`load_segments_into_phys_memory`].
    pub fn validate(self) -> Result<ValidatedKernelImage<'a>, minix_elf::ElfError> {
        if first_overlapping_pair(&self.segments).is_some() {
            return Err(minix_elf::ElfError::InvalidSegment);
        }
        // The ELF bytes live in one heap allocation; under the boot
        // identity map the pointer value is physical. Any segment's
        // destination span (including its BSS zero-fill) must stay clear of
        // *every* segment's file bytes, not just its own: a cross-segment
        // overlap silently corrupts the source mid-load.
        let src_base = self.elf_data.as_ptr() as u64;
        if let Some((src_idx, dst_idx)) = first_source_destination_overlap(src_base, &self.segments)
        {
            panic!(
                "boot-shim: kernel ELF segment {src_idx} source overlaps segment {dst_idx} destination LMA"
            );
        }
        Ok(ValidatedKernelImage(self))
    }
}

/// A [`KernelImage`] whose destination invariants have been checked.
///
/// The inner value is private: [`KernelImage::validate`] is the only
/// constructor, so handing this type to the loader is evidence that the
/// overlap gates ran.
pub struct ValidatedKernelImage<'a>(KernelImage<'a>);

impl ValidatedKernelImage<'_> {
    /// The computed layout (bases, span, entry point).
    pub fn layout(&self) -> KernelLoadResult {
        self.0.layout
    }
}

/// Parse an ELF image and compute kernel base addresses and size.
///
/// Pure function — does not touch memory. Used by both firmware paths
/// and by unit tests. The returned value owns the parsed segment table and
/// borrows the image bytes; call [`KernelImage::validate`] before loading.
pub fn compute_kernel_layout(elf_data: &[u8]) -> Result<KernelImage<'_>, minix_elf::ElfError> {
    let iter = minix_elf::segment_iter(elf_data)?;
    let entry_point = iter.ehdr().e_entry;

    let mut kern_phys_base = u64::MAX;
    let mut kern_virt_base = u64::MAX;
    let mut kern_end_phys = 0u64;
    let mut found_load = false;
    let mut segments = Vec::new();

    for seg_result in iter {
        // A malformed program header (truncated segment, unreadable phdr,
        // filesz > memsz) means the image cannot be trusted for a boot
        // layout: the load fails with the precise error instead of
        // producing a smaller-but-bootable layout. The
        // filesz > memsz overwrite guard lives inside the iterator, so
        // every consumer gets it without a per-caller check.
        let seg = seg_result?;
        found_load = true;
        let seg_end = seg
            .paddr
            .checked_add(seg.memsz)
            .ok_or(minix_elf::ElfError::InvalidSegment)?;
        kern_phys_base = kern_phys_base.min(seg.paddr);
        kern_virt_base = kern_virt_base.min(seg.vaddr);
        kern_end_phys = kern_end_phys.max(seg_end);
        segments.push(seg);
    }

    if !found_load {
        return Err(minix_elf::ElfError::NoLoadSegments);
    }

    let kern_size = kern_end_phys
        .checked_sub(kern_phys_base)
        .ok_or(minix_elf::ElfError::InvalidSegment)?;

    Ok(KernelImage {
        elf_data,
        segments,
        layout: KernelLoadResult {
            kern_phys_base: PhysBytes(kern_phys_base),
            kern_virt_base: VirBytes(kern_virt_base),
            kern_size,
            entry_point,
        },
    })
}

/// File offset one past the last PT_LOAD's file bytes — the runtime file
/// length of an ELF image (kernel or module).
///
/// The ELF trim lives here, the only layer of module loading
/// that legitimately needs ELF semantics. `None` = not an ELF, no PT_LOAD,
/// a malformed program header, or an all-zero file end —
/// the caller keeps the full length: a non-ELF payload must not be
/// shortened by an ELF rule, and a malformed image is the runtime parser's
/// to reject.
fn elf_file_end(data: &[u8]) -> Option<usize> {
    let iter = minix_elf::segment_iter(data).ok()?;
    let mut end = 0usize;
    for seg in iter {
        let seg = seg.ok()?;
        // `Ok` items are iterator-validated (offset+filesz fits inside the
        // image), but `checked_add` keeps this helper honest on its own.
        end = end.max((seg.offset as usize).checked_add(seg.filesz as usize)?);
    }
    if end == 0 {
        return None;
    }
    Some(end.min(data.len()))
}

/// Load PT_LOAD segments from an ELF image into a destination buffer.
///
/// Test-only: production code uses [`load_segments_into_phys_memory`] to
/// write directly to physical addresses. Kept compiled only for tests so a
/// production API cannot silently grow a buffer-copy path that the real
/// loader never uses.
///
/// Follows C's `libexec_load_elf`
/// (`minix3/minix/lib/libexec/exec_elf.c`) two-loop shape —
///
/// 1. **Sanity-check loop** (C: "sanity check binary before wiping out
///    the target process"): every segment is collected and
///    checked against the buffer *before any byte is written*. A malformed
///    program header (an `Err` item) or a segment whose destination
///    extent does not fit in `[0, buf.len())` fails the whole load with
///    the precise error — nothing is half-loaded.
/// 2. **Load loop** (C: `clearproc` + per-segment copy/clear): copy file
///    bytes, zero-fill `[filesz, memsz)`, count.
///
/// Returns the number of segments loaded. Shared with the physical-memory
/// loader: segment-shape validation (the iterator), destination/source span
/// derivation (`segment_spans`, including checked arithmetic), BSS
/// zero-fill. Not shared: the physical-address overlap gates and the
/// pointer-width copy (this loader writes a caller-owned buffer at a
/// caller-chosen base; segments below `buf_base_paddr` are skipped as a
/// fixture error).
#[cfg(test)]
pub fn load_segments_into_buffer(
    elf_data: &[u8],
    buf: &mut [u8],
    buf_base_paddr: u64,
) -> Result<usize, minix_elf::ElfError> {
    // ── Sanity-check loop: validate everything before wiping any byte. ──
    let mut segs = alloc::vec::Vec::new();
    for seg_result in minix_elf::segment_iter(elf_data)? {
        let seg = seg_result?;
        let spans = segment_spans(&seg)?;
        // A segment below the buffer base is a fixture error, silently
        // skipped rather than relocated to offset 0.
        let Some(dst_off) = spans.dst_start.checked_sub(buf_base_paddr) else {
            continue;
        };
        let dst_off = usize::try_from(dst_off)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let file_end = usize::try_from(spans.file_end - buf_base_paddr)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let mem_end = usize::try_from(spans.mem_end - buf_base_paddr)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        if mem_end > buf.len() {
            return Err(minix_elf::ElfError::TargetBufferTooSmall {
                needed_end: mem_end,
                buf_len: buf.len(),
            });
        }
        segs.push((spans, dst_off, file_end, mem_end));
    }

    // ── Load loop: the buffer is proven to hold every segment. ──
    let mut count = 0;
    for (spans, dst_off, file_end, mem_end) in segs {
        let src = &elf_data[spans.src_start..spans.src_end];
        buf[dst_off..file_end].copy_from_slice(src);

        if mem_end > file_end {
            buf[file_end..mem_end].fill(0);
        }

        count += 1;
    }
    Ok(count)
}

/// Destination and source spans for one PT_LOAD segment.
///
/// Shared by both loaders so "where the file bytes go, where the BSS starts,
/// how far the destination reaches" has a single checked derivation. The
/// ELF iterator already rejects `filesz > memsz`; this helper additionally
/// rejects arithmetic overflow instead of letting the copies wrap.
struct SegmentSpans {
    /// Absolute destination start (the segment's physical address).
    dst_start: u64,
    /// First byte after the copied file bytes.
    file_end: u64,
    /// First byte after the whole in-memory extent (copy + BSS).
    mem_end: u64,
    /// Source range inside the ELF image.
    src_start: usize,
    src_end: usize,
}

fn segment_spans(seg: &minix_elf::LoadSegment) -> Result<SegmentSpans, minix_elf::ElfError> {
    // `segment_iter` already rejects `filesz > memsz`, so `paddr + filesz`
    // can only overflow when `paddr + memsz` overflows too. The single
    // checked endpoint below covers both; a separate `file_end` check and
    // a `mem_end < file_end` ordering check would be unreachable duplicates
    // (mutating either leaves behaviour unchanged).
    let file_end = seg.paddr.wrapping_add(seg.filesz);
    let mem_end = seg
        .paddr
        .checked_add(seg.memsz)
        .ok_or(minix_elf::ElfError::InvalidSegment)?;
    let src_start = usize::try_from(seg.offset).map_err(|_| minix_elf::ElfError::InvalidSegment)?;
    let src_len = usize::try_from(seg.filesz).map_err(|_| minix_elf::ElfError::InvalidSegment)?;
    let src_end = src_start
        .checked_add(src_len)
        .ok_or(minix_elf::ElfError::InvalidSegment)?;
    Ok(SegmentSpans {
        dst_start: seg.paddr,
        file_end,
        mem_end,
        src_start,
        src_end,
    })
}

/// Copy each PT_LOAD segment to its physical address and zero-fill BSS.
///
/// # Safety
///
/// Caller must ensure that the physical addresses described by the ELF
/// (`seg.paddr` .. `seg.paddr + seg.memsz`) are mapped, writable, and
/// do not overlap with the boot-shim itself or any firmware structures
/// still in use. In our boot paths firmware identity-maps physical RAM
/// during boot, and the kernel linker script guarantees non-overlapping
/// LMA placement.
///
/// Segment-shape validation is built into the iterator: it
/// self-checks `filesz > memsz` (`FileszExceedsMemsz`), phdr-table
/// arithmetic (`PhdrOutOfBounds`) and file bytes past the image end
/// (`SegmentOutOfBounds`), and every consumer — this function included —
/// surfaces those as `Err` before any write. The caller's remaining
/// obligation is the physical one below, not segment-shape validation.
///
/// Overlap detection runs one step earlier: [`KernelImage::validate`]
/// rejects PT_LOAD segments that overlap in physical memory and panics when
/// any segment's file-byte range overlaps any segment's destination span
/// (the copy/BSS zero-fill would otherwise corrupt the source buffer
/// mid-load). This function accepts only a [`ValidatedKernelImage`], so the
/// type itself is the evidence that those gates ran; without them a buggy or
/// maliciously crafted ELF would silently overwrite earlier segments or the
/// heap buffer it is read from.
pub unsafe fn load_segments_into_phys_memory(
    image: &ValidatedKernelImage<'_>,
) -> Result<(), minix_elf::ElfError> {
    for seg in &image.0.segments {
        let spans = segment_spans(seg)?;
        let file_len = usize::try_from(spans.file_end - spans.dst_start)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let bss_len = usize::try_from(spans.mem_end - spans.file_end)
            .map_err(|_| minix_elf::ElfError::InvalidSegment)?;
        let dest = spans.dst_start as *mut u8;
        let src = &image.0.elf_data[spans.src_start..spans.src_end];
        unsafe {
            dest.copy_from_nonoverlapping(src.as_ptr(), file_len);
            if bss_len > 0 {
                let bss_start = dest.add(file_len);
                core::ptr::write_bytes(bss_start, 0, bss_len);
            }
        }
    }
    Ok(())
}

/// Pure helper: detect the first (source segment, destination segment) pair
/// whose ranges overlap: source = `elf_base + offset..+ filesz`, destination
/// = `paddr..+ memsz` (the copy plus the BSS zero-fill).
fn first_source_destination_overlap(
    elf_base: u64,
    segments: &[minix_elf::LoadSegment],
) -> Option<(usize, usize)> {
    for (dst_idx, dst) in segments.iter().enumerate() {
        if dst.memsz == 0 {
            continue;
        }
        let d_lo = dst.paddr;
        let d_hi = dst.paddr.saturating_add(dst.memsz);
        for (src_idx, src) in segments.iter().enumerate() {
            if src.filesz == 0 {
                continue;
            }
            let s_lo = elf_base.saturating_add(src.offset);
            let s_hi = s_lo.saturating_add(src.filesz);
            if s_lo < d_hi && d_lo < s_hi {
                return Some((src_idx, dst_idx));
            }
        }
    }
    None
}

/// Pure helper: detect the first pair of PT_LOAD segments whose physical
/// memory ranges overlap. Returns `Some((a, b))` on the first collision,
/// or `None` if all segments are disjoint. Exposed for unit testing.
fn first_overlapping_pair(segments: &[minix_elf::LoadSegment]) -> Option<(usize, usize)> {
    for (i, a) in segments.iter().enumerate() {
        if a.memsz == 0 {
            continue;
        }
        let a_end = a.paddr.saturating_add(a.memsz);
        for (j, b) in segments.iter().enumerate().skip(i + 1) {
            if b.memsz == 0 {
                continue;
            }
            let b_end = b.paddr.saturating_add(b.memsz);
            // Two half-open ranges [a.paddr, a_end) and [b.paddr, b_end)
            // overlap iff a.paddr < b_end && b.paddr < a_end.
            if a.paddr < b_end && b.paddr < a_end {
                return Some((i, j));
            }
        }
    }
    None
}

/// Load the kernel ELF with a pre-copy layout gate.
///
/// The gate runs after the ELF program headers are parsed and **before the
/// first segment byte is written**. A leg whose destination memory has fixed
/// partitions (the U-Boot shim's bump pool) uses it to refuse a kernel LMA
/// span that overlaps those partitions: a post-copy check would be too late,
/// because the copy has already overwritten the pool.
///
/// # Safety
///
/// The caller must guarantee that the destination physical addresses
/// described by the ELF are mapped, writable, and do not overlap the
/// boot-shim itself or firmware structures still in use. Both firmware
/// legs meet this during boot (identity-mapped RAM, linker-script LMAs).
pub unsafe fn load_kernel_with_loader_gated<L: FileLoader, G: FnOnce(&KernelLoadResult)>(
    loader: &L,
    layout_gate: G,
) -> Result<KernelLoadResult, minix_elf::ElfError> {
    let elf_data = loader.read_required(KERNEL_PATH);
    let image = compute_kernel_layout(elf_data.as_slice())?;
    // The jump target is `kern_virt_base` (the lowest PT_LOAD VMA), not
    // `entry_point`; cross-check the ELF header here so a link-script or
    // section-order change fails loudly instead of jumping into the wrong
    // address after the page-table switch. `check-layout.sh` also guards
    // this, but the loader is the last place that sees `e_entry`.
    assert_eq!(
        image.layout().entry_point, image.layout().kern_virt_base.0,
        "boot-shim: ELF entry does not equal the first PT_LOAD VMA"
    );
    let image = image.validate()?;
    layout_gate(&image.layout());
    // SAFETY: identity-mapped RAM and linker-script LMAs hold on both
    // firmware legs; the host tests load into a buffer instead.
    unsafe { load_segments_into_phys_memory(&image)? };
    Ok(image.layout())
}

const ZERO_MODULE: BootModule = BootModule {
    name: "",
    start: PhysBytes(0),
    len: 0,
};

/// Load the boot modules into a caller-owned slot array and return the count.
///
/// `out` must have at least `MODULE_NAMES.len()` slots; the caller commits the
/// returned count to its [`minix_boot::BootStorage`]. Writing into the
/// caller's storage keeps the UEFI leg free of `Box::leak`: the loader
/// hands modules back through the caller's slots, so no `'static` slice is
/// needed.
///
/// # Safety
///
/// `alloc_pages` must return the base of `num_pages` writable physical pages
/// (4 KiB each) that do not overlap the module source or the kernel image's
/// physical span. The loader writes through the returned raw address, so a
/// safe allocator that violates this contract would be memory unsound.
pub unsafe fn load_boot_modules_into<L: FileLoader>(
    loader: &L,
    alloc_pages: PageAllocator,
    out: &mut [BootModule],
) -> usize {
    assert!(
        out.len() >= MODULE_NAMES.len(),
        "boot-shim: module slot array has {} slots, the contract needs {}",
        out.len(),
        MODULE_NAMES.len()
    );
    for (slot, &name) in out.iter_mut().zip(MODULE_NAMES.iter()) {
        let path = build_module_path(name);
        let data = loader.read(&path).unwrap_or_else(|| {
            panic!(
                "boot-shim: required boot module '{}' not found at {} \
                 (kernel needs all {} in BOOT_MODULE_PROC_NRS order)",
                name,
                path,
                MODULE_NAMES.len()
            )
        });
        let data = data.as_slice();

        // Trim to the ELF's runtime file length (the end of the last
        // PT_LOAD's file range) — this is the only layer in module loading
        // that needs ELF semantics, and both legs' inputs converge here:
        // the U-Boot leg's `entry.len` is already the trimmed
        // `staged_elf_used_len` (idempotent here), while the UEFI leg gets
        // the exact file length from firmware (trimmed here), so
        // `BootModule.len` is consistent across legs. [ARCH: module length is trimmed to the last PT_LOAD file end; C reports the whole module file span] A non-ELF or
        // malformed image keeps its full length (fail-safe: the runtime
        // parser will reject it). Only non-loaded sections sit after the last
        // PT_LOAD file end, so the trimmed tail carries no loadable bytes.
        let used = elf_file_end(data).unwrap_or(data.len());
        let data = &data[..used];
        if data.is_empty() {
            panic!("boot-shim: boot module '{}' has no loadable bytes", name);
        }

        let num_pages = (data.len() + 4095) / 4096;
        let phys_base = alloc_pages(num_pages).unwrap_or_else(|| {
            panic!(
                "boot-shim: out of memory loading boot module '{}' ({} pages)",
                name, num_pages
            )
        });

        // SAFETY: `alloc_pages` returned `num_pages` pages of writable
        // physical memory; `data.len() <= num_pages * 4096`.
        unsafe {
            let dest = phys_base as *mut u8;
            dest.copy_from_nonoverlapping(data.as_ptr(), data.len());
            let remaining = num_pages * 4096 - data.len();
            core::ptr::write_bytes(dest.add(data.len()), 0, remaining);
        }

        // `name` is already a `&'static str` from the `MODULE_NAMES`
        // constant table — no heap allocation and leak needed.
        *slot = BootModule {
            name,
            start: PhysBytes(phys_base),
            len: data.len(),
        };
    }
    MODULE_NAMES.len()
}

/// Build "`<MODULES_DIR>/<name>`" without depending on `format!` macros
/// in callers (keeps callers `no_std`-clean and avoids alloc::format
/// across the shared/firmware boundary).
fn build_module_path(name: &str) -> String {
    let mut path = String::with_capacity(MODULES_DIR.len() + 1 + name.len());
    path.push_str(MODULES_DIR);
    path.push('/');
    path.push_str(name);
    path
}

// ── Tests ──
// Pure-logic tests live next to the pure-logic functions. Tests that
// require firmware mocks live in firmware-specific modules.

#[cfg(test)]
mod tests {
    use super::*;
    use alloc::string::ToString;
    use minix_elf::{ELFCLASS64, ELFDATA2LSB, ET_EXEC, PT_LOAD};

    /// Mock loader backed by a small in-memory table.
    struct MockLoader {
        files: Vec<(String, Vec<u8>)>,
    }

    impl MockLoader {
        fn new() -> Self {
            Self { files: Vec::new() }
        }
        fn insert(&mut self, path: &str, data: Vec<u8>) {
            self.files.push((path.to_string(), data));
        }
    }

    impl FileLoader for MockLoader {
        fn read<'a>(&'a self, path: &str) -> Option<FileBytes<'a>> {
            self.files
                .iter()
                .find(|(p, _)| p == path)
                .map(|(_, d)| FileBytes::Owned(d.clone()))
        }
    }

    /// Returns the same borrowed slice for every path; pins the
    /// `FileBytes::Borrowed` arm on both loader entry points.
    struct BorrowedLoader<'a> {
        data: &'a [u8],
    }

    impl FileLoader for BorrowedLoader<'_> {
        fn read<'a>(&'a self, _path: &str) -> Option<FileBytes<'a>> {
            Some(FileBytes::Borrowed(self.data))
        }
    }

    /// Build a minimal valid ELF64 image: one text segment at p_paddr=0x200000.
    fn build_minimal_elf() -> Vec<u8> {
        let mut image = vec![0u8; 0x2000];
        image[0] = 0x7f;
        image[1] = b'E';
        image[2] = b'L';
        image[3] = b'F';
        image[4] = ELFCLASS64;
        image[5] = ELFDATA2LSB;
        image[6] = 1;
        image[16..18].copy_from_slice(&ET_EXEC.to_le_bytes());
        image[18..20].copy_from_slice(&62u16.to_le_bytes());
        image[20..24].copy_from_slice(&1u32.to_le_bytes());
        image[24..32].copy_from_slice(&0xFFFFFFFF80001000u64.to_le_bytes());
        image[32..40].copy_from_slice(&64u64.to_le_bytes());
        image[52..54].copy_from_slice(&64u16.to_le_bytes());
        image[54..56].copy_from_slice(&56u16.to_le_bytes());
        image[56..58].copy_from_slice(&1u16.to_le_bytes());

        let ph = &mut image[64..120];
        ph[0..4].copy_from_slice(&PT_LOAD.to_le_bytes());
        ph[4..8].copy_from_slice(&5u32.to_le_bytes());
        ph[8..16].copy_from_slice(&0x1000u64.to_le_bytes());
        ph[16..24].copy_from_slice(&0xFFFFFFFF80000000u64.to_le_bytes());
        ph[24..32].copy_from_slice(&0x200000u64.to_le_bytes());
        ph[32..40].copy_from_slice(&0x800u64.to_le_bytes());
        ph[40..48].copy_from_slice(&0x800u64.to_le_bytes());
        ph[48..56].copy_from_slice(&0x1000u64.to_le_bytes());

        image
    }

    /// Build an ELF with two PT_LOAD segments. Each tuple is
    /// `(paddr, filesz, memsz)`; `filesz == memsz` where no BSS is wanted.
    /// The program header table starts at 0x40 and holds two 56-byte entries;
    /// the file bytes for segment *n* live at offset `0x1000 + n * 0x800`
    /// (zero by default — callers that need distinguishable bytes overwrite
    /// those ranges). `e_entry` equals the first segment's VMA.
    fn build_two_segment_elf(
        (paddr0, filesz0, memsz0): (u64, u64, u64),
        (paddr1, filesz1, memsz1): (u64, u64, u64),
    ) -> Vec<u8> {
        let mut image = vec![0u8; 0x2000];
        image[0] = 0x7f;
        image[1] = b'E';
        image[2] = b'L';
        image[3] = b'F';
        image[4] = ELFCLASS64;
        image[5] = ELFDATA2LSB;
        image[6] = 1;
        image[16..18].copy_from_slice(&ET_EXEC.to_le_bytes());
        image[18..20].copy_from_slice(&62u16.to_le_bytes());
        image[20..24].copy_from_slice(&1u32.to_le_bytes());
        image[24..32].copy_from_slice(&paddr0.to_le_bytes()); // e_entry
        image[32..40].copy_from_slice(&64u64.to_le_bytes()); // e_phoff
        image[52..54].copy_from_slice(&64u16.to_le_bytes()); // e_ehsize
        image[54..56].copy_from_slice(&56u16.to_le_bytes()); // e_phentsize
        image[56..58].copy_from_slice(&2u16.to_le_bytes()); // e_phnum

        for (i, (paddr, filesz, memsz)) in [(paddr0, filesz0, memsz0),
                                            (paddr1, filesz1, memsz1)]
            .into_iter()
            .enumerate()
        {
            let base = 64 + i * 56;
            let ph = &mut image[base..base + 56];
            ph[0..4].copy_from_slice(&PT_LOAD.to_le_bytes());
            ph[4..8].copy_from_slice(&5u32.to_le_bytes());
            ph[8..16].copy_from_slice(&(0x1000u64 + 0x800 * i as u64).to_le_bytes());
            ph[16..24].copy_from_slice(&paddr.to_le_bytes()); // p_vaddr
            ph[24..32].copy_from_slice(&paddr.to_le_bytes()); // p_paddr
            ph[32..40].copy_from_slice(&filesz.to_le_bytes());
            ph[40..48].copy_from_slice(&memsz.to_le_bytes());
            ph[48..56].copy_from_slice(&0x1000u64.to_le_bytes());
        }
        image
    }

    /// A segment whose `paddr + memsz` wraps the address space cannot be
    /// loaded: `segment_spans` must refuse it rather than hand the copy a
    /// wrapped destination. Because `filesz <= memsz` is enforced by the
    /// ELF iterator, this one endpoint is the only one that can overflow.
    #[test]
    fn segment_spans_rejects_a_wrapping_span() {
        // `paddr + filesz` fits, `paddr + memsz` does not: the sole
        // `checked_add` is the guard that fires. The zero-file case is
        // covered by `load_segments_reject_both_wrapping_arms`, which
        // reaches `segment_spans` through the buffer loader.
        let seg = minix_elf::LoadSegment {
            paddr: u64::MAX - 0x30,
            vaddr: 0,
            offset: 0x1000,
            filesz: 0x20,
            memsz: 0x40,
            flags: 5,
        };
        assert!(matches!(
            segment_spans(&seg),
            Err(minix_elf::ElfError::InvalidSegment)
        ));
    }

    /// A wrapping `paddr + memsz` must return `Err(InvalidSegment)`, both
    /// with a nonzero file extent and with a zero file extent (pure BSS).
    /// The ELF iterator enforces `filesz <= memsz`, so a wrapping file
    /// endpoint is impossible without a wrapping memory endpoint; the
    /// buffer loader makes the rejected endpoint observable in both shapes.
    #[test]
    fn load_segments_reject_both_wrapping_arms() {
        for (filesz, memsz) in [(0x20u64, 0x20u64), (0u64, 0x100u64)] {
            let mut elf = build_minimal_elf();
            elf[64 + 24..64 + 32].copy_from_slice(&(u64::MAX - 0x10).to_le_bytes()); // p_paddr
            elf[64 + 32..64 + 40].copy_from_slice(&filesz.to_le_bytes()); // p_filesz
            elf[64 + 40..64 + 48].copy_from_slice(&memsz.to_le_bytes()); // p_memsz
            let mut buf = [0u8; 0x1000];
            assert!(
                matches!(
                    load_segments_into_buffer(&elf, &mut buf, 0),
                    Err(minix_elf::ElfError::InvalidSegment)
                ),
                "wrapping (filesz={filesz:#x}, memsz={memsz:#x}) must return Err"
            );
        }
    }

    #[test]
    fn test_build_module_path_joins_with_slash() {
        assert_eq!(build_module_path("vm"), "/EFI/minix/modules/vm");
        assert_eq!(build_module_path("memory"), "/EFI/minix/modules/memory");
    }

    #[test]
    fn test_compute_kernel_layout_from_mock_elf() {
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, build_minimal_elf());

        // This test needs only the pure layout; the physical copy is covered
        // by the gated and dual-path fixtures in this module.
        let elf = loader.read_required(KERNEL_PATH);
        let layout = compute_kernel_layout(elf.as_slice()).unwrap().layout();

        assert_eq!(layout.kern_phys_base, PhysBytes(0x200000));
        assert_eq!(layout.kern_virt_base, VirBytes(0xFFFFFFFF80000000));
        assert_eq!(layout.kern_size, 0x800);
        assert_eq!(layout.entry_point, 0xFFFFFFFF80001000);
    }

    /// Build an ELF whose single PT_LOAD lands at a real allocated address.
    /// `build_minimal_elf` uses LMA 0x200000, which no host test may write;
    /// this variant retargets `p_paddr` to `dst` so `validate` and the copy
    /// operate on a real buffer. VMA and `e_entry` stay equal so the gated
    /// path's entry/VMA assertion passes.
    fn build_elf_at_phys(dst: &mut [u8]) -> Vec<u8> {
        let mut image = build_minimal_elf();
        // 4 KiB page-aligned destination; the fixture writes only 0x800 bytes.
        let pa = dst.as_ptr() as u64;
        assert_eq!(pa % 4096, 0, "fixture destination must be page aligned");
        image[24..32].copy_from_slice(&pa.to_le_bytes()); // e_entry == lowest VMA
        image[64 + 16..64 + 24].copy_from_slice(&pa.to_le_bytes()); // p_vaddr
        image[64 + 24..64 + 32].copy_from_slice(&pa.to_le_bytes()); // p_paddr
        image
    }

    /// Build a gated-path ELF whose VMA differs from its LMA: entry and first
    /// PT_LOAD VMA stay high, while `p_paddr` is retargeted to `dst`.
    fn build_elf_with_high_vma_at_phys(dst: &mut [u8]) -> Vec<u8> {
        let mut image = build_minimal_elf();
        let pa = dst.as_ptr() as u64;
        assert_eq!(pa % 4096, 0, "fixture destination must be page aligned");
        let vma = 0xFFFF_FFFF_8000_0000u64;
        image[24..32].copy_from_slice(&vma.to_le_bytes()); // e_entry == lowest VMA
        image[64 + 16..64 + 24].copy_from_slice(&vma.to_le_bytes()); // p_vaddr
        image[64 + 24..64 + 32].copy_from_slice(&pa.to_le_bytes()); // p_paddr
        image
    }

    /// A destination whose alignment is guaranteed by the type, not by the
    /// allocator: the ELF fixture targets a physical page boundary.
    #[repr(align(4096))]
    struct AlignedPage([u8; 4096]);

    /// The layout gate must see the destination bytes **before** the copy:
    /// the U-Boot shim uses it to protect its bump pool from a kernel LMA
    /// overlap, and a post-copy check would only report the damage. This
    /// test senses the destination from inside the gate, so moving
    /// `layout_gate` after `load_segments_into_phys_memory` turns the
    /// sentinel assertion red.
    #[test]
    fn gated_loader_runs_gate_before_any_segment_write() {
        let mut backing = AlignedPage([0xA5; 4096]);
        let elf = build_elf_at_phys(&mut backing.0);
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, elf);

        let mut gate_ran = false;
        // SAFETY: the fixture pins p_paddr to an aligned host page.
        let result = unsafe { load_kernel_with_loader_gated(&loader, |_| {
            gate_ran = true;
            assert_eq!(
                backing.0[0],
                0xA5,
                "the gate ran after the destination was already written"
            );
        }) };
        assert!(result.is_ok(), "the retargeted ELF must load: {:?}", result.err());
        assert!(gate_ran, "the layout gate must have been called");
        // The first segment's bytes come from ELF offset 0x1000, which the
        // fixture leaves as zero — not from byte 0 of the ELF header.
        assert_eq!(backing.0[0], 0x00, "segment bytes were copied");
    }

    #[test]
    fn gated_loader_uses_vma_not_phys_base_for_the_entry_check() {
        let mut backing = AlignedPage([0xA5; 4096]);
        let elf = build_elf_with_high_vma_at_phys(&mut backing.0);
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, elf);
        // SAFETY: the fixture pins p_paddr to an aligned host page.
        let layout = unsafe { load_kernel_with_loader_gated(&loader, |_| {}) }
            .expect("high-VMA fixture must load");
        assert_eq!(layout.entry_point, layout.kern_virt_base.0);
        assert_ne!(layout.kern_phys_base.0, layout.kern_virt_base.0);
    }

    /// `load_kernel_with_loader_gated` cross-checks `e_entry == kern_virt_base`
    /// **before** any segment write. The minimal fixture has entry 0x…1000 and
    /// base 0x…0000, so entering the gated path must halt on that assertion.
    ///
    /// Note the limit of this test: if the check were *removed*, execution
    /// would fall through to the unsafe physical copy, which aborts the host
    /// process rather than failing the test — so a mutant is observable as a
    /// crash, not as a red assertion. The check itself is still pinned.
    #[test]
    fn gated_loader_rejects_entry_not_equal_to_first_load_vma() {
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, build_minimal_elf());
        let gate_ran = std::cell::Cell::new(false);
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            // SAFETY: this fixture halts at the entry check before any write.
            unsafe { load_kernel_with_loader_gated(&loader, |_| gate_ran.set(true)) }
        }));
        // The panic payload must be this specific assertion: a later failure
        // (e.g. the physical copy) would mean the entry check is gone.
        let msg = result
            .err()
            .and_then(|p| {
                p.downcast_ref::<String>()
                    .map(|s| s.clone())
                    .or_else(|| p.downcast_ref::<&str>().map(|s| s.to_string()))
            })
            .unwrap_or_default();
        assert!(
            msg.contains("ELF entry does not equal the first PT_LOAD VMA"),
            "expected the entry/VMA assertion, got: {msg:?}"
        );
        assert!(!gate_ran.get(), "the check must run before the layout gate");
    }

    #[test]
    fn test_read_required_panics_on_missing_kernel() {
        let loader = MockLoader::new();
        let result = std::panic::catch_unwind(|| {
            loader.read_required(KERNEL_PATH);
        });
        assert!(result.is_err(), "should panic on missing kernel");
    }

    /// `compute_kernel_layout` must surface `NoLoadSegments` for an
    /// image with no `PT_LOAD`. Flip the single program header from
    /// `PT_LOAD` to `PT_NULL` so the PT_LOAD iterator yields nothing — the
    /// same `!found_load` path in `compute_kernel_layout` that
    /// `load_kernel_with_loader_gated` reports. Covers the `NoLoadSegments`
    /// variant.
    #[test]
    fn test_compute_kernel_layout_rejects_image_without_load_segments() {
        let mut elf = build_minimal_elf();
        elf[64..68].copy_from_slice(&0u32.to_le_bytes()); // p_type = PT_NULL
        assert!(
            matches!(
                compute_kernel_layout(&elf),
                Err(minix_elf::ElfError::NoLoadSegments)
            ),
            "a PT_LOAD-less image must fail with NoLoadSegments"
        );
    }

    /// A file segment larger than its memory image is rejected before any
    /// arithmetic or copy; it would otherwise copy past the declared range.
    #[test]
    fn test_compute_kernel_layout_rejects_filesz_greater_than_memsz() {
        let mut elf = build_minimal_elf();
        elf[64 + 32..64 + 40].copy_from_slice(&0x1000u64.to_le_bytes()); // p_filesz
        elf[64 + 40..64 + 48].copy_from_slice(&0x800u64.to_le_bytes()); // p_memsz
        assert!(
            matches!(
                compute_kernel_layout(&elf),
                Err(minix_elf::ElfError::FileszExceedsMemsz)
            ),
            "filesz > memsz must be rejected with FileszExceedsMemsz \
             (the guard lives in the iterator, which reports \
             the precise variant instead of the caller's generic InvalidSegment)"
        );
    }

    /// `paddr + memsz` overflow must become `InvalidSegment`, not a wrapped
    /// small `kern_size` that later mis-maps the image.
    #[test]
    fn test_compute_kernel_layout_rejects_paddr_memsz_overflow() {
        let mut elf = build_minimal_elf();
        elf[64 + 24..64 + 32].copy_from_slice(&(u64::MAX - 0x10).to_le_bytes()); // p_paddr
        elf[64 + 32..64 + 40].copy_from_slice(&0u64.to_le_bytes()); // p_filesz
        elf[64 + 40..64 + 48].copy_from_slice(&0x100u64.to_le_bytes()); // p_memsz
        assert!(
            matches!(
                compute_kernel_layout(&elf),
                Err(minix_elf::ElfError::InvalidSegment)
            ),
            "paddr + memsz overflow must be rejected with InvalidSegment"
        );
    }

    // ── tests: a mid-image malformed PT_LOAD must
    // reject the whole image, not shrink it silently. ──

    /// Build a two-segment ELF whose SECOND PT_LOAD's file bytes extend
    /// past the image end (the classic truncation/corruption shape). The
    /// first segment is fully valid — a silent skip would
    /// produce a one-segment layout with a smaller `kern_size` and boot
    /// anyway.
    fn build_two_segment_elf_second_truncated() -> Vec<u8> {
        let mut image = vec![0u8; 0x2000];
        image[0] = 0x7f;
        image[1] = b'E';
        image[2] = b'L';
        image[3] = b'F';
        image[4] = ELFCLASS64;
        image[5] = ELFDATA2LSB;
        image[16..18].copy_from_slice(&ET_EXEC.to_le_bytes());
        image[32..40].copy_from_slice(&64u64.to_le_bytes()); // e_phoff
        image[54..56].copy_from_slice(&56u16.to_le_bytes()); // e_phentsize
        image[56..58].copy_from_slice(&2u16.to_le_bytes());  // e_phnum = 2

        // Phdr 1: valid — p_offset=0x1000, filesz=0x800, memsz=0x800.
        let ph1 = &mut image[64..120];
        ph1[0..4].copy_from_slice(&PT_LOAD.to_le_bytes());
        ph1[8..16].copy_from_slice(&0x1000u64.to_le_bytes());
        ph1[24..32].copy_from_slice(&0x200000u64.to_le_bytes());
        ph1[32..40].copy_from_slice(&0x800u64.to_le_bytes());
        ph1[40..48].copy_from_slice(&0x800u64.to_le_bytes());
        ph1[48..56].copy_from_slice(&0x1000u64.to_le_bytes());

        // Phdr 2: truncated — p_offset=0x1800 + filesz=0x1000 → 0x2800 >
        // image length 0x2000.
        let ph2 = &mut image[120..176];
        ph2[0..4].copy_from_slice(&PT_LOAD.to_le_bytes());
        ph2[8..16].copy_from_slice(&0x1800u64.to_le_bytes());
        ph2[24..32].copy_from_slice(&0x300000u64.to_le_bytes());
        ph2[32..40].copy_from_slice(&0x1000u64.to_le_bytes());
        ph2[40..48].copy_from_slice(&0x1000u64.to_le_bytes());
        ph2[48..56].copy_from_slice(&0x1000u64.to_le_bytes());

        image
    }

    /// Boot layout consumer: a truncated mid-image segment must bubble the
    /// iterator's error up (a smaller-but-bootable layout is the exact
    /// silent failure this guard exists to kill).
    #[test]
    fn test_compute_kernel_layout_rejects_truncated_mid_segment() {
        let elf = build_two_segment_elf_second_truncated();
        assert!(
            matches!(
                compute_kernel_layout(&elf),
                Err(minix_elf::ElfError::SegmentOutOfBounds)
            ),
            "truncated second segment must reject the layout, not shrink kern_size"
        );
    }

    /// Layout validation rejects overlapping segments before any write.
    ///
    /// The physical-load entry shares this layout gate, so validating here
    /// covers the "fail before writing" contract without a second fixture;
    /// fixed-LMA fixtures still run against a host allocation as a stand-in.
    #[test]
    fn test_validate_rejects_overlapping_mid_segment_before_load() {
        let elf = build_two_segment_elf((0x200000, 0x800, 0x800), (0x200400, 0x800, 0x800));
        let result = compute_kernel_layout(&elf).and_then(|image| image.validate().map(|_| ()));
        assert!(
            matches!(result, Err(minix_elf::ElfError::InvalidSegment)),
            "overlapping segments must fail validate before the physical load"
        );
    }

    /// Buffer load consumer: the error must propagate as `Err`, not fold
    /// into "`0` segments" (a `usize` return would fold the error into `0`).
    #[test]
    fn test_load_segments_into_buffer_propagates_truncated_mid_segment() {
        let elf = build_two_segment_elf_second_truncated();
        let mut buf = vec![0u8; 0x4000];
        let result = load_segments_into_buffer(&elf, &mut buf, 0x200000);
        assert!(
            matches!(result, Err(minix_elf::ElfError::SegmentOutOfBounds)),
            "truncated second segment must propagate as Err, not count as 0 loaded"
        );
    }

    // ── Sanity check: the load loop must not write any byte ──

    /// Two-segment ELF where the **first** segment fits and the **second**'s
    /// BSS extent runs past the buffer. A load loop that copies segment 1
    /// and only then discovers segment 2 does not fit leaves a half-loaded
    /// image; the C shape fails the whole load BEFORE any byte is written.
    /// The two segments make "nothing was written" observable: with a single
    /// already-overflowing segment, the sanity check rejects it before the
    /// copy even without a second segment, so a write-as-you-validate loop
    /// stays green. Proven byte-for-byte on a prefilled buffer.
    #[test]
    fn test_load_segments_into_buffer_too_small_writes_nothing() {
        let mut elf = build_two_segment_elf(
            // Segment 1: fits inside the 0x1000-byte buffer at base 0x200000.
            (0x200000, 0x800, 0x800),
            // Segment 2: file bytes fit, BSS runs past the buffer end
            // (mem_end 0x200800 + 0x1800 - 0x200000 = 0x2000 > 0x1000).
            (0x200800, 0x800, 0x1800),
        );
        let mut buf = vec![0xC3u8; 0x1000];
        let before = buf.clone();

        let result = load_segments_into_buffer(&elf, &mut buf, 0x200000);
        assert_eq!(
            result,
            Err(minix_elf::ElfError::TargetBufferTooSmall {
                needed_end: 0x2000,
                buf_len: 0x1000,
            }),
            "segment 2's over-BSS extent must fail the whole load"
        );
        assert_eq!(
            buf, before,
            "sanity-check failure must write zero bytes (segment 1 included)"
        );
        // A write-as-you-validate loop would have copied segment 1 first;
        // its bytes would then be 0x00 instead of the 0xC3 sentinel.
    }

    /// `paddr < buf_base_paddr` is a fixture error: the segment is skipped,
    /// not relocated to offset 0, and later segments still land correctly.
    /// Relocating would silently put foreign bytes at the buffer head.
    #[test]
    fn test_load_segments_into_buffer_skips_segments_below_the_base() {
        let mut elf = build_two_segment_elf(
            // Segment 1 sits below the buffer base: must be skipped.
            (0x1FF000, 0x100, 0x100),
            // Segment 2 sits at the buffer base: must land at offset 0.
            (0x200000, 0x800, 0x800),
        );
        // Mark segment 1's file bytes distinctly so relocation would show.
        for byte in elf[0x1000..0x1100].iter_mut() {
            *byte = 0xEE;
        }
        for byte in elf[0x1800..0x2000].iter_mut() {
            *byte = 0xAB;
        }
        let mut buf = vec![0xC3u8; 0x1000];
        let count = load_segments_into_buffer(&elf, &mut buf, 0x200000)
            .expect("segment below the base is skipped, not an error");
        assert_eq!(count, 1, "only the in-range segment is loaded");
        assert_eq!(buf[0], 0xAB, "the in-range segment's file bytes land at offset 0");
        assert_eq!(buf[0x7FF], 0xAB, "the in-range segment fills [0, filesz)");
        assert_eq!(buf[0x800], 0xC3, "sentinel past the segment untouched");
    }

    #[test]
    fn gated_loader_propagates_err_without_running_the_gate() {
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, build_two_segment_elf_second_truncated());
        let gate_ran = std::cell::Cell::new(false);
        // SAFETY: this fixture fails during layout computation, before any write.
        let result = unsafe { load_kernel_with_loader_gated(&loader, |_| gate_ran.set(true)) };
        assert!(matches!(
            result,
            Err(minix_elf::ElfError::SegmentOutOfBounds)
        ));
        assert!(!gate_ran.get(), "gate must not run after a layout error");
    }

    #[test]
    fn gated_loader_rejects_overlapping_segments_before_the_gate() {
        let mut backing = AlignedPage([0xA5; 4096]);
        let base = backing.0.as_ptr() as u64;
        let elf = build_two_segment_elf((base, 0x800, 0x800), (base + 0x400, 0x800, 0x800));
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, elf);
        let gate_ran = std::cell::Cell::new(false);
        // SAFETY: this fixture fails validation before any physical write.
        let result = unsafe { load_kernel_with_loader_gated(&loader, |_| gate_ran.set(true)) };
        assert!(matches!(result, Err(minix_elf::ElfError::InvalidSegment)));
        assert!(!gate_ran.get(), "gate must not run after an overlap error");
    }

    #[test]
    fn gated_loader_aggregates_and_loads_multiple_segments() {
        #[repr(align(4096))]
        struct AlignedTwoPages([u8; 0x2000]);
        let mut backing = AlignedTwoPages([0xA5; 0x2000]);
        let base = backing.0.as_ptr() as u64;
        let mut elf = build_two_segment_elf(
            (base, 0x800, 0x800),
            (base + 0x1000, 0x800, 0x1000),
        );
        elf[0x1000..0x1800].fill(0xAB);
        elf[0x1800..0x2000].fill(0xCD);
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, elf);
        // SAFETY: p_paddr values are aligned host pages inside `backing`.
        let layout = unsafe { load_kernel_with_loader_gated(&loader, |_| {}) }
            .expect("two discontiguous segments must load");
        assert_eq!(layout.kern_phys_base, PhysBytes(base));
        assert_eq!(layout.kern_virt_base, VirBytes(base));
        assert_eq!(layout.kern_size, 0x2000);
        assert_eq!(&backing.0[0..0x800], &[0xAB; 0x800]);
        assert_eq!(&backing.0[0x1000..0x1800], &[0xCD; 0x800]);
        assert!(backing.0[0x1800..0x2000].iter().all(|b| *b == 0));
    }

    /// The borrowed arm reaches both loader entry points (kernel and modules).
    #[test]
    fn borrowed_file_bytes_reach_both_load_paths() {
        let mut backing = AlignedPage([0xA5; 4096]);
        let elf = build_elf_at_phys(&mut backing.0);
        let loader = BorrowedLoader { data: &elf };
        // SAFETY: the fixture pins p_paddr to an aligned host page.
        let layout = unsafe { load_kernel_with_loader_gated(&loader, |_| {}) }
            .expect("borrowed kernel bytes must parse");
        assert_eq!(layout.kern_size, 0x800);

        let payload = [0x5Au8; 100];
        let module_loader = BorrowedLoader { data: &payload };
        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        // SAFETY: `mock_alloc` hands out host buffers that outlive `slots`.
        let n = unsafe { load_boot_modules_into(&module_loader, mock_alloc, &mut slots) };
        assert_eq!(n, MODULE_NAMES.len());
        assert!(slots[..n].iter().all(|m| m.len == payload.len()));
    }

    #[test]
    fn test_load_kernel_with_loader_gated_kern_size_includes_bss() {
        let mut backing = AlignedPage([0xA5; 4096]);
        let mut elf = build_elf_at_phys(&mut backing.0); // filesz == memsz == 0x800
        // filesz=0 with memsz=0x800 is a pure-BSS segment; the whole span
        // must be zeroed before the guest can read it.
        elf[64 + 32..64 + 40].copy_from_slice(&0u64.to_le_bytes()); // p_filesz
        let mut loader = MockLoader::new();
        loader.insert(KERNEL_PATH, elf);

        // SAFETY: the fixture pins p_paddr to an aligned host page.
        let layout = unsafe { load_kernel_with_loader_gated(&loader, |_| {}) }
            .expect("filesz < memsz is a valid layout");
        assert_eq!(
            layout.kern_size, 0x800,
            "kern_size takes the segment end from memsz (BSS included), not filesz"
        );
        assert!(backing.0[0..0x800].iter().all(|b| *b == 0));
    }


    /// The pass-through case still loads and counts: a buffer that fits
    /// both file bytes and BSS produces count == segment count with correct
    /// content (count semantics settle automatically once every
    /// segment is proven to fit).
    #[test]
    fn test_load_segments_into_buffer_fitting_load_counts_all() {
        let mut elf = build_minimal_elf();
        elf[64 + 40..64 + 48].copy_from_slice(&0xC00u64.to_le_bytes()); // p_memsz (BSS 0x400)
        // Fill the file-byte region so the copy is distinguishable from the
        // BSS clear (build_minimal_elf's file region is zero by default).
        for byte in elf[0x1000..0x1800].iter_mut() {
            *byte = 0xAB;
        }
        let mut buf = vec![0xC3u8; 0x1000];
        let count = load_segments_into_buffer(&elf, &mut buf, 0x200000)
            .expect("buffer covers file and BSS extent");
        assert_eq!(count, 1);
        assert_eq!(buf[0], 0xAB, "file bytes copied");
        assert_eq!(buf[0x7ff], 0xAB, "file bytes copied (last byte)");
        assert_eq!(buf[0x800], 0, "BSS zero-filled");
        assert_eq!(buf[0xBFF], 0, "BSS zero-filled (last byte)");
        assert_eq!(buf[0xC00], 0xC3, "sentinel past memsz untouched");
    }

    /// The buffer and physical-address loaders must agree byte-for-byte
    /// on the copied file bytes and the zero-filled BSS tail. Both now derive
    /// their spans from `segment_spans`; this test loads the same ELF twice,
    /// once into a buffer at `buf_base_paddr` and once through the
    /// physical-address path whose `p_paddr` is the target allocation's
    /// address. Distinct allocations guarantee the source/destination overlap
    /// gate sees no overlap.
    #[test]
    fn test_buffer_and_phys_loaders_share_segment_spans() {
        let mut elf = build_minimal_elf();
        let mut phys = vec![0xC3u8; 0xC00];
        let phys_base = phys.as_mut_ptr() as u64;
        elf[64 + 24..64 + 32].copy_from_slice(&phys_base.to_le_bytes()); // p_paddr
        elf[64 + 40..64 + 48].copy_from_slice(&0xC00u64.to_le_bytes()); // p_memsz (BSS 0x400)
        for (i, byte) in elf[0x1000..0x1800].iter_mut().enumerate() {
            *byte = (i % 251) as u8;
        }

        let mut buffer = vec![0xC3u8; 0xC00];
        let count = load_segments_into_buffer(&elf, &mut buffer, phys_base)
            .expect("buffer covers the whole segment extent");
        assert_eq!(count, 1);

        let image = compute_kernel_layout(&elf)
            .expect("synthetic ELF has a computable layout")
            .validate()
            .expect("distinct allocations keep source and destination disjoint");
        // SAFETY: `phys_base` is the start of the live `phys` allocation above
        // and its extent (`0xC00`) matches the segment's `memsz`; the ELF
        // lives in a different allocation, so the source/destination overlap
        // gate is satisfied.
        unsafe { load_segments_into_phys_memory(&image) }
            .expect("physical loader accepts the same synthetic image");

        assert_eq!(buffer, phys, "both loaders must produce identical bytes");
        assert_eq!(buffer[0x800], 0, "BSS tail zero-filled by both paths");
        assert_eq!(buffer[0xBFF], 0, "BSS tail zero-filled to the last byte");
    }

    /// A zero-length memory image at a non-zero paddr yields `kern_size == 0`
    /// at this layer; the later boot-validation gate (`kern_size > 0`) is what
    /// rejects it. This also documents why the `checked_sub` guard is
    /// defensive: with at least one segment, `max(paddr + memsz)` cannot be
    /// less than `min(paddr)`.
    #[test]
    fn test_compute_kernel_layout_zero_size_segment_yields_zero_kern_size() {
        let mut elf = build_minimal_elf();
        elf[64 + 32..64 + 40].copy_from_slice(&0u64.to_le_bytes()); // p_filesz
        elf[64 + 40..64 + 48].copy_from_slice(&0u64.to_le_bytes()); // p_memsz
        let layout = compute_kernel_layout(&elf).expect("zero-size PT_LOAD is structurally valid").layout();
        assert_eq!(layout.kern_size, 0);
    }

    /// A two-`PT_LOAD` image whose segments share the same physical range,
    /// built by duplicating `build_minimal_elf`'s single program header into
    /// a second slot and bumping `e_phnum`. The two identical half-open
    /// ranges overlap.
    fn build_overlapping_elf() -> Vec<u8> {
        let mut image = build_minimal_elf();
        image.copy_within(64..120, 120); // phdr[1] = phdr[0]
        image[56..58].copy_from_slice(&2u16.to_le_bytes()); // e_phnum = 2
        image
    }

    /// This test constructs the `InvalidSegment` error variant (in
    /// `compute_kernel_layout` and `KernelImage::validate`). The overlap guard
    /// runs before any copy, so validating an image with overlapping segments
    /// returns `Err(InvalidSegment)` without dereferencing the (unmapped)
    /// segment addresses — safe to invoke in a unit test. The
    /// `first_overlapping_pair` predicate that drives it already has
    /// dedicated tests; this one pins the `KernelImage::validate` outcome.
    #[test]
    fn test_overlapping_elf_is_rejected_by_validate() {
        let elf = build_overlapping_elf();
        let result = compute_kernel_layout(&elf)
            .expect("the ELF iterator accepts two structurally valid segments")
            .validate();
        assert!(
            matches!(result, Err(minix_elf::ElfError::InvalidSegment)),
            "two overlapping PT_LOAD segments must fail validation with InvalidSegment"
        );
    }

    /// Negative control: `validate` rejects a segment destination that
    /// overlaps the ELF source buffer. Write-order evidence belongs to
    /// `gated_loader_runs_gate_before_any_segment_write`.
    #[test]
    fn source_destination_overlap_is_rejected_by_validate() {
        let mut elf = build_minimal_elf();
        let base = elf.as_ptr() as u64;
        // The minimal image's file bytes live at [base+0x1000, base+0x1800).
        // A destination at base+0x1400 spans [0x1400, 0x1c00): it crosses the
        // source range inside the same allocation.
        elf[64 + 24..64 + 32].copy_from_slice(&(base + 0x1400).to_le_bytes());
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            compute_kernel_layout(&elf)
                .expect("the image is structurally valid")
                .validate()
        }));
        let payload = match result {
            Err(payload) => payload,
            Ok(_) => panic!("a destination overlapping the ELF source must halt validation"),
        };
        let msg = payload.downcast_ref::<String>().map(String::as_str).or_else(|| payload.downcast_ref::<&str>().copied()).unwrap_or("");
        assert!(msg.contains("source overlaps segment"), "unexpected panic: {msg}");
        // This layer only proves the layout check rejects an overlapping image.
        // The source buffer is never written on the host because `validate()` is
        // pure computation; the actual write happens in the physical load path,
        // which cannot run on the host.
    }

    #[test]
    fn test_bss_region_is_zeroed_after_load() {
        // Construct an ELF whose first PT_LOAD has filesz < memsz.
        // The bytes in [filesz, memsz) must be zero-filled by the loader
        // even though no source bytes exist there (BSS contract).
        let buf_base: u64 = 0x4000;
        let filesz: u64 = 0x80;
        let bss_extra: u64 = 0x180;
        let memsz: u64 = filesz + bss_extra;

        // Craft a minimal ELF with one PT_LOAD at paddr=buf_base.
        let mut elf = vec![0u8; 0x1000];
        elf[0] = 0x7f;
        elf[1] = b'E';
        elf[2] = b'L';
        elf[3] = b'F';
        elf[4] = ELFCLASS64;
        elf[5] = ELFDATA2LSB;
        elf[6] = 1;
        // [16..18] e_type = ET_EXEC
        elf[16..18].copy_from_slice(&ET_EXEC.to_le_bytes());
        // [18..20] e_machine = EM_X86_64 (62)
        elf[18..20].copy_from_slice(&62u16.to_le_bytes());
        // [24..32] e_entry (unused, but spec-compliant)
        elf[24..32].copy_from_slice(&0u64.to_le_bytes());
        // [32..40] e_phoff = 64
        elf[32..40].copy_from_slice(&64u64.to_le_bytes());
        // [54..56] e_phentsize = 56
        elf[54..56].copy_from_slice(&56u16.to_le_bytes());
        // [56..58] e_phnum = 1
        elf[56..58].copy_from_slice(&1u16.to_le_bytes());

        // ELF header is 64 bytes, phdr table starts at offset 64.
        // We place file bytes right after the phdr (offset 0x80) so
        // that the file's segment bytes don't collide with the header.
        let ph_off = 64;
        let file_bytes_off: u64 = 0x80;
        // p_type at ph_off+0
        elf[ph_off..ph_off + 4].copy_from_slice(&PT_LOAD.to_le_bytes());
        // p_flags at ph_off+4: PF_R | PF_X = 5
        elf[ph_off + 4..ph_off + 8].copy_from_slice(&5u32.to_le_bytes());
        // p_offset at ph_off+8: file offset of file bytes
        elf[ph_off + 8..ph_off + 16].copy_from_slice(&file_bytes_off.to_le_bytes());
        // p_vaddr at ph_off+16: kernel sees high address
        elf[ph_off + 16..ph_off + 24].copy_from_slice(&buf_base.to_le_bytes());
        // p_paddr at ph_off+24: physical load address (matches buffer base)
        elf[ph_off + 24..ph_off + 32].copy_from_slice(&buf_base.to_le_bytes());
        // p_filesz at ph_off+32
        elf[ph_off + 32..ph_off + 40].copy_from_slice(&filesz.to_le_bytes());
        // p_memsz at ph_off+40: bigger than filesz by bss_extra
        elf[ph_off + 40..ph_off + 48].copy_from_slice(&memsz.to_le_bytes());
        // p_align at ph_off+48
        elf[ph_off + 48..ph_off + 56].copy_from_slice(&0x1000u64.to_le_bytes());

        // Pre-fill file bytes with 0xAB so we can prove the loader
        // propagates them into [0, filesz) of the buffer unchanged.
        for i in 0..filesz as usize {
            elf[file_bytes_off as usize + i] = 0xAB;
        }

        // Buffer: target physical memory. Pre-fill with 0xCC so we can
        // detect whether the loader's BSS clear reaches every byte in
        // [filesz, memsz). Also keep one byte past memsz as a sentinel
        // to verify the loader does NOT touch bytes beyond the segment.
        let mut buf = vec![0xCCu8; memsz as usize + 1];

        // Run the safe loader against the buffer; it must clear [filesz, memsz).
        let count = load_segments_into_buffer(&elf, &mut buf, buf_base)
            .expect("fixture ELF must load cleanly");
        assert_eq!(count, 1, "exactly one PT_LOAD should be loaded");

        // (a) filesz region preserved: file bytes copied as-is.
        for i in 0..filesz as usize {
            assert_eq!(buf[i], 0xAB, "file bytes must be preserved at offset {i}");
        }
        // (b) BSS region is all zero — this is the contract the loader asserts.
        for i in filesz as usize..memsz as usize {
            assert_eq!(
                buf[i], 0x00,
                "BSS byte at offset {i} must be zero, was {}",
                buf[i]
            );
        }
        // (c) bytes past memsz are untouched.
        assert_eq!(buf[memsz as usize], 0xCC, "buf tail must be untouched");
    }

    // Bump allocator backed by a Vec so we never write to real physical
    // memory in unit tests: the returned address points into a leaked Vec
    // kept alive in LEAKED_BUFFERS for the duration of the test.
    use std::sync::Mutex;
    static LEAKED_BUFFERS: Mutex<Vec<Vec<u8>>> = Mutex::new(Vec::new());

    /// The slot array must be at least `MODULE_NAMES.len()` wide; a shorter
    /// one is a contract violation, not a silent partial load.
    #[test]
    #[should_panic(expected = "module slot array")]
    fn load_boot_modules_rejects_a_short_slot_array() {
        let loader = MockLoader::new();
        let mut slots = [ZERO_MODULE; 1];
        unsafe { load_boot_modules_into(&loader, mock_alloc, &mut slots) };
    }

    /// An allocator that cannot serve the request must panic, not hand back a
    /// null destination (which would corrupt address 0 on the next copy).
    ///
    /// Limit: replacing the panic with `unwrap_or(0)` aborts the host process
    /// at the copy rather than failing this assertion, so a mutant shows up as
    /// a crash. The panic contract itself is pinned.
    #[test]
    #[should_panic(expected = "out of memory loading boot module")]
    fn load_boot_modules_panics_when_allocation_fails() {
        let mut loader = MockLoader::new();
        for name in MODULE_NAMES.iter() {
            loader.insert(&build_module_path(name), vec![0xAA; 16]);
        }
        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        unsafe { load_boot_modules_into(&loader, |_| None, &mut slots) };
    }

    fn mock_alloc(num_pages: usize) -> Option<u64> {
        let mut storage = LEAKED_BUFFERS.lock().unwrap();
        let mut buf = vec![0xCCu8; num_pages * 4096];
        let addr = buf.as_mut_ptr() as u64;
        storage.push(buf);
        Some(addr)
    }

    #[test]
    fn test_load_boot_modules_loads_all_in_contract_order() {
        // All 12 contract modules present → they come back in MODULE_NAMES
        // order (the order the kernel maps to BOOT_MODULE_PROC_NRS index).
        let mut loader = MockLoader::new();
        for (i, name) in MODULE_NAMES.iter().enumerate() {
            loader.insert(&build_module_path(name), vec![0x10 + i as u8; 100]);
        }

        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        let n = unsafe { load_boot_modules_into(&loader, mock_alloc, &mut slots) };
        let modules = &slots[..n];
        assert_eq!(modules.len(), MODULE_NAMES.len());
        for (i, name) in MODULE_NAMES.iter().enumerate() {
            assert_eq!(
                modules[i].name, *name,
                "module {i} must keep contract order"
            );
            // Non-ELF payloads keep the full length (the ELF
            // trim must not shorten a non-ELF module).
            assert_eq!(modules[i].len, 100);
            // The bytes must actually be at `start`: a zero-length copy in
            // `copy_from_nonoverlapping` would leave every other assertion green.
            // SAFETY: `mock_alloc` hands out buffers that outlive `slots`.
            let bytes = unsafe {
                core::slice::from_raw_parts(modules[i].start.0 as *const u8, 100)
            };
            assert!(
                bytes.iter().all(|&b| b == 0x10 + i as u8),
                "module {i} bytes must land at its reported start"
            );
            let tail = unsafe {
                core::slice::from_raw_parts((modules[i].start.0 as *const u8).add(100), 4096 - 100)
            };
            assert!(tail.iter().all(|&b| b == 0), "module {i} page tail must be zeroed");
        }
    }

    // ── The ELF trim lives in the module-loading layer ──

    /// `elf_file_end` returns one past the highest PT_LOAD file byte, not
    /// the last entry in phdr order. `build_minimal_elf`: one PT_LOAD at
    /// p_offset=0x1000, filesz=0x800.
    #[test]
    fn test_elf_file_end_returns_last_load_file_end() {
        let elf = build_minimal_elf();
        assert_eq!(elf_file_end(&elf), Some(0x1800));
    }

    /// Two PT_LOADs whose phdr order runs against their file extents: the
    /// second entry ends lower than the first. Taking the last entry instead
    /// of the maximum would trim 0x1800 down to 0xc00 and silently drop
    /// bytes the first segment still claims.
    #[test]
    fn test_elf_file_end_uses_the_highest_segment_end() {
        let mut elf = build_minimal_elf();
        elf[56..58].copy_from_slice(&2u16.to_le_bytes()); // e_phnum
        let ph = &mut elf[120..176];
        ph[0..4].copy_from_slice(&PT_LOAD.to_le_bytes());
        ph[4..8].copy_from_slice(&5u32.to_le_bytes());
        ph[8..16].copy_from_slice(&0x800u64.to_le_bytes()); // p_offset
        ph[16..24].copy_from_slice(&0xFFFF_8000_0000_0000u64.to_le_bytes());
        ph[24..32].copy_from_slice(&0x300000u64.to_le_bytes());
        ph[32..40].copy_from_slice(&0x400u64.to_le_bytes()); // p_filesz
        ph[40..48].copy_from_slice(&0x400u64.to_le_bytes()); // p_memsz
        ph[48..56].copy_from_slice(&0x1000u64.to_le_bytes());
        assert_eq!(elf_file_end(&elf), Some(0x1800));
    }

    /// Non-ELF bytes → `None` → the caller keeps the full length.
    #[test]
    fn test_elf_file_end_non_elf_is_none() {
        assert_eq!(elf_file_end(&[0x42u8; 100]), None);
    }

    #[test]
    fn test_elf_file_end_zero_length_segment_is_none() {
        let mut elf = build_minimal_elf();
        elf[64 + 8..64 + 16].copy_from_slice(&0u64.to_le_bytes());   // p_offset
        elf[64 + 32..64 + 40].copy_from_slice(&0u64.to_le_bytes());  // p_filesz
        assert_eq!(elf_file_end(&elf), None);
    }

    /// A malformed program header (`Err` item) makes the trim
    /// untrustworthy → `None` → full length; the runtime parser rejects it.
    #[test]
    fn test_elf_file_end_malformed_segment_is_none() {
        let elf = build_two_segment_elf_second_truncated();
        assert_eq!(elf_file_end(&elf), None);
    }

    /// `load_boot_modules_into` trims an ELF module carrying trailing
    /// non-loaded bytes down to the last PT_LOAD's file end — the UEFI
    /// leg's behavior (its `read` returns the exact firmware length,
    /// which includes .comment/.symtab tails). A non-ELF sibling module
    /// keeps its full length.
    #[test]
    #[test]
    #[should_panic(expected = "has no loadable bytes")]
    fn empty_module_fails_before_zero_page_allocation() {
        let mut loader = MockLoader::new();
        for name in MODULE_NAMES {
            loader.insert(&build_module_path(name), Vec::new());
        }
        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        // SAFETY: the allocator is never reached; the loader must reject first.
        unsafe { load_boot_modules_into(&loader, |_| panic!("allocator must not run"), &mut slots) };
    }

    fn test_load_boot_modules_into_trims_elf_to_file_end() {
        let mut elf = build_minimal_elf(); // runtime content ends at 0x1800
        elf.extend_from_slice(&[0xDDu8; 0x100]); // non-loaded trailing bytes
        let mut loader = MockLoader::new();
        loader.insert(&build_module_path("ds"), elf);
        for (i, name) in MODULE_NAMES.iter().enumerate() {
            if *name != "ds" {
                loader.insert(&build_module_path(name), vec![0x10 + i as u8; 100]);
            }
        }

        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        let n = unsafe { load_boot_modules_into(&loader, mock_alloc, &mut slots) };
        let modules = &slots[..n];
        assert_eq!(modules.len(), MODULE_NAMES.len());
        assert_eq!(
            modules[0].len, 0x1800,
            "ELF module must be trimmed to the last PT_LOAD's file end"
        );
        assert_eq!(
            modules[1].len, 100,
            "non-ELF module must keep its full length"
        );
    }

    #[test]
    fn test_load_boot_modules_panics_on_missing() {
        // The kernel consumes modules positionally and asserts the count is
        // 12, so a missing module must fail fast here — not be silently
        // skipped (deferring the error to an opaque
        // kernel assert). Drop the last contract module ("init").
        let mut loader = MockLoader::new();
        for name in &MODULE_NAMES[..MODULE_NAMES.len() - 1] {
            loader.insert(&build_module_path(name), vec![0xAA; 64]);
        }

        let mut slots = [ZERO_MODULE; MODULE_NAMES.len()];
        let result = std::panic::catch_unwind(std::panic::AssertUnwindSafe(|| {
            let _ = unsafe { load_boot_modules_into(&loader, mock_alloc, &mut slots) };
        }));
        assert!(
            result.is_err(),
            "missing boot module must panic (fail-fast), not be skipped"
        );
    }

    fn phdr(paddr: u64, memsz: u64) -> minix_elf::LoadSegment {
        minix_elf::LoadSegment {
            offset: 0,
            vaddr: paddr,
            paddr,
            filesz: memsz,
            memsz,
            flags: 5, // PF_R | PF_X
        }
    }

    #[test]
    fn test_first_overlapping_pair_disjoint() {
        let segs = [
            phdr(0x1000, 0x1000),
            phdr(0x3000, 0x1000),
            phdr(0x5000, 0x1000),
        ];
        assert_eq!(first_overlapping_pair(&segs), None);
    }

    #[test]
    fn test_first_overlapping_pair_overlap() {
        // Segments at 0x1000..0x2000 and 0x1800..0x2800 overlap.
        let segs = [phdr(0x1000, 0x1000), phdr(0x1800, 0x1000)];
        assert_eq!(first_overlapping_pair(&segs), Some((0, 1)));
    }

    #[test]
    fn test_first_overlapping_pair_abutting() {
        // Segments at 0x1000..0x2000 and 0x2000..0x3000 are abutting,
        // not overlapping. Half-open intervals [a, b) and [b, c) don't share.
        let segs = [phdr(0x1000, 0x1000), phdr(0x2000, 0x1000)];
        assert_eq!(first_overlapping_pair(&segs), None);
        // Reverse order is still abutting: [0x2000,0x3000) then [0x1000,0x2000).
        let reversed = [phdr(0x2000, 0x1000), phdr(0x1000, 0x1000)];
        assert_eq!(first_overlapping_pair(&reversed), None);
    }

    #[test]
    fn test_first_source_destination_overlap_detects_cross_segment() {
        // ELF buffer at 0x2ff000. Segment 0 copies to 0x2ff800..0x300100
        // (including its BSS tail); segment 1's file bytes live at
        // 0x300000..0x300010 — inside segment 0's destination span, but not
        // inside segment 1's own. The check must compare every source with
        // every destination.
        let mut seg0 = phdr(0x2ff800, 0x900);
        seg0.offset = 0;
        seg0.filesz = 0x100;
        let mut seg1 = phdr(0x400000, 0x10);
        seg1.offset = 0x1000;
        seg1.filesz = 0x10;
        assert_eq!(
            first_source_destination_overlap(0x2ff000, &[seg0, seg1]),
            Some((1, 0))
        );
    }

    #[test]
    fn test_first_source_destination_overlap_ignores_zero_length() {
        // A zero-length source or destination cannot write or read bytes; it
        // must not be reported as an overlap even when its address sits
        // inside another range.
        // Zero-length source at an address strictly inside the destination:
        // without the skip, the half-open test reports an overlap.
        let mut empty_src = phdr(0x1000, 0x100);
        empty_src.offset = 0x50;
        empty_src.filesz = 0;
        assert_eq!(
            first_source_destination_overlap(0x1000, &[empty_src.clone()]),
            None
        );
        // Zero-length destination strictly inside a live source range.
        let mut live_src = phdr(0x400000, 0x10);
        live_src.offset = 0;
        live_src.filesz = 0x10;
        let mut empty_dst = phdr(0x1008, 0);
        empty_dst.offset = 0;
        empty_dst.filesz = 0;
        assert_eq!(
            first_source_destination_overlap(0x1000, &[live_src, empty_dst]),
            None
        );
    }

    #[test]
    fn test_first_overlapping_pair_ignores_zero_length() {
        // A zero-size segment cannot overwrite anything; it must not be
        // reported as overlapping even when its paddr sits inside another.
        let segs = [phdr(0x1000, 0x1000), phdr(0x1800, 0)];
        assert_eq!(first_overlapping_pair(&segs), None);
        let segs = [phdr(0x1000, 0), phdr(0x1000, 0)];
        assert_eq!(first_overlapping_pair(&segs), None);
    }

    #[test]
    fn test_first_overlapping_pair_returns_first() {
        // Three segments: 0 overlaps 1, 1 overlaps 2 — first is (0, 1).
        let segs = [
            phdr(0x1000, 0x1000),
            phdr(0x1800, 0x1000),
            phdr(0x2000, 0x1000),
        ];
        assert_eq!(first_overlapping_pair(&segs), Some((0, 1)));
    }

    #[test]
    fn test_first_overlapping_pair_empty() {
        let segs: [minix_elf::LoadSegment; 0] = [];
        assert_eq!(first_overlapping_pair(&segs), None);
    }

    #[test]
    fn file_bytes_into_owned_copies_only_borrowed_bytes() {
        assert_eq!(FileBytes::Borrowed(&[7u8; 3]).into_owned(), vec![7, 7, 7]);
        assert_eq!(FileBytes::Owned(vec![9]).into_owned(), vec![9]);
    }
}
