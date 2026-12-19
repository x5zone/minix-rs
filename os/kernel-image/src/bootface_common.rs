//! Helpers shared by the two self-boot faces (`bootface.rs` / `bootface_a64.rs`).
//!
//! The functions below and the module-name pool are architecture-neutral and
//! identical in both faces. The shared flow lives in [`run_self_boot`]; anything
//! whose value is genuinely per-arch (DRAM base, kernel bases, DTB placement,
//! bump pool bounds) arrives as [`SelfBootParams`], and the `say` callback
//! stays in each shell because its console implementation differs by arch.

use minix_boot::{
    BootModule, DTB, DtbMemoryMap, MemoryRegion, NR_BOOT_MODULES, PlatformDescSource,
};
use minix_types::{PhysBytes, VirBytes};

/// The direct-boot face keeps its sender-side `BootStorage` on the boot
/// stack; keep the footprint bounded so a capacity increase does not silently
/// overflow the boot stack.
const _: () = assert!(core::mem::size_of::<minix_boot::BootStorage>() <= 16 * 1024);

/// `place_modules` writes `NR_BOOT_MODULES` slots; the storage's module
/// partition must be at least that wide. Without this, a capacity mismatch
/// becomes a boot-time panic instead of a compile error.
const _: () = assert!(minix_boot::WIRE_MODULE_CAP >= NR_BOOT_MODULES);

use boot_shim::opensbi_helpers::BootFileTable;

/// Write a 16-digit lowercase hex value through the face's `say` callback.
/// The implementation is architecture-neutral and lives once for both faces.
pub(crate) fn write_hex<S: Fn(&str)>(say: &S, v: u64) {
    const HEX: &[u8; 16] = b"0123456789abcdef";
    let mut buf = [0u8; 16];
    let mut i = 0;
    while i < 16 {
        buf[i] = HEX[((v >> ((15 - i) * 4)) & 0xf) as usize];
        i += 1;
    }
    // Hex literals are always ASCII.
    say(core::str::from_utf8(&buf).unwrap_or(""));
}

/// Image span shared by both self-boot faces (and checked by the linker
/// scripts' 2 MiB closure ASSERT). Keeping one copy removes the drift surface
/// between the riscv64 and aarch64 faces.
pub(crate) const KERN_SIZE: u64 = 0x40_0000;

/// Fixed module-name slot width (16 B; the kernel's `store_kernel_info`
/// truncates at the same 15-byte bound).
pub(crate) const NAME_SLOT: usize = 16;

/// Page-table bump area width (1 MiB, 256 pages); both faces use the same
/// order of magnitude and take an explicit halt arm on exhaustion.
pub(crate) const PT_BUMP_PAGES: usize = 256;

/// One NUL-padded name slot. Const-evaluated so the final table is pure
/// bytes: under the satp=0 physical view only literals materialised at the
/// call site are safe to dereference, and a `&str` fat pointer stored in the
/// table would be one more baked pointer.
const fn name_slot(name: &str) -> [u8; NAME_SLOT] {
    let mut slot = [0u8; NAME_SLOT];
    let bytes = name.as_bytes();
    let mut i = 0;
    while i < bytes.len() && i + 1 < NAME_SLOT {
        slot[i] = bytes[i];
        i += 1;
    }
    slot
}

/// 12 names × 16 B, ordering = C `table.c` = `MODULE_NAMES`.
///
/// Built from the contract list itself, so the pool has no hand-written
/// second copy to drift. The byte pool remains pure data (no fat pointers).
const fn build_name_pool() -> [[u8; NAME_SLOT]; NR_BOOT_MODULES] {
    let mut pool = [[0u8; NAME_SLOT]; NR_BOOT_MODULES];
    let mut i = 0;
    while i < NR_BOOT_MODULES {
        pool[i] = name_slot(boot_shim::loader::MODULE_NAMES[i]);
        i += 1;
    }
    pool
}

pub(crate) const NAME_POOL: [[u8; NAME_SLOT]; NR_BOOT_MODULES] = build_name_pool();

