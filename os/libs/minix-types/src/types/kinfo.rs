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
//! `[ARCH: GET_KINFO payload narrowed to the five fields with in-repo readers;
//! the remaining fields are provided separately by
//! GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES]` — no program in this repository
//! consumes C's full-layout `memmap[]`/`module_list[]`/`param_buf`/
//! `bootstrap_*`; the affected-field list is in doc 01 §3.2.2's annotation
//! (the same list the `KinfoStruct` doc below summarizes).
//! Field order follows the C relative order of the retained fields
//! (`user_sp < nr_procs < nr_tasks < release < version`). `user_sp` is a
//! signed 64-bit `vir_bytes` (`i64`, matching the LP64 widen in
//! `proc_info.rs`), so a value with the high bit set keeps its sign instead
//! of becoming a huge unsigned address.

/// The 32-byte `GET_KINFO` payload: five fields with in-repo readers
/// (`user_sp`/`nr_procs`/`nr_tasks`/`release`/`version`) plus an explicit 4 B
/// tail padding whose zero value is part of the C-visible payload. See §3.2.2.
#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct KinfoStruct {
    /// C: `user_sp` — where the kernel wants the user stack set
    /// (pre_init.c USR_STACKTOP). The Rust wire uses `i64`; its bit pattern
    /// matches C's unsigned `vir_bytes`.
    /// [ARCH: ac_layout compact layout not ported; user_sp fixed to USER_STACK_TOP]
    pub user_sp: i64,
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
        assert_eq!(core::mem::size_of::<KinfoStruct>(), 32);
        assert_eq!(offset_of!(KinfoStruct, user_sp), 0);
        assert_eq!(offset_of!(KinfoStruct, nr_procs), 8);
        assert_eq!(offset_of!(KinfoStruct, nr_tasks), 12);
        assert_eq!(offset_of!(KinfoStruct, release), 16);
        assert_eq!(offset_of!(KinfoStruct, version), 22);
    }
}
