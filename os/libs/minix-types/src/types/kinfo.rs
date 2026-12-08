//! `GET_KINFO` kernel-info snapshot — the single Rust authority for the
//! wire layout of the kernel `GET_KINFO` payload.
//!
//! `GET_KINFO` carries the kernel-info snapshot as a struct copy, matching
//! C's `do_getinfo.c` GET_KINFO (`sizeof(kinfo)` from the kernel's `kinfo`),
//! because the IS `kernel` dump reads `release`/`version`/`nr_procs`/
//! `nr_tasks` (`dmp_kernel.c`).
//!
//! Not a mirror of C `struct kinfo` (include/minix/param.h): it is
//! the used-fields subset — the multiboot blobs, `param_buf` and the
//! `kmessages` pointer stay kernel-private.
//!
//! `[ARCH: GET_KINFO payload narrowed to the used-fields subset; the
//! remaining fields are provided separately by
//! GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES]` — no program in this repository
//! consumes C's full-layout `memmap[]`/`module_list[]`/`param_buf`/
//! `bootstrap_*`; the affected-field list is in doc 01 §3.2.2's annotation
//! (the same list the `KinfoStruct` doc below summarizes).
//! Field order preserves C's
//! relative order (freepde_start < user_sp < vir_kern_start < nr_procs <
//! nr_tasks < release < version). `vir_bytes` fields are signed 64-bit
//! (`i64`, matching the LP64 widen in `proc_info.rs`), so a value with the
//! high bit set keeps its sign instead of becoming a huge unsigned address.

/// The 48-byte `GET_KINFO` payload: five fields with in-repo readers
/// (`user_sp`/`nr_procs`/`nr_tasks`/`release`/`version`), `vir_kern_start`
/// (produced here, read only by the C-side VM — not a Rust reader), the
/// `freepde_start` C-layout
/// placeholder, and 4 B alignment padding. See the chapter's §3.2.2.
#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct KinfoStruct {
    /// C: `freepde_start` — lowest PDE unused by the kernel mapping
    /// (pre_init.c).
    pub freepde_start: i64,
    /// C: `user_sp` — where the kernel wants the user stack set
    /// (pre_init.c USR_STACKTOP).
    pub user_sp: i64,
    /// C: `vir_kern_start` — kernel address space start (pre_init.c). Signed
    /// like every `vir_bytes` field here: a high-bit address keeps its sign.
    pub vir_kern_start: i64,
    /// C: `nr_procs` — number of user processes.
    pub nr_procs: i32,
    /// C: `nr_tasks` — number of kernel tasks.
    pub nr_tasks: i32,
    /// C: `release[6]` — kernel release number (config.h OS_RELEASE).
    pub release: [u8; 6],
    /// C: `version[6]` — kernel version number.
    pub version: [u8; 6],
    /// Padding to align the struct to 8 bytes.
    pub _padding: [u8; 4],
}

#[cfg(test)]
mod tests {
    use super::*;
    use core::mem::offset_of;

    /// Wire layout frozen: field order preserves C kinfo relative order.
    #[test]
    fn test_kinfo_layout_frozen() {
        assert_eq!(core::mem::size_of::<KinfoStruct>(), 48);
        assert_eq!(offset_of!(KinfoStruct, freepde_start), 0);
        assert_eq!(offset_of!(KinfoStruct, user_sp), 8);
        assert_eq!(offset_of!(KinfoStruct, vir_kern_start), 16);
        assert_eq!(offset_of!(KinfoStruct, nr_procs), 24);
        assert_eq!(offset_of!(KinfoStruct, nr_tasks), 28);
        assert_eq!(offset_of!(KinfoStruct, release), 32);
        assert_eq!(offset_of!(KinfoStruct, version), 38);
    }
}