/// Compile-time byte-for-byte check of the pool against the contract list
/// (`MODULE_NAMES`). Both boot faces are absent from the host build, so the
/// real per-arch build is the only guard that can trip; the longest name
/// (`memory`, 6 bytes) never reaches the 15-byte truncation bound.
const _: () = {
    let mut i = 0;
    while i < NR_BOOT_MODULES {
        let want = boot_shim::loader::MODULE_NAMES[i].as_bytes();
        let got = &NAME_POOL[i];
        assert!(want.len() < NAME_SLOT, "module name exceeds NAME_SLOT");
        let mut j = 0;
        while j < want.len() {
            assert!(got[j] == want[j], "NAME_POOL order drifts from MODULE_NAMES");
            j += 1;
        }
        assert!(got[want.len()] == 0, "NAME_POOL slot not NUL-terminated");
        i += 1;
    }
};

/// Big-endian cell (4 or 8 bytes) as an address value.
pub(crate) fn be_cell(bytes: &[u8]) -> Option<u64> {
    match bytes.len() {
        4 => Some(u32::from_be_bytes(bytes.try_into().ok()?) as u64),
        8 => Some(u64::from_be_bytes(bytes.try_into().ok()?)),
        _ => None,
    }
}

/// The DTB `/chosen` table address is accepted only after the host-tested
/// alignment/range gate; the bin itself is `test = false`.
pub(crate) use kernel_image_gates::select_boot_table;

/// Magic gate: read one `u64` at `pa` and compare it with the
/// `BootFileTable` signature. `select_boot_table` already rejected a
/// misaligned or out-of-DRAM address, so this read cannot trap.
pub(crate) fn table_magic_ok(pa: u64) -> bool {
    // SAFETY: `select_boot_table` guarantees the whole `BootFileTable`
    // (including this u64) is 8-byte aligned and inside DTB-reported DRAM;
    // boot is single-hart.
    unsafe {
        (pa as *const u64).read_volatile() == boot_shim::opensbi_helpers::boot_file_table_magic()
    }
}

/// `/chosen`'s `opensbi,boot-file-table` property as a physical address
/// (big-endian 4/8-byte cell). Lookup walks `all_nodes` instead of
/// `find_node`: fdt 0.1.5's `find_node` misses the node in blobs rebuilt by
/// the QEMU `-kernel` path, while `all_nodes` sees it.
pub(crate) fn fdt_table_pa(fdt: &fdt::Fdt<'_>) -> Option<u64> {
    let chosen = fdt
        .all_nodes()
        .find(|n| n.name.split('@').next() == Some("chosen"))?;
    let prop = chosen.property("opensbi,boot-file-table")?;
    be_cell(prop.value)
}

/// Trim all trailing NUL padding from a DTB string property cell.
fn trim_trailing_nuls(mut value: &[u8]) -> &[u8] {
    while value.last() == Some(&0) {
        value = &value[..value.len() - 1];
    }
    value
}

/// `/chosen`'s `bootargs` string, via `all_nodes` for the same reason
/// (the crate's `chosen()` helper panics when `find_node` misses the node).
pub(crate) fn fdt_bootargs<'a>(fdt: &fdt::Fdt<'a>) -> Option<&'a str> {
    let chosen = fdt
        .all_nodes()
        .find(|n| n.name.split('@').next() == Some("chosen"))?;
    let prop = chosen.property("bootargs")?;
    // DTB strings are NUL-terminated; a property cell may carry trailing NUL
    // padding. Trim every trailing NUL so the boot-args view never exposes one
    // to the parameter parser (a lone trailing NUL would survive strip_suffix).
    let value = trim_trailing_nuls(prop.value);
    core::str::from_utf8(value).ok()
}

/// DTB source bound shared by both self-boot faces (rejects overflow, a
/// non-identity VA, and a blob overlapping the kernel image).
///
/// Implemented in the `kernel_image_gates` lib target so the host test suite
/// can mutation-test it (this bin is `test = false`).
pub(crate) use kernel_image_gates::dtb_bounded;

