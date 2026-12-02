//! `store_kernel_info` must run before anything in a boot entry
//! can allocate a page-table page or read the free list.
//!
//! The three production entries are architecture-gated and reach the mapping
//! machinery only through `arch_boot_impl` (which allocates from the boot bump
//! pool) or, on the aarch64 cross-image resume path, `establish_boot_dm`
//! (additive DM leaves on the active root). The mock entry (`arch_boot_test`)
//! deliberately bypasses the store and is therefore not listed here.
//!
//! A source-order pin is the honest instrument for this invariant on the host:
//! the entries themselves cannot be executed in the host test binary (they
//! switch page tables / are `-> !`). A runtime assertion inside
//! `arch_boot_impl` cannot be used: the QEMU bootstrap test kernels call
//! `arch_boot_impl` directly to exercise individual boot stages, so the check
//! cannot tell a production entry from a staged test and would fire on
//! legitimate boots.

const SRC: &str = include_str!("../src/lib.rs");
const BOOTFACE: &str = include_str!("../../kernel-image/src/bootface_common.rs");

/// Slice from `marker` to the first column-0 closing brace (function end).
fn fn_body_in(src: &'static str, marker: &str) -> &'static str {
    let start = src
        .find(marker)
        .unwrap_or_else(|| panic!("M4 pin: entry marker not found: {marker}"));
    let rest = &src[start..];
    let end = rest
        .find("\n}\n")
        .unwrap_or_else(|| panic!("M4 pin: function body end not found after: {marker}"));
    &rest[..end + 1]
}

fn fn_body(marker: &str) -> &'static str {
    fn_body_in(SRC, marker)
}