/// The three physical addresses `place_modules` needs from the caller.
///
/// A struct rather than three adjacent bare `u64` parameters keeps the
/// roles explicit: swapping the name-pool address with a bump bound is a
/// type error instead of a plausible-but-wrong placement.
#[derive(Debug, Clone, Copy)]
pub(crate) struct PlacementPool {
    /// Physical base of the 12 × 16 B module-name landing pool.
    pub names: u64,
    /// First byte of the caller's bump region.
    pub bump_start: u64,
    /// One past the last byte of the caller's bump region.
    pub bump_end: u64,
    /// Kernel image physical span `[kern_start, kern_end)`. Module pages must
    /// stay outside it; without this relation a too-low pool base could hand
    /// out a page inside a running image.
    pub kern_start: u64,
    pub kern_end: u64,
}

/// Consume the first `NR_BOOT_MODULES` table entries at their contract
/// positions and copy the sources into the caller's bump pages.
///
/// Both self-boot faces use the exact same gates (position, basename, source
/// width, bump-pool disjointness, pool exhaustion); only the bump allocator,
/// pool addresses and console differ, so they arrive as a [`PlacementPool`]
/// plus callbacks. `module_table` is the caller's exclusive
/// landing array.
pub(crate) fn place_modules<B, S>(
    table: &BootFileTable,
    memmap: &[MemoryRegion],
    pool: PlacementPool,
    module_table: &mut [BootModule],
    mut bump_alloc_pages: B,
    say: S,
) -> Option<()>
where
    B: FnMut(usize) -> Option<u64>,
    S: Fn(&str),
{
    assert!(
        module_table.len() >= NR_BOOT_MODULES,
        "place_modules: module table has {} slots, need {NR_BOOT_MODULES}",
        module_table.len()
    );
    let entries = table.valid_entries();
    if !kernel_image_gates::module_table_ok(entries.len(), NR_BOOT_MODULES) {
        say("  table holds 0x");
        write_hex(&say, entries.len() as u64);
        say(" entries, kernel contract needs 0x");
        write_hex(&say, NR_BOOT_MODULES as u64);
        say("\n");
        return None;
    }
    for i in 0..NR_BOOT_MODULES {
        let entry = &entries[i];
        // Gates live in `kernel_image_gates::module_gate` (host-testable);
        // this loop only prints and allocates.
        if kernel_image_gates::module_source_overlaps_kernel(
            entry.phys_addr,
            entry.len,
            pool.kern_start,
            pool.kern_end,
        ) {
            say("  module source overlaps kernel image\n");
            return None;
        }
        let reject = kernel_image_gates::module_gate(
            &NAME_POOL[i],
            kernel_image_gates::ModuleCandidate {
                path: &entry.path,
                phys_addr: entry.phys_addr,
                len: entry.len,
            },
            memmap,
            pool.bump_start,
            pool.bump_end,
        );
        if let Some(reason) = reject {
            say("  module slot 0x");
            write_hex(&say, i as u64);
            match reason {
                kernel_image_gates::ModuleReject::BasenameMismatch => {
                    say(" path basename mismatches contract order\n")
                }
                kernel_image_gates::ModuleReject::ZeroLength => say(" length 0\n"),
                kernel_image_gates::ModuleReject::SourceOutsideMemmap => {
                    say(" source 0x");
                    write_hex(&say, entry.phys_addr);
                    say("+0x");
                    write_hex(&say, entry.len);
                    say(" escapes memmap\n");
                }
                kernel_image_gates::ModuleReject::SourceOverlapsBump => {
                    say(" source overlaps bump pool\n")
                }
            }
            return None;
        }
        let len = entry.len as usize;
        let pages = len.div_ceil(4096);
        let dest = bump_alloc_pages(pages)?;
        // The pool was supposed to sit clear of the kernel image; assert it
        // on every take rather than trusting the constant relation alone.
        assert!(
            kernel_image_gates::module_dest_ok(dest, pages as u64, pool.kern_start, pool.kern_end),
            "place_modules: module page overlaps the kernel image (dest=0x{dest:x}, pages={pages}, kernel=[0x{:x}, 0x{:x}))",
            pool.kern_start,
            pool.kern_end
        );
        // SAFETY: the source passed the full-width memmap gate and does not
        // overlap the bump pool; `dest` is exclusive bump space and the copy
        // length is within both ranges.
        unsafe {
            core::ptr::copy_nonoverlapping(entry.phys_addr as *const u8, dest as *mut u8, len);
            core::ptr::write_bytes((dest as *mut u8).add(len), 0, pages * 4096 - len);
        }
        let slot = pool.names + (i as u64) * NAME_SLOT as u64;
        // SAFETY: source = the NAME_POOL byte cells; destination = slot i
        // inside the exclusive name pool (i < 12 => offset < 192).
        unsafe {
            core::ptr::copy_nonoverlapping(NAME_POOL[i].as_ptr(), slot as *mut u8, NAME_SLOT);
        }
        let n = NAME_POOL[i]
            .iter()
            .position(|&b| b == 0)
            .unwrap_or(NAME_SLOT);
        let landed: &'static str = unsafe {
            // SAFETY: ASCII literal bytes, backed by the caller's exclusive
            // physical name pool.
            core::str::from_utf8_unchecked(core::slice::from_raw_parts(slot as *const u8, n))
        };
        module_table[i] = BootModule {
            name: landed,
            start: minix_types::PhysBytes(dest),
            len,
        };
    }
    Some(())
}