#[test]
fn kernel_entries_store_before_any_page_allocation() {
    // The three direct `arch_boot` entries now delegate to one generic
    // `arch_boot_finish` helper; pin the ordering in the helper, then check
    // that every entry actually calls it.
    // The three additive-resume bodies share the generic `resume_additive`
    // (same pattern as `arch_boot_finish`); the store-before-alloc ordering is
    // pinned there once, and each entry must still route through its helper.
    let entries: &[(&str, &str)] = &[
        ("fn arch_boot_finish", "arch_boot_impl"),
        ("fn resume_additive", "establish_boot_dm"),
        // The three delegates must not regain their own store calls: the
        // ordering contract lives in `resume_additive` alone.
        (
            "#[cfg(all(not(feature = \"mock\"), target_arch = \"aarch64\"))]\npub fn arch_boot_resume_high_half",
            "resume_additive::<",
        ),
        (
            "#[cfg(all(not(feature = \"mock\"), target_arch = \"x86_64\"))]\nfn resume_after_v1_decode",
            "resume_additive::<",
        ),
        (
            "#[cfg(all(not(feature = \"mock\"), target_arch = \"riscv64\"))]\nfn resume_after_v1_decode",
            "resume_additive::<",
        ),
    ];

    for (marker, alloc_site) in entries {
        let body = fn_body(marker);
        let alloc = body.find(alloc_site).unwrap_or_else(|| {
            panic!("M4 pin: {marker} no longer reaches {alloc_site} (update the pin)")
        });
        // Delegate shells route through `resume_additive`/`arch_boot_finish`
        // and carry no store of their own — their ordering contract is pinned
        // inside the helpers above. Helper bodies must hold store < alloc.
        if marker.contains("fn arch_boot_finish") || marker.contains("fn resume_additive") {
            let store = body
                .find("store_boot_report(")
                .or_else(|| body.find("store_kernel_info("))
                .unwrap_or_else(|| {
                    panic!("M4 pin: {marker} never calls store_boot_report/store_kernel_info")
                });
            assert!(
                store < alloc,
                "M4 pin: {marker} reaches {alloc_site} before the .bss store \
                 (deep copy must precede the first page allocation)"
            );
            // I4: the direct-core receiver validates before it builds any
            // table. Pin the calls *and* their position relative to the store.
            if marker.contains("fn arch_boot_finish") {
                let validate = body.find("validate_before_tables(").unwrap_or_else(|| {
                    panic!("M4 pin: {marker} no longer calls validate_before_tables")
                });
                let post = body.find("check_boot_postconditions(").unwrap_or_else(|| {
                    panic!("M4 pin: {marker} no longer calls check_boot_postconditions")
                });
                assert!(
                    validate < store && post < store,
                    "M4 pin: {marker} stores before validate_before_tables/\
                     check_boot_postconditions (invalid layout would reach the tables)"
                );
                let authority = body.find("authority_has_source_record(").unwrap_or_else(|| {
                    panic!("M4 pin: {marker} no longer checks authority_has_source_record")
                });
                assert!(
                    authority < store,
                    "M4 pin: {marker} stores before authority_has_source_record \
                     (authority binding must be checked before the snapshot is published)"
                );
            }
        }
    }

    // R2 (refute): pin the v1 resume sequence's ordering — decode → validate →
    // resume the boot region → delegate. The registration before the delegate
    // is what makes the fallback allocator dead code on the resume legs.
    {
        let body = fn_body("pub fn arch_boot_resume_v1");
        let validate = body
            .find("validate_requiring_sources(")
            .unwrap_or_else(|| panic!("M4 pin: arch_boot_resume_v1 never validates (update the pin)"));
        let post = body
            .find("check_boot_postconditions(")
            .unwrap_or_else(|| panic!("M4 pin: arch_boot_resume_v1 never checks postconditions"));
        let resume_reg = body
            .find("resume_boot_pt_alloc(")
            .unwrap_or_else(|| panic!("M4 pin: arch_boot_resume_v1 never calls resume_boot_pt_alloc"));
        let delegate = body
            .find("resume_after_v1_decode(")
            .unwrap_or_else(|| panic!("M4 pin: arch_boot_resume_v1 never delegates (update the pin)"));
        assert!(
            validate < post && post < resume_reg && resume_reg < delegate,
            "M4 pin: arch_boot_resume_v1 sequence drift — expected validate < \
             check_boot_postconditions < resume_boot_pt_alloc < resume_after_v1_decode"
        );
    }

    // I4 at the common end point: kmain re-runs both checks on the stored
    // copy before the first consumer (the early console).
    {
        let body = fn_body("pub fn kmain");
        let validate = body
            .find("validate_requiring_sources(")
            .unwrap_or_else(|| panic!("M4 pin: kmain never validates (update the pin)"));
        let post = body
            .find("check_boot_postconditions(")
            .unwrap_or_else(|| panic!("M4 pin: kmain never checks postconditions"));
        let consume = body
            .find("Console::init()")
            .unwrap_or_else(|| panic!("M4 pin: kmain does not initialize the early console"));
        assert!(
            validate < post && post < consume,
            "M4 pin: kmain must validate and check postconditions before Console::init"
        );
    }

    // The direct-core sender validates the report before handing it to
    // `arch_boot`; keep that ordering pinned at the sender.
    {
        let body = fn_body_in(BOOTFACE, "pub(crate) fn run_self_boot");
        let validate = body
            .find("validate_requiring_sources(")
            .unwrap_or_else(|| panic!("M4 pin: run_self_boot never validates (update the pin)"));
        let boot = body
            .find("arch_boot(")
            .unwrap_or_else(|| panic!("M4 pin: run_self_boot never calls arch_boot"));
        assert!(
            validate < boot,
            "M4 pin: run_self_boot must validate before arch_boot"
        );
    }

    // Every direct entry must route through the helper; a future arch_boot
    // that bypasses it would evade the ordering pin above.
    for arch in ["x86_64", "aarch64", "riscv64"] {
        let marker = format!(
            "#[cfg(all(not(feature = \"mock\"), target_arch = \"{arch}\"))]\npub fn arch_boot"
        );
        let body = fn_body(&marker);
        assert!(
            body.contains("arch_boot_finish::<"),
            "M4 pin: {arch} arch_boot no longer calls arch_boot_finish"
        );
    }
}