/// Per-arch constants and entry arguments consumed by [`run_self_boot`].
pub(crate) struct SelfBootParams {
    /// Physical address of the firmware DTB.
    pub dtb_pa: u64,
    /// Lower bound of DRAM; the DTB and table bounds start here.
    pub dram_base: u64,
    /// Upper bound of DRAM for the board this face boots on.
    pub dram_end: u64,
    /// Reserved-area trim passed to `DtbMemoryMap` (`KERN_PHYS_BASE` on the
    /// riscv leg; `0` on the aarch64 leg, where the firmware has no resident
    /// region).
    pub fw_end: u64,
    /// Physical base of the kernel image.
    pub kern_phys_base: u64,
    /// Link-time high-half base of the kernel image.
    pub kern_virt_base: u64,
    /// Kernel image span (the constant reconciled by check-layout L9).
    pub kern_size: u64,
    /// First byte of the caller's bump pool.
    pub bump_start: u64,
    /// One past the last byte of the caller's bump pool.
    pub bump_end: u64,
}

/// The shared self-boot flow: DTB → memmap → table → bump pages → modules →
/// platform source → parameter buffer → `BootReport<'_>` → `arch_boot` (the
/// receiver lands the report and builds `KernelInfo`).
///
/// The two thin faces print their own banner (their console and literal
/// discipline differ) and then call this with their constants. Everything
/// below is architecture-neutral; the bump allocator and console arrive as
/// callbacks so no per-arch value is duplicated here.
///
/// @semantic Shared direct-boot producer flow that builds a validated `BootReport` and hands it to arch boot.
/// @c-anchor [ARCH: FW_PAYLOAD direct-boot shape; Minix3 C has no equivalent self-boot path]
/// @owner `kernel-image` bootface owns the flow; arch-specific face supplies bump/console callbacks.
/// @failure Panics/halt on invalid DTB/table/layout/module/param state (fail-closed before handoff).
/// @test `os/kernel-image` bootface/check-layout paths and QEMU boot smoke (`os/qemu-tests/`)
pub(crate) fn run_self_boot<B, S>(
    params: SelfBootParams,
    mut bump_alloc_pages: B,
    say: S,
) -> !
where
    B: FnMut(usize) -> Option<u64>,
    S: Fn(&str),
{
    // Sender-side semantic storage. It lives on this `-> !` frame; the
    // receiver lands the slices into the kernel's `.bss` before any page
    // table is built, so no `'static` sender view is needed.
    let mut storage = minix_boot::BootStorage::new();

    // Touch the anchor once on the running path so the kernel boot graph is
    // pulled into the link at archive-member granularity (the linker script
    // KEEP is the second safeguard).
    core::hint::black_box(crate::KERNEL_ENTRY_ANCHOR as usize);

    // 1. DTB → memmap. Prove the fixed 40-byte header lies inside DRAM before
    //    reading it; the header's `totalsize` then widens the proof to the
    //    whole blob before any wider slice is built.
    if !minix_boot::dtb_blob_aligned(params.dtb_pa) {
        say("### minix-rs kernel image: DTB pointer not 8-byte aligned — halting\n");
        crate::halt();
    }
    if !dtb_bounded(
        params.dtb_pa,
        40,
        params.dram_base,
        params.dram_end,
        params.kern_phys_base,
        params.kern_size,
    ) {
        say("### minix-rs kernel image: DTB header escapes DRAM bound — halting\n");
        crate::halt();
    }
    // SAFETY: the firmware boot contract places the DTB in identity-mapped
    // RAM; `dtb_bounded` additionally proves the 40-byte header is above
    // `dram_base`, below 4 GiB, and outside the kernel span. Only the
    // magic/length fields are read.
    let head = unsafe { core::slice::from_raw_parts(params.dtb_pa as *const u8, 40) };
    if !kernel_image_gates::dtb_magic_ok(u32::from_be_bytes(head[0..4].try_into().unwrap_or([0; 4]))) {
        say("### minix-rs kernel image: DTB magic bad — halting\n");
        crate::halt();
    }
    let fdt_total_u32 = u32::from_be_bytes(head[4..8].try_into().unwrap_or([0; 4]));
    let fdt_total = fdt_total_u32 as usize;
    if !minix_boot::dtb_len_ok(fdt_total_u32)
        || !dtb_bounded(
            params.dtb_pa,
            fdt_total,
            params.dram_base,
            params.dram_end,
            params.kern_phys_base,
            params.kern_size,
        )
    {
        say("### minix-rs kernel image: DTB blob escapes DRAM bound — halting\n");
        crate::halt();
    }
    // SAFETY: the firmware boot contract places the DTB in identity-mapped
    // RAM; `dtb_bounded` proves the whole block is above `dram_base`, below
    // 4 GiB, and outside the kernel span. The boot face runs before paging is
    // enabled (identity view).
    let fdt_bytes = unsafe { core::slice::from_raw_parts(params.dtb_pa as *const u8, fdt_total) };
    if minix_boot::fdt_layout::validate(params.dtb_pa, fdt_bytes).is_err() {
        say("### minix-rs kernel image: DTB container invalid — halting\n");
        crate::halt();
    }
    let fdt = match fdt::Fdt::new(fdt_bytes) {
        Ok(f) => f,
        Err(_) => {
            say("### minix-rs kernel image: DTB parse failed — halting\n");
            crate::halt();
        }
    };

    // Owned form — the arrays live on this face's stack and
    // are committed into `storage` after the fill stages below; the
    // collector's `'static` tables are not written.
    let owned = match DtbMemoryMap::new(&fdt, params.fw_end).collect_owned() {
        Ok(owned) => owned,
        Err(_) => {
            say("### minix-rs kernel image: DTB memmap rejected — halting\n");
            crate::halt();
        }
    };
    let memmap = owned.free();
    let reserved = owned.reserved();
    let sources = owned.sources();
    if memmap.is_empty() {
        say("### minix-rs kernel image: no usable /memory reg in DTB — halting\n");
        crate::halt();
    }
    say("  memmap regions 0x");
    write_hex(&say, memmap.len() as u64);
    say(" first 0x");
    write_hex(&say, memmap[0].base.0);
    say("+0x");
    write_hex(&say, memmap[0].len as u64);
    say("\n");

    // 2. BootFileTable: the DTB /chosen channel must pass the DRAM bound and
    //    magic gates before it is dereferenced.
    let table_pa = fdt_table_pa(&fdt)
        .and_then(|pa| select_boot_table(memmap, pa, core::mem::size_of::<BootFileTable>() as u64))
        .filter(|pa| table_magic_ok(*pa));
    let Some(table_pa) = table_pa else {
        say("### minix-rs kernel image: no BootFileTable (chosen) — module channel not wired, halting\n");
        crate::halt();
    };
    say("  boot file table pa 0x");
    write_hex(&say, table_pa);
    say("\n");
    // SAFETY: the magic gate ran inside the memmap bound; the table lives in
    // boot-exclusive physical RAM and this face is its first and only reader.
    let table = unsafe { &*(table_pa as *const BootFileTable) };

    // 3. Bump pool: root page → page-table bump area → name pool, in that
    //    order and non-overlapping; module page takes come after.
    let pool_exhaust = "### minix-rs kernel image: bump pool exhausted — halting\n";
    let Some(cur_root) = bump_alloc_pages(1) else {
        say(pool_exhaust);
        crate::halt()
    };
    let root_page = PhysBytes(cur_root);
    let Some(pt_base) = bump_alloc_pages(PT_BUMP_PAGES) else {
        say(pool_exhaust);
        crate::halt()
    };
    let pt_end = pt_base + (PT_BUMP_PAGES as u64) * 4096;
    let Some(names_pool) = bump_alloc_pages(1) else {
        say(pool_exhaust);
        crate::halt()
    };
    minix_kernel::boot_alloc::init_boot_pt_alloc(pt_base, pt_end);
    say("  root 0x");
    write_hex(&say, root_page.0);
    say(" pt bump 0x");
    write_hex(&say, pt_base);
    say("..0x");
    write_hex(&say, pt_end);
    say("\n");

    if !(params.dtb_pa + fdt_total as u64 <= params.bump_start || params.dtb_pa >= params.bump_end) {
        say("### minix-rs kernel image: PANIC — bootface: DTB blob overlaps the bump pool\n");
        crate::halt();
    }
    if !(table_pa + core::mem::size_of::<BootFileTable>() as u64 <= params.bump_start
        || table_pa >= params.bump_end)
    {
        say("### minix-rs kernel image: PANIC — bootface: BootFileTable overlaps the bump pool — module copies would overwrite the table\n");
        crate::halt();
    }
    // 4. 12 modules: basename check, then copy straight into bump pages.
    storage.fill_modules(|module_table| {
        if place_modules(
            table,
            memmap,
            PlacementPool {
                names: names_pool,
                bump_start: params.bump_start,
                bump_end: params.bump_end,
                kern_start: params.kern_phys_base,
                kern_end: params.kern_phys_base + params.kern_size,
            },
            module_table,
            &mut bump_alloc_pages,
            &say,
        )
        .is_none()
        {
            say("### minix-rs kernel image: module placement failed — halting\n");
            crate::halt();
        }
        NR_BOOT_MODULES
    });
    say("  boot modules placed 12\n");

    // 5. Platform descriptor source: the DTB is the sole source. The total
    // was already read and bounds-checked above; reuse it instead of a
    // second unsafe header read.
    storage.fill_platform(|slots| {
        slots[0] = PlatformDescSource::with_optional_len(
            DTB,
            PhysBytes(params.dtb_pa),
            Some(fdt_total_u32),
        );
        1
    });

    // The DTB `/chosen/bootargs` is the direct-boot parameter source.
    storage.fill_param(|out| {
        let input = fdt_bootargs(&fdt).unwrap_or("");
        let stats = minix_boot::normalize_param_buf(input.as_bytes(), out);
        say("  param_buf bytes=");
        write_hex(&say, stats.bytes as u64);
        say(" rejected=");
        write_hex(&say, stats.rejected as u64);
        say(" dropped=");
        write_hex(&say, stats.dropped as u64);
        if stats.bytes > 0 {
            let end = out[..stats.bytes]
                .iter()
                .position(|&byte| byte == 0)
                .unwrap_or(stats.bytes);
            if let Ok(text) = core::str::from_utf8(&out[..end]) {
                say(" first=");
                say(text);
            }
        }
        say("\n");
        stats.bytes
    });

    // 6. BootReport plus the real arch_boot gate (the receiver lands it and
    // builds KernelInfo).
    storage.fill_map_tables(|memmap_slots, reserved_slots| {
        memmap_slots[..memmap.len()].copy_from_slice(memmap);
        reserved_slots[..reserved.len()].copy_from_slice(reserved);
        minix_boot::MapCounts {
            memmap: memmap.len(),
            reserved: reserved.len(),
        }
    });
    storage.fill_source_records(|source_slots| {
        source_slots[..sources.len()].copy_from_slice(sources);
        sources.len()
    });

    // Publish a borrowed view of the filled storage and hand it to the
    // receiver. The receiver deep-copies every slice into its own `.bss` and
    // only then constructs the unique `KernelInfo`.
    let report = storage.report(
        VirBytes(params.kern_virt_base),
        PhysBytes(params.kern_phys_base),
        params.kern_size,
    );
    report.validate_requiring_sources(minix_boot::RamAuthority::DTB);
    say("  calling arch_boot (validate gate)\n");
    minix_kernel::arch_boot(&report, minix_boot::RamAuthority::DTB, root_page)
}

