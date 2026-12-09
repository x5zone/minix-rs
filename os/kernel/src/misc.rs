//! Miscellaneous and unported system calls: getinfo, trace, update, profile.
//!
//! # Minix3 C Source Mapping
//!
//! - `do_getinfo.c` — SYS_GETINFO
//! - `do_trace.c` — SYS_TRACE
//! - `do_update.c` — SYS_UPDATE
//! - `do_sprofile.c` — SYS_SPROF
//!
//! # Design Decisions
//!
//! - GETINFO sub-requests are typed: `GetInfoRequest` replaces the raw numbers.
//! - Unrecognized call numbers return `BadCall`, matching C's `EBADREQUEST` for
//!   a NULL vector entry (C has no `do_unused`).
//! - `SYS_TRACE` is implemented in `dispatch_trace`; `T_GETINS`/`T_SETINS`/
//!   `T_GETDATA`/`T_SETDATA` copy through `data_copy_vmcheck`.

use core::sync::atomic::{AtomicBool, AtomicU64, Ordering};
use minix_plat::NR_IRQ_VECTORS;
use minix_platform::PlatformDesc;
use minix_types::{BootImageStruct, IrqHookStruct, KinfoStruct, PrivInfoStruct, ProcInfoStruct};
use minix_types::{
    Endpoint, MessKrnLsysSysGetwhoami, MessLsysKrnSysGetinfo, MessLsysKrnSysTrace, Message,
    VirBytes, strlcpy_fixed,
};

use crate::clock::ClockState;
use crate::cross_space::{data_copy_vmcheck, write_to_process_vmcheck};
use crate::irq_manager::IrqHookContext;
use crate::kpriv::PrivTable;
#[cfg(test)]
use crate::proc::NR_BOOT_MODULES;
use crate::proc::{
    BOOT_MODULE_PROC_NRS, CpuId, KProcess, MiscFlagsBits, NR_BOOT_PROCS, PROC_NAME_LEN, ProcNr,
    RtsFlagsBits,
};
use crate::proc_table::{NR_PROCS, NR_TASKS, ProcessTable};
use crate::syscall::{KcallResult, Syscall};
use crate::vm::{AddressRef, CrossSpaceResult};
use minix_arch::cpu_identity::{CpuIdentity, X86Vendor};
use minix_plat::IrqAction;

// ── Minix3 error codes ──
// Centralized in `crate::errno` to prevent value drift; the values must
// match Minix3's errno table (EBUSY=16, ENOSYS=78).
use crate::errno::*;

// ── GETINFO request types ──

/// GETINFO sub-request types.
///
/// C: `GET_*` macros — com.h.
///
/// Only includes the 19 sub-requests that C `do_getinfo` actually handles
/// (do_getinfo.c). Macros defined but NOT handled by C —
/// `GET_KADDRESSES=9`, `GET_SCHEDINFO=10`, `GET_LOCKTIMING=13`,
/// `GET_BIOSBUFFER=14`, and undefined value `7` — fall through to C's
/// `default: return EINVAL`. Rust replicates this: values not in the enum
/// yield `TryFrom::Err`, and `dispatch_getinfo` returns `EINVAL`.
///
/// **IPC protocol constraint**: the `#[repr(i32)]` values MUST match the
/// C macro values exactly. User-space libraries (libsys) pass these as
/// raw integers in `m_lsis_krn_sys_getinfo.request`. A mismatch would
/// cause the wrong data to be returned or EINVAL for valid requests.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum GetInfoRequest {
    /// Kernel information structure. C: `GET_KINFO = 0` (com.h)
    KInfo = 0,
    /// System boot image table. C: `GET_IMAGE = 1` (com.h)
    Image = 1,
    /// Entire kernel process table. C: `GET_PROCTAB = 2` (com.h)
    ProcTab = 2,
    /// Randomness buffer (all bins). C: `GET_RANDOMNESS = 3` (com.h)
    Randomness = 3,
    /// Boot monitor parameters. C: `GET_MONPARAMS = 4` (com.h)
    MonParams = 4,
    /// Kernel message ring. C: com.h leaves slot 7 unassigned; this
    /// is the new arm (chapter 04 §4.1, taking an unused slot; the number is
    /// documented in kmess.rs).
    KMessages = 7,
    /// IRQ hook table. C: `GET_IRQHOOKS = 6` (com.h)
    IrqHooks = 6,
    /// Kernel privilege table. C: `GET_PRIVTAB = 8` (com.h)
    PrivTab = 8,
    /// Single process slot. C: `GET_PROC = 11` (com.h)
    Proc = 11,
    /// Machine information. C: `GET_MACHINE = 12` (com.h)
    Machine = 12,
    /// Load average information. C: `GET_LOADINFO = 15` (com.h)
    LoadInfo = 15,
    /// IRQ active masks. C: `GET_IRQACTIDS = 16` (com.h)
    IrqActids = 16,
    /// Single privilege structure. C: `GET_PRIV = 17` (com.h)
    Priv = 17,
    /// System HZ value. C: `GET_HZ = 18` (com.h)
    Hz = 18,
    /// Own name, endpoint, and privileges. C: `GET_WHOAMI = 19` (com.h)
    WhoAmI = 19,
    /// One randomness bin (by index). C: `GET_RANDOMNESS_BIN = 20` (com.h)
    RandomnessBin = 20,
    /// Cumulative idle TSC. C: `GET_IDLETSC = 21` (com.h)
    IdleTsc = 21,
    /// Per-CPU information. C: `GET_CPUINFO = 23` (com.h)
    CpuInfo = 23,
    /// General process registers. C: `GET_REGS = 24` (com.h)
    Regs = 24,
    /// Per-state CPU ticks. C: `GET_CPUTICKS = 25` (com.h)
    CpuTicks = 25,
}

impl TryFrom<i32> for GetInfoRequest {
    type Error = ();

    fn try_from(value: i32) -> Result<Self, Self::Error> {
        match value {
            0 => Ok(Self::KInfo),
            1 => Ok(Self::Image),
            2 => Ok(Self::ProcTab),
            3 => Ok(Self::Randomness),
            4 => Ok(Self::MonParams),
            6 => Ok(Self::IrqHooks),
            7 => Ok(Self::KMessages),
            8 => Ok(Self::PrivTab),
            11 => Ok(Self::Proc),
            12 => Ok(Self::Machine),
            15 => Ok(Self::LoadInfo),
            16 => Ok(Self::IrqActids),
            17 => Ok(Self::Priv),
            18 => Ok(Self::Hz),
            19 => Ok(Self::WhoAmI),
            20 => Ok(Self::RandomnessBin),
            21 => Ok(Self::IdleTsc),
            23 => Ok(Self::CpuInfo),
            24 => Ok(Self::Regs),
            25 => Ok(Self::CpuTicks),
            _ => Err(()),
        }
    }
}

// ── TRACE request types ──

/// TRACE sub-request types.
///
/// C: `T_*` macros — ptrace.h.
///
/// Only includes the 13 sub-requests that C `do_trace` actually handles
/// (do_trace.c). Requests handled by the Process Manager (PM)
/// instead of the kernel — `T_OK=0`, `T_EXIT=8`, `T_ATTACH=9`,
/// `T_SETOPT=105`, `T_GETRANGE=106`, `T_SETRANGE=107` — are NOT in this
/// enum. If they reach the kernel syscall path, they fall through to
/// `TryFrom::Err → EINVAL`, matching C's `default: return(EINVAL)`.
///
/// **IPC protocol constraint**: the `#[repr(i32)]` values MUST match the
/// C `T_*` macro values exactly. User-space `ptrace()` passes these as
/// raw integers in `m_lsis_krn_sys_trace.request`. A mismatch would
/// cause the wrong trace operation to execute.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum TraceRequest {
    /// Stop the process. C: `T_STOP = -1` (ptrace.h)
    Stop = -1,
    /// Return value from instruction space. C: `T_GETINS = PT_READ_I = 1` (ptrace.h)
    GetIns = 1,
    /// Return value from data space. C: `T_GETDATA = PT_READ_D = 2` (ptrace.h)
    GetData = 2,
    /// Set value in instruction space. C: `T_SETINS = PT_WRITE_I = 4` (ptrace.h)
    SetIns = 4,
    /// Set value in data space. C: `T_SETDATA = PT_WRITE_D = 5` (ptrace.h)
    SetData = 5,
    /// Resume execution. C: `T_RESUME = PT_CONTINUE = 7` (ptrace.h)
    Resume = 7,
    /// Detach tracer. C: `T_DETACH = PT_DETACH = 10` (ptrace.h)
    Detach = 10,
    /// Trace system call. C: `T_SYSCALL = PT_SYSCALL = 14` (ptrace.h)
    Syscall = 14,
    /// Read a byte from instruction space (untraced, root-only).
    /// C: `T_READB_INS = 100` (ptrace.h)
    ReadBIns = 100,
    /// Write a byte in instruction space (untraced, root-only).
    /// C: `T_WRITEB_INS = 101` (ptrace.h)
    WriteBIns = 101,
    /// Return value from user process table. C: `T_GETUSER = 102` (ptrace.h)
    GetUser = 102,
    /// Set value in user process table. C: `T_SETUSER = 103` (ptrace.h)
    SetUser = 103,
    /// Set trace bit (single-step). C: `T_STEP = 104` (ptrace.h)
    Step = 104,
}

impl TryFrom<i32> for TraceRequest {
    type Error = ();

    fn try_from(value: i32) -> Result<Self, Self::Error> {
        match value {
            -1 => Ok(Self::Stop),
            1 => Ok(Self::GetIns),
            2 => Ok(Self::GetData),
            4 => Ok(Self::SetIns),
            5 => Ok(Self::SetData),
            7 => Ok(Self::Resume),
            10 => Ok(Self::Detach),
            14 => Ok(Self::Syscall),
            100 => Ok(Self::ReadBIns),
            101 => Ok(Self::WriteBIns),
            102 => Ok(Self::GetUser),
            103 => Ok(Self::SetUser),
            104 => Ok(Self::Step),
            _ => Err(()),
        }
    }
}

// ── Helper ──

/// Read trace fields from a message.
/// C: `m_ptr->m_lsys_krn_sys_trace.*` — uses mess_lsys_krn_sys_trace union member.
///
/// **IMPORTANT**: Do NOT use `msg_m1` for SYS_TRACE. The `mess_lsys_krn_sys_trace`
/// layout (request@0, endpt@4, address@8, data@16) differs from `MessageM1`
/// (m1i1@0, m1i2@4, m1i3@8, m1p1@16). Using `m1.m1i1` for `endpt` reads
/// `request` instead. Always use `msg_trace`.
fn msg_trace(msg: &Message) -> MessLsysKrnSysTrace {
    msg.debug_check_m_type_any(&[Syscall::Trace as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    unsafe { msg.m_u.m_lsys_krn_sys_trace }
}

/// Write the reply `data` field into the trace message.
///
/// C: `m_ptr->m_krn_lsis_sys_trace.data = <value>` — do_trace.c uses the
/// `m_krn_lsis_sys_trace` union member for the reply. In the Rust message
/// union, `m_lsys_krn_sys_trace` and `m_krn_lsis_sys_trace` occupy the same
/// memory (C union semantics). The `data` field is at offset 16 in both
/// layouts, so writing to `m_lsys_krn_sys_trace.data` is equivalent to
/// writing to C's `m_krn_lsis_sys_trace.data`.
///
/// # Safety
///
/// `m_type == SYS_TRACE` guarantees the `m_lsys_krn_sys_trace` variant is
/// active. `#[repr(C)]` union write is sound.
#[inline]
fn write_trace_reply_data(msg: &mut Message, value: i64) {
    // SAFETY: `m_type == SYS_TRACE` guarantees the `m_lsys_krn_sys_trace`
    // variant is active. `#[repr(C)]` union write is sound.
    msg.m_u.m_lsys_krn_sys_trace.data = value;
}

/// Read a `u64` (C `long`) from a `#[repr(C)]` struct at a byte offset.
///
/// Used by `T_GETUSER` to read a word from a `ProcInfoStruct` snapshot at
/// the byte offset specified by `tr_addr`. The caller MUST validate that
/// `offset` is aligned to `size_of::<u64>()` and that
/// `offset + size_of::<u64>() <= size_of::<T>()`.
///
/// # Safety
///
/// The caller guarantees bounds and alignment. The struct is `#[repr(C)]`
/// so the layout is deterministic. `core::ptr::read` (not `read_unaligned`)
/// is sound because the caller checks `tr_addr & (sizeof(long)-1) == 0`
/// before invoking this helper (mirrors C's alignment check at
/// do_trace.c).
fn read_word_at_offset<T>(val: &T, offset: usize) -> u64 {
    let base = val as *const T as *const u8;
    // SAFETY: caller validates `offset` is aligned to `size_of::<u64>()`
    // and within bounds of the struct.
    unsafe {
        let ptr = base.add(offset) as *const u64;
        core::ptr::read(ptr)
    }
}

/// Read getinfo fields from a message.
/// C: `m_ptr->m_lsys_krn_sys_getinfo.*` — uses mess_lsys_krn_sys_getinfo union member.
///
/// **IMPORTANT**: Do NOT use `msg_m1` for SYS_GETINFO. The `mess_lsys_krn_sys_getinfo`
/// layout (request@0, endpt@4, val_ptr@8, val_len@16) differs from `MessageM1`
/// (m1i1@0, m1i2@4, m1i3@8, m1p1@16). Using `m1.m1p1` for `val_ptr` reads
/// `val_len` instead. Always use `msg_getinfo`.
fn msg_getinfo(msg: &Message) -> MessLsysKrnSysGetinfo {
    msg.debug_check_m_type_any(&[Syscall::Getinfo as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    unsafe { msg.m_u.m_lsys_krn_sys_getinfo }
}

// ── GETINFO C-compatible structs ──

/// C: `struct loadinfo` — type.h
/// `_LOAD_HISTORY` = 150 (15 minutes / 6 seconds per slot)
#[repr(C)]
#[derive(Clone, Copy)]
struct LoadInfoStruct {
    /// C: `proc_load_history[_LOAD_HISTORY]` — u16[150]
    proc_load_history: [u16; 150],
    /// C: `proc_last_slot`
    proc_last_slot: u16,
    /// C: `last_clock` — clock_t (u64 on 64-bit)
    last_clock: u64,
}

/// C: `struct machine` — type.h
#[repr(C)]
#[derive(Clone, Copy, Default)]
struct MachineStruct {
    /// C: `processors_count`
    processors_count: u32,
    /// C: `bsp_id`
    bsp_id: u32,
    /// C: `padding`
    padding: i32,
    /// C: `apic_enabled`
    apic_enabled: i32,
    /// C: `acpi_rsdp` — phys_bytes (u64)
    acpi_rsdp: u64,
    /// C: `board_id`
    board_id: u32,
}

/// Wire record for GET_CPUINFO — C: `struct cpu_info` (i386
/// archtypes.h: vendor/family/model/stepping/freq/flags). Same C-ABI
/// convention as the other GetInfo structs in this file (e.g. MachineStruct
/// mirrors the C i386 layout): one canonical kernel-call ABI shape, with the
/// running arch's identity mapped into it by [`From<CpuIdentity>`].
///
/// `Default` is the all-zero record — byte-identical to C's zero-filled
/// `cpu_info[]` slot: an unprobed CPU copies out as zeros, exactly like C.
#[repr(C)]
#[derive(Clone, Copy, Default)]
struct CpuInfoEntry {
    /// C: `vendor` — CPU_VENDOR_INTEL=0 / CPU_VENDOR_AMD=2 /
    /// CPU_VENDOR_UNKNOWN=0xff (i386 archconst.h).
    vendor: u8,
    /// C: `family` — CPUID leaf-1 EAX[11:8], extended by [27:20] when base == 0xF.
    family: u8,
    /// C: `model` — EAX[7:4], extended by [19:16] << 4 when family ∈
    /// {0xF, 0x6} (SDM rule; MINIX3 BUG fix, see
    /// x86_64/cpu_identity.rs::decode_signature).
    model: u8,
    /// C: `stepping` — EAX[3:0].
    stepping: u8,
    /// C: `freq` (MHz). C backfills it during TSC calibration
    /// (arch_clock.c); minix-rs does not calibrate the TSC yet
    /// (x86_64/clock.rs NOTE), so it stays 0 until that lands.
    freq: u32,
    /// C: `flags[2]` — CPUID leaf-1 ECX/EDX feature bits.
    flags: [u32; 2],
}

/// C vendor encodings — i386 archconst.h.
const CPU_VENDOR_INTEL: u8 = 0;
const CPU_VENDOR_AMD: u8 = 2;
const CPU_VENDOR_UNKNOWN: u8 = 0xff;

impl From<CpuIdentity> for CpuInfoEntry {
    fn from(id: CpuIdentity) -> Self {
        match id {
            CpuIdentity::X86(x) => CpuInfoEntry {
                vendor: match x.vendor {
                    X86Vendor::Intel => CPU_VENDOR_INTEL,
                    X86Vendor::Amd => CPU_VENDOR_AMD,
                    X86Vendor::Unknown => CPU_VENDOR_UNKNOWN,
                },
                family: x.family,
                model: x.model,
                stepping: x.stepping,
                freq: 0,
                flags: [x.feature_ecx, x.feature_edx],
            },
            // The wire record carries the C x86 identity shape; ARM MIDR
            // fields (implementer/variant/arch/part/revision) and RISC-V
            // Architecture-specific register values have no counterpart in it, so non-x86 CPUs report
            // CPU_VENDOR_UNKNOWN with zeroed fields. The typed per-arch
            // identity stays available kernel-side via `smp::cpu_identity`.
            CpuIdentity::Arm(_) | CpuIdentity::Riscv(_) => CpuInfoEntry {
                vendor: CPU_VENDOR_UNKNOWN,
                ..Default::default()
            },
        }
    }
}

/// The GET_PROC/GET_PROCTAB snapshot layout
/// (`ProcInfoStruct`) lives in `minix-types::types::proc_info` — one
/// authority shared with the IS/MIB consumers; this module keeps the
/// `KProcess`-reading builder and the chunked copy loops.
///
/// Kernel-side builder for the shared wire snapshot: only the
/// `KProcess`-reading half is kernel-owned, because `KProcess` is, and the
/// target type lives in another crate (no inherent impl possible).
pub fn proc_info_from_kprocess(p: &crate::proc::KProcess) -> ProcInfoStruct {
    {
        use core::sync::atomic::Ordering;
        ProcInfoStruct {
            p_nr: p.p_nr.0,
            p_endpoint: p.p_endpoint.0,
            p_rts_flags: p.p_rts_flags.load(),
            p_misc_flags: p.p_misc_flags.load(),
            p_priority: p.p_sched.priority.load(Ordering::Acquire) as i8,
            p_cpu: p.p_sched.cpu.load(Ordering::Acquire),
            p_quantum_size_ms: p.p_sched.quantum.size_ms.load(Ordering::Acquire),
            p_cpu_time_left: p.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            p_user_time: p.p_time.user_time.load(Ordering::Acquire),
            p_sys_time: p.p_time.sys_time.load(Ordering::Acquire),
            p_cycles: p.p_cycles.total.load(Ordering::Acquire),
            p_pending: p.p_pending.get(),
            p_getfrom_e: p.p_getfrom_e.0,
            p_sendto_e: p.p_sendto_e.0,
            p_name: *p.p_name.as_bytes(),
            p_priv_id: p.priv_id.map(|id| id as i32).unwrap_or(-1),
            _padding: [0; 4],
            // Four extra fields: C's GET_PROCTAB copies the whole
            // `struct proc` (do_getinfo.c), while this row is the narrow
            // variant; these four fields are the only source for the MIB's
            // `l_slptime`/`l_pctcpu`/`mpd_*_cycles` columns
            // (C `mib/proc.c`).
            p_kipc_cycles: p.p_cycles.kipc.load(Ordering::Acquire),
            p_kcall_cycles: p.p_cycles.kcall.load(Ordering::Acquire),
            p_dequeued: p.p_dequeued.load(Ordering::Acquire),
            p_cpuavg: minix_types::CpuAvgSnap {
                ca_base: p.p_cpuavg.ca_base.load(Ordering::Acquire),
                ca_run: p.p_cpuavg.ca_run.load(Ordering::Acquire),
                ca_last: p.p_cpuavg.ca_last.load(Ordering::Acquire),
                ca_avg: p.p_cpuavg.ca_avg.load(Ordering::Acquire),
                _padding: 0,
            },
        }
    }
}

// Like `ProcInfoStruct`, this struct does NOT mirror C's `struct priv`
/// field-by-field. It exposes the user-visible fields that IS/MIB/PM
/// consume:
/// - `s_proc_nr`, `s_id`, `s_flags` — identity/capability
/// - `s_trap_mask`, `s_ipc_to`, `s_k_call_mask` — IPC allowlists
/// - `s_sig_mgr`, `s_notify_pending`, `s_sig_pending` — signals
/// - `s_grant_entries` — grant table
///
/// C: `struct priv` — include/minix/priv.h
//
// PrivInfoStruct/IrqHookStruct/BootImageStruct live in `minix_types::types`
// with a single authority; the kernel-side constructor half is a free
// function here (the target type lives in another crate, so no inherent
// impl is possible). Crate-private: the signature exposes `KPriv`.
/// Build a PrivInfoStruct from a KPriv.
///
/// This is a **wire boundary**: `PrivInfoStruct` keeps the Minix3 raw
/// widths exposed by GET_PRIV/GET_PRIVTAB, so the kernel-side newtypes
/// are encoded here (`to_wire` / `bits`).
fn priv_info_from_kpriv(p: &crate::kpriv::KPriv) -> PrivInfoStruct {
    {
        PrivInfoStruct {
            s_proc_nr: p.identity.s_proc_nr.map(|nr| nr.0).unwrap_or(-1),
            s_id: p.identity.s_id as i32,
            s_flags: p.flags.s_flags.to_wire() as u32,
            s_trap_mask: p.ipc.s_trap_mask.to_wire() as u32,
            s_grant_entries: p.runtime.s_grant_entries,
            s_sig_mgr: p.signals.s_sig_mgr.0,
            s_notify_pending: p.signals.s_notify_pending,
            s_sig_pending: p.signals.s_sig_pending.get(),
            s_ipc_to: p.ipc.s_ipc_to.bits(),
            s_k_call_mask: p.ipc.s_k_call_mask.to_wire(),
        }
    }
}

/// Number of per-state CPU tick counters.
/// C: `#define MINIX_CPUSTATES 5` — const.h. pub(crate): CpuLocal's
/// `tsc_per_state` (tick-1) is sized by it.
pub(crate) const MINIX_CPUSTATES: usize = 5;

// ── C-compatible IRQ hook struct (GET_IRQHOOKS) ──

// IrqHookStruct/BootImageStruct live in `minix_types::types` with a single
// authority — the IS dumps consume the same definition; the hook
// fill in `getinfo_irq_hooks` uses the imported type's own `Default`
// (sentinels irq=-1 / proc_nr_e=NONE live there).

/// Copy a kernel-stack struct to the caller's `val_ptr` via `write_to_process_vmcheck`.
///
/// Implements the C `do_getinfo` common tail (do_getinfo.c): the
/// `val_len` E2BIG check followed by the kernel→user copy. The source is a
/// kernel local read **directly** by virtual address (C's `SELF` source —
/// kernel stack/data VAs live in the higher-half kernel window, outside
/// both Direct Map windows, so DM `virt_to_phys` arithmetic does not apply
/// to them); only the caller's user-space `val_ptr` destination goes
/// through the cross-space page-table walk.
///
/// Returns `OK` on success, `EFAULT` on address error, `VmSuspend` if the
/// caller's destination page is not yet faulted in.
fn copy_struct_to_caller<T>(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    data: &T,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    // C: do_getinfo.c — if val_len > 0 and length > val_len, return E2BIG
    let length = core::mem::size_of::<T>();
    if val_len > 0 && (length as i64) > (val_len as i64) {
        return KcallResult::Ok(E2BIG);
    }
    let caller_endpt = proc_table
        .get(caller_nr)
        .map(|p| p.p_endpoint)
        .expect("copy_struct_to_caller: caller slot must exist");
    let caller_root = proc_table
        .get(caller_nr)
        .map(|p| p.p_seg.phys_root)
        .expect("copy_struct_to_caller: caller slot must exist");
    let proc_root = |pt: &crate::proc_table::ProcessTable, endpt: Endpoint| {
        if endpt == caller_endpt {
            Some(caller_root)
        } else {
            pt.endpoint_to_nr(endpt)
                .and_then(|nr| pt.get(nr))
                .map(|p| p.p_seg.phys_root)
        }
    };
    // SAFETY: `data` points to a live kernel local of `size_of::<T>()`
    // bytes (a `&T` reference), valid for `length` byte reads.
    let src = unsafe { core::slice::from_raw_parts(data as *const T as *const u8, length) };
    let dst = AddressRef::Process {
        endpoint: caller_endpt,
        offset: VirBytes(val_ptr),
    };
    match write_to_process_vmcheck(caller_nr, proc_table, src, dst, proc_root) {
        CrossSpaceResult::Completed(Ok(())) => KcallResult::Ok(OK),
        CrossSpaceResult::Completed(Err(_)) => KcallResult::Ok(EFAULT),
        CrossSpaceResult::Suspended(_) => KcallResult::VmSuspend,
    }
}

/// Build the C-compatible boot image table exposed by GET_IMAGE.
///
/// C: `struct boot_image image[NR_BOOT_PROCS]` — table.c, copied verbatim
/// by do_getinfo.c. The layout follows boot image order: the
/// `NR_TASKS` kernel tasks first (proc_nr -5..-1, no module), then the
/// `NR_BOOT_MODULES` user-space modules in their boot image order
/// (DS, RS, PM, SCHED, VFS, MEM, TTY, MIB, VM, PFS, MFS, INIT — mapping
/// table in 06-proc-init-boot-proc.md §1.4.1).
///
/// Module `i` lands at `image[NR_TASKS + i]` with its C com.h proc number
/// (`BOOT_MODULE_PROC_NRS[i]`); `start_addr`/`len` come from the multiboot
/// module, `endpoint`/`proc_name` from the process table slot.
fn build_boot_image(
    proc_table: &mut crate::proc_table::ProcessTable,
    boot_modules: &[minix_boot::BootModule],
) -> [BootImageStruct; NR_BOOT_PROCS] {
    let mut image = [BootImageStruct::default(); NR_BOOT_PROCS];

    // Kernel tasks (image[0..NR_TASKS]). start_addr/len stay 0 (no module).
    for (i, proc) in proc_table.iter().enumerate() {
        if i >= NR_TASKS {
            break;
        }
        image[i].proc_nr = proc.p_nr.0;
        image[i].endpoint = proc.p_endpoint.0;
        let name_bytes = proc.p_name.as_bytes();
        let copy_len = name_bytes.len().min(PROC_NAME_LEN - 1);
        image[i].proc_name[..copy_len].copy_from_slice(&name_bytes[..copy_len]);
    }

    // Boot modules (image[NR_TASKS + i]), in boot image order.
    for (i, module) in boot_modules.iter().enumerate() {
        let idx = NR_TASKS + i;
        if idx >= image.len() {
            break;
        }
        let nr = BOOT_MODULE_PROC_NRS[i].0;
        image[idx].proc_nr = nr;
        image[idx].start_addr = module.start.0;
        image[idx].len = module.len as u64;
        if let Some(proc) = proc_table.get(crate::proc::ProcNr(nr)) {
            image[idx].endpoint = proc.p_endpoint.0;
            let name_bytes = proc.p_name.as_bytes();
            let copy_len = name_bytes.len().min(PROC_NAME_LEN - 1);
            image[idx].proc_name[..copy_len].copy_from_slice(&name_bytes[..copy_len]);
        }
    }

    image
}

// ── Dispatch functions ──

/// Dispatch SYS_GETINFO.
///
/// C: `do_getinfo()` — do_getinfo.c
///
/// Query kernel information. Various sub-requests return different data.
pub fn dispatch_getinfo(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    priv_table: &PrivTable,
    clock_state: &ClockState,
) -> KcallResult {
    let gi = msg_getinfo(msg);
    // C: do_getinfo.c — extract parameters
    let request = gi.request; // m_lsys_krn_sys_getinfo.request
    let val_ptr = gi.val_ptr; // m_lsys_krn_sys_getinfo.val_ptr
    let val_len = gi.val_len; // m_lsys_krn_sys_getinfo.val_len
    let val_len2_e = gi.val_len2_e; // m_lsys_krn_sys_getinfo.val_len2_e

    let req = match GetInfoRequest::try_from(request) {
        Ok(r) => r,
        Err(()) => return KcallResult::Ok(EINVAL),
    };

    match req {
        GetInfoRequest::WhoAmI => getinfo_whoami(caller_nr, proc_table, msg, priv_table),
        GetInfoRequest::KInfo => getinfo_kinfo(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::Proc => getinfo_proc(caller_nr, proc_table, val_ptr, val_len, val_len2_e),
        GetInfoRequest::ProcTab => getinfo_proc_tab(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::PrivTab => {
            getinfo_priv_tab(caller_nr, proc_table, priv_table, val_ptr, val_len)
        }
        GetInfoRequest::LoadInfo => {
            getinfo_load_info(caller_nr, proc_table, clock_state, val_ptr, val_len)
        }
        GetInfoRequest::Priv => getinfo_priv(
            caller_nr, proc_table, priv_table, val_ptr, val_len, val_len2_e,
        ),
        GetInfoRequest::Regs => getinfo_regs(caller_nr, proc_table, val_ptr, val_len, val_len2_e),
        GetInfoRequest::CpuTicks => {
            getinfo_cpu_ticks(caller_nr, proc_table, val_len2_e, val_ptr, val_len)
        }
        GetInfoRequest::Hz => getinfo_hz(caller_nr, proc_table, clock_state, val_ptr, val_len),
        GetInfoRequest::Machine => getinfo_machine(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::CpuInfo => getinfo_cpu_info(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::IrqActids => getinfo_irq_actids(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::IdleTsc => getinfo_idle_tsc(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::Randomness => getinfo_randomness(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::RandomnessBin => {
            getinfo_randomness_bin(caller_nr, proc_table, val_len2_e, val_ptr, val_len)
        }
        GetInfoRequest::IrqHooks => getinfo_irq_hooks(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::KMessages => {
            crate::kmess::copy_snapshot_to_caller(caller_nr, proc_table, val_ptr, val_len)
        }
        GetInfoRequest::Image => getinfo_image(caller_nr, proc_table, val_ptr, val_len),
        GetInfoRequest::MonParams => getinfo_mon_params(caller_nr, proc_table, val_ptr, val_len),
    }
}

/// GET_WHOAMI — caller's own endpoint/name/priv flags in the reply message.
///
/// C: do_getinfo.c — GET_WHOAMI
/// This is special: it writes directly into the reply message,
/// no data_copy_vmcheck needed.
fn getinfo_whoami(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    priv_table: &PrivTable,
) -> KcallResult {
    let (privflags, initflags) = proc_table
        .get(caller_nr)
        .and_then(|c| c.priv_id)
        .and_then(|pid| priv_table.get(pid))
        // C: do_getinfo.c — `privflags = priv(caller)->s_flags` (u16
        // wire width); to_wire strips the kernel-only extension bits.
        .map(|priv_| {
            (
                priv_.flags.s_flags.to_wire() as i32,
                priv_.init.s_init_flags,
            )
        })
        .unwrap_or((0, 0));

    let mut name_buf = [0u8; 44];
    let src_bytes = proc_table
        .get(caller_nr)
        .map(|c| c.p_name.as_bytes())
        .expect("getinfo_whoami: caller slot must exist");
    let copy_len = src_bytes.len().min(43); // leave room for NUL
    name_buf[..copy_len].copy_from_slice(&src_bytes[..copy_len]);

    // Write reply into the message union
    // SAFETY: `m_type == SYS_GETINFO` with `request == GET_WHOAMI`
    // guarantees the `m_krn_lsys_sys_getwhoami` variant is active.
    // `#[repr(C)]` union write is sound.
    msg.m_u.m_krn_lsys_sys_getwhoami = MessKrnLsysSysGetwhoami {
        endpt: proc_table
            .get(caller_nr)
            .map(|c| c.p_endpoint.get())
            .expect("getinfo_whoami: caller slot must exist"),
        privflags,
        initflags,
        name: name_buf,
    };
    KcallResult::Ok(OK)
}

/// GET_KINFO — kernel info snapshot (struct copy).
///
/// C: `do_getinfo.c` GET_KINFO — copy `sizeof(kinfo)` to the caller
/// (`param.h`). The Rust payload is a [`KinfoStruct`] copy (used-fields
/// subset, minix-types single authority; field order preserves C kinfo
/// relative order).
fn getinfo_kinfo(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    // `freepde_start` has no handoff producer: every producer uses the
    // "none" form, so the report fills the C layout position with 0. The C
    // `freepde_start` consumer served the C VM's borrowed-slot window; the
    // Rust VM does not borrow slots.
    // `user_sp` is the compile-time USER_STACK_TOP constant; `freepde_start`
    // is the zero slot and `vir_kern_start` is the kernel virtual base.
    let info = kinfo_payload(kernel_virt_base_from(crate::kernel_info()));
    #[cfg(test)]
    LAST_KINFO_PAYLOAD.store(info.vir_kern_start, core::sync::atomic::Ordering::Relaxed);
    copy_struct_to_caller(caller_nr, proc_table, &info, val_ptr, val_len)
}

/// Test seam: the `vir_kern_start` field of the last payload
/// [`getinfo_kinfo`] assembled. A test that only re-derives the payload
/// cannot see a broken argument at the call site; recording it here makes the
/// real GET_KINFO arm observable.
#[cfg(test)]
static LAST_KINFO_PAYLOAD: core::sync::atomic::AtomicI64 =
    core::sync::atomic::AtomicI64::new(0);

fn kernel_virt_base_from(info: Option<&crate::KernelInfo>) -> Option<u64> {
    info.map(|ki| ki.kern_virt_base.0)
}

/// `user_sp` is the compile-time `USER_STACK_TOP`; `freepde_start` has no
/// handoff producer in the Rust design and fills the C layout position with
/// 0; `vir_kern_start` is the kernel virtual base.
///
/// With no envelope all three address fields are zero: `vir_kern_start`
/// from the envelope, `user_sp` (constant, still zeroed), `freepde_start`
/// (always placeholder 0); the other fields keep their compiled values.
fn kinfo_payload(kern_virt_base: Option<u64>) -> KinfoStruct {
    let (user_sp, freepde_start, vir_kern_start) = match kern_virt_base {
        Some(base) => (minix_types::USER_STACK_TOP as i64, 0i64, base as i64),
        None => (0, 0, 0),
    };
    KinfoStruct {
        freepde_start,
        user_sp,
        vir_kern_start,
        nr_procs: NR_PROCS as i32,
        nr_tasks: NR_TASKS as i32,
        // C: kinfo.release/version — kernel build identity (OS_RELEASE/OS_VERSION).
        release: strlcpy_fixed::<6>(minix_types::OS_RELEASE),
        version: strlcpy_fixed::<6>(minix_types::OS_VERSION),
        _padding: [0; 4],
    }
}

/// GET_PROC — copy a single process table entry to the caller.
///
/// C: do_getinfo.c — copy single process table entry.
/// C: nr_e = (val_len2_e == SELF) ? caller->p_endpoint : val_len2_e
/// C: if(!isokendpt(nr_e, &nr)) return EINVAL
fn getinfo_proc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
    val_len2_e: i32,
) -> KcallResult {
    let target_ep = if val_len2_e == minix_types::Endpoint::SELF.0 {
        proc_table
            .get(caller_nr)
            .map(|c| c.p_endpoint.0)
            .expect("getinfo: caller slot must exist")
    } else {
        val_len2_e
    };
    let target_nr = match proc_table.endpoint_to_nr(Endpoint(target_ep)) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };
    // Build a snapshot of the KProcess's user-visible fields, then
    // release the proc_table borrow before data_copy_vmcheck borrows
    // caller (caller and proc_table are separate parameters, but
    // building the owned snapshot first keeps the borrow flow clean).
    let info = proc_table
        .get(target_nr)
        .map(proc_info_from_kprocess)
        .unwrap_or_default();
    copy_struct_to_caller(caller_nr, proc_table, &info, val_ptr, val_len)
}

/// GET_PROCTAB — copy the entire process table (chunked per-entry copies).
///
/// C: do_getinfo.c — copy entire process table.
/// NR_PROCS + NR_TASKS entries; each copied separately to avoid
/// a large stack buffer (261 * sizeof(ProcInfoStruct) ≈ 27KB,
/// which would overflow the typical 8-16KB kernel stack).
fn getinfo_proc_tab(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let total = NR_PROCS + NR_TASKS;
    let elem_size = core::mem::size_of::<ProcInfoStruct>();
    let length = total * elem_size;
    if val_len > 0 && (length as i64) > (val_len as i64) {
        return KcallResult::Ok(E2BIG);
    }
    let caller_endpt = proc_table
        .get(caller_nr)
        .map(|c| c.p_endpoint)
        .expect("getinfo: caller slot must exist");
    let caller_root = proc_table
        .get(caller_nr)
        .map(|c| c.p_seg.phys_root)
        .expect("getinfo: caller slot must exist");
    let proc_root = |pt: &crate::proc_table::ProcessTable, endpt: Endpoint| {
        if endpt == caller_endpt {
            Some(caller_root)
        } else {
            pt.endpoint_to_nr(endpt)
                .and_then(|nr| pt.get(nr))
                .map(|p| p.p_seg.phys_root)
        }
    };
    for i in 0..total {
        // Build the snapshot; the proc_table borrow ends here. The kernel
        // local is the copy SOURCE read directly by virtual address (the
        // `copy_struct_to_caller` SELF semantics — a stack address has no
        // DM-window phys translation).
        let info = proc_table
            .get_by_index(i)
            .map(proc_info_from_kprocess)
            .unwrap_or_default();
        // SAFETY: `&info` is a live kernel local of `elem_size` bytes.
        let src = unsafe {
            core::slice::from_raw_parts(&info as *const ProcInfoStruct as *const u8, elem_size)
        };
        let dst = AddressRef::Process {
            endpoint: caller_endpt,
            offset: VirBytes(val_ptr + (i * elem_size) as u64),
        };
        match write_to_process_vmcheck(caller_nr, proc_table, src, dst, proc_root) {
            CrossSpaceResult::Completed(Ok(())) => continue,
            CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
            CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        }
    }
    KcallResult::Ok(OK)
}

/// GET_PRIVTAB — copy the privilege table (chunked per-entry copies).
///
/// C: do_getinfo.c — copy privilege table.
/// NR_SYS_PROCS entries; each copied separately (same chunked
/// approach as GET_PROCTAB to keep stack usage bounded).
fn getinfo_priv_tab(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    priv_table: &PrivTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let total = crate::kpriv::NR_SYS_PROCS;
    let elem_size = core::mem::size_of::<PrivInfoStruct>();
    let length = total * elem_size;
    if val_len > 0 && (length as i64) > (val_len as i64) {
        return KcallResult::Ok(E2BIG);
    }
    let caller_endpt = proc_table
        .get(caller_nr)
        .map(|c| c.p_endpoint)
        .expect("getinfo: caller slot must exist");
    let caller_root = proc_table
        .get(caller_nr)
        .map(|c| c.p_seg.phys_root)
        .expect("getinfo: caller slot must exist");
    let proc_root = |pt: &crate::proc_table::ProcessTable, endpt: Endpoint| {
        if endpt == caller_endpt {
            Some(caller_root)
        } else {
            pt.endpoint_to_nr(endpt)
                .and_then(|nr| pt.get(nr))
                .map(|p| p.p_seg.phys_root)
        }
    };
    for i in 0..total {
        let info = priv_table
            .get(i as crate::kpriv::PrivId)
            .map(priv_info_from_kpriv)
            .unwrap_or_default();
        // Kernel-local source read directly by VA: the snapshot is a kernel
        // local, so `copy_struct_to_caller`'s SELF path reads it without a
        // cross-space walk (the same rule as `getinfo_proc_tab`).
        // SAFETY: `&info` is a live kernel local of `elem_size` bytes.
        let src = unsafe {
            core::slice::from_raw_parts(&info as *const PrivInfoStruct as *const u8, elem_size)
        };
        let dst = AddressRef::Process {
            endpoint: caller_endpt,
            offset: VirBytes(val_ptr + (i * elem_size) as u64),
        };
        match write_to_process_vmcheck(caller_nr, proc_table, src, dst, proc_root) {
            CrossSpaceResult::Completed(Ok(())) => continue,
            CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
            CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        }
    }
    KcallResult::Ok(OK)
}

/// GET_LOADINFO — copy the load-average history window.
///
/// C: do_getinfo.c — copy load info
fn getinfo_load_info(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    clock_state: &ClockState,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let history = clock_state.load_history();
    let mut loadinfo = LoadInfoStruct {
        proc_load_history: [0u16; 150],
        // C copies kloadinfo verbatim: proc_last_slot is the slot the circular
        // history is currently accumulating into.
        proc_last_slot: clock_state.load_last_slot(),
        last_clock: clock_state.uptime(),
    };
    // Copy available history entries (Rust keeps 150; C ABI expects 150).
    let n = history.len().min(150);
    for (i, hist_val) in history.iter().take(n).enumerate() {
        loadinfo.proc_load_history[i] = *hist_val;
    }
    copy_struct_to_caller(caller_nr, proc_table, &loadinfo, val_ptr, val_len)
}

/// GET_PRIV — copy a single privilege structure.
///
/// C: do_getinfo.c — copy single privilege structure.
/// Same endpoint validation as GET_PROC.
fn getinfo_priv(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    priv_table: &PrivTable,
    val_ptr: u64,
    val_len: i32,
    val_len2_e: i32,
) -> KcallResult {
    let target_ep = if val_len2_e == minix_types::Endpoint::SELF.0 {
        proc_table
            .get(caller_nr)
            .map(|c| c.p_endpoint.0)
            .expect("getinfo: caller slot must exist")
    } else {
        val_len2_e
    };
    let target_nr = match proc_table.endpoint_to_nr(Endpoint(target_ep)) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };
    // Resolve process → priv_id → KPriv, then build a snapshot.
    // The chain releases each borrow before the next (priv_id is
    // Copy, so the proc_table borrow ends before priv_table is touched).
    let info = proc_table
        .get(target_nr)
        .and_then(|p| p.priv_id)
        .and_then(|pid| priv_table.get(pid))
        .map(priv_info_from_kpriv)
        .unwrap_or_default();
    copy_struct_to_caller(caller_nr, proc_table, &info, val_ptr, val_len)
}

/// GET_REGS — copy the target's CPU context as raw bytes.
///
/// C: do_getinfo.c — copy general process registers (p_reg).
/// The register state is arch-private (CurrentCpuContext). Expose
/// it as raw bytes, matching C's `sizeof(p->p_reg)` behavior.
fn getinfo_regs(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
    val_len2_e: i32,
) -> KcallResult {
    let target_ep = if val_len2_e == minix_types::Endpoint::SELF.0 {
        proc_table
            .get(caller_nr)
            .map(|c| c.p_endpoint.0)
            .expect("getinfo: caller slot must exist")
    } else {
        val_len2_e
    };
    let target_nr = match proc_table.endpoint_to_nr(Endpoint(target_ep)) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };
    // Extract the virtual address and size of cpu_context before calling
    // data_copy_vmcheck. The process table is a kernel static array living in
    // the higher-half image segment — OUTSIDE both Direct Map windows — so
    // `virt_to_phys` on it yields a bogus physical. Route the copy through
    // `AddressRef::Process` with the caller's page-table root (which maps the kernel
    // higher-half too), so `resolve_physical` walks a real page table to the
    // correct PA.
    let (reg_kva, reg_size) = match proc_table.get(target_nr) {
        Some(p) => {
            let size = core::mem::size_of_val(&p.cpu_context);
            let kva = &p.cpu_context as *const _ as u64;
            (kva, size)
        }
        None => return KcallResult::Ok(EINVAL),
    };
    if val_len > 0 && (reg_size as i64) > (val_len as i64) {
        return KcallResult::Ok(E2BIG);
    }
    let caller_endpt = proc_table
        .get(caller_nr)
        .map(|c| c.p_endpoint)
        .expect("getinfo: caller slot must exist");
    let caller_root = proc_table
        .get(caller_nr)
        .map(|c| c.p_seg.phys_root)
        .expect("getinfo: caller slot must exist");
    let proc_root = |pt: &crate::proc_table::ProcessTable, endpt: Endpoint| {
        if endpt == caller_endpt {
            Some(caller_root)
        } else {
            pt.endpoint_to_nr(endpt)
                .and_then(|nr| pt.get(nr))
                .map(|p| p.p_seg.phys_root)
        }
    };
    let src = AddressRef::Process {
        endpoint: caller_endpt,
        offset: VirBytes(reg_kva),
    };
    let dst = AddressRef::Process {
        endpoint: caller_endpt,
        offset: VirBytes(val_ptr),
    };
    match data_copy_vmcheck(caller_nr, proc_table, src, dst, reg_size, proc_root) {
        CrossSpaceResult::Completed(Ok(())) => KcallResult::Ok(OK),
        CrossSpaceResult::Completed(Err(_)) => KcallResult::Ok(EFAULT),
        CrossSpaceResult::Suspended(_) => KcallResult::VmSuspend,
    }
}

/// GET_CPU_TICKS — per-state CPU tick counters for one CPU.
///
/// C: do_getinfo.c — per-state CPU ticks.
/// val_len2_e is the CPU index, not an endpoint.
/// Cycles per tick: C's `tsc_per_tick[cpu] = cpu_get_freq(cpu) / system_hz`.
///
/// `tsc_per_ms` is cycles per millisecond, so the cycles-per-second value is
/// `tsc_per_ms * 1000`; dividing by the tick rate (`hz` ticks per second)
/// gives cycles per tick. Getting the operand order wrong (multiplying by
/// `hz`, dividing by 1000) yields a value off by `hz^2 / 1000` — it still
/// compiles and every consumer just reports wrong tick counts.
fn tsc_per_tick_from(tsc_per_ms: u64, hz: u32) -> u64 {
    match tsc_per_ms.checked_mul(1000) {
        Some(per_sec) if hz != 0 => per_sec / u64::from(hz),
        _ => 0,
    }
}

fn getinfo_cpu_ticks(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_len2_e: i32,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let cpu = val_len2_e as u32;
    // C: `if (cpu >= CONFIG_MAX_CPUS) return EINVAL`. The Rust equivalent is
    // `minix_types::MAX_CPUS`; a larger bound would answer OK with all-zero
    // ticks where C answers EINVAL.
    if cpu as usize >= minix_types::MAX_CPUS {
        return KcallResult::Ok(EINVAL);
    }
    // C: get_cpu_ticks(cpu, ticks) (arch_clock.c) — ticks[i] =
    // tsc_per_state[cpu][i] / tsc_per_tick[cpu]. The Rust
    // per-CPU accumulator lives in `CpuLocal.tsc_per_state`; the divisor
    // derives from the calibrated TSC rate (TSC_PER_MS cycles/ms) and the
    // configured HZ: cycles-per-tick = TSC_PER_MS * 1000 / HZ.
    let smp = unsafe { crate::try_smp_state() };
    let mut ticks: [u64; MINIX_CPUSTATES] = [0; MINIX_CPUSTATES];
    if let Some(smp) = smp {
        // `cpu` is already below MAX_CPUS; see the guard at the fn top.
        // Read the calibrated rate through the accessor: it falls back to
        // DEFAULT_TSC_PER_MS before calibration runs.
        let tsc_per_ms = crate::clock::effective_tsc_per_ms();
        let tsc_per_tick = tsc_per_tick_from(tsc_per_ms, crate::clock::DEFAULT_HZ);
        if let Some(local) = smp.cpu_local(crate::proc::CpuId::new_unchecked(cpu)) {
            for (i, slot) in ticks.iter_mut().enumerate() {
                if tsc_per_tick > 0 {
                    *slot = local.tsc_per_state[i] / tsc_per_tick;
                }
            }
        }
    }
    copy_struct_to_caller(caller_nr, proc_table, &ticks, val_ptr, val_len)
}

/// GET_HZ — copy the system clock frequency.
///
/// C: do_getinfo.c — copy system_hz
fn getinfo_hz(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    clock_state: &ClockState,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let hz: i32 = clock_state.system_hz();
    copy_struct_to_caller(caller_nr, proc_table, &hz, val_ptr, val_len)
}

/// GET_MACHINE — processor count, BSP id, APIC mode, and ACPI RSDP.
///
/// C: do_getinfo.c — copy machine info
/// SAFETY: BKL is held by kernel_call_dispatch (syscall.rs).
/// try_smp_state() returns None before boot init (e.g. in unit
/// tests); fall back to single-CPU defaults in that case.
/// Build the GET_MACHINE wire record from the three runtime facts.
///
/// Kept separate from `getinfo_machine` so the field policy (x86 APIC mode,
/// ACPI RSDP publication, zero padding) is host-testable without a frozen
/// platform global.
fn machine_record(processors_count: u32, bsp_id: u32, acpi_rsdp: u64) -> MachineStruct {
    #[cfg(target_arch = "x86_64")]
    let apic_enabled = 1i32;
    #[cfg(not(target_arch = "x86_64"))]
    let apic_enabled = 0i32;
    MachineStruct {
        processors_count,
        bsp_id,
        apic_enabled,
        acpi_rsdp,
        ..Default::default()
    }
}

fn getinfo_machine(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let smp = unsafe { crate::try_smp_state() };
    // Publish the same machine facts C's userland reads: CPU count, BSP id,
    // interrupt mode (x86 APIC vs legacy PIC), and ACPI RSDP physical
    // address. The Rust ACPI driver's init gates on `acpi_rsdp != 0` and its
    // PCI bridge scan gates on `apic_enabled` (drivers/power/acpi).
    let acpi_rsdp = minix_platform::platform_desc()
        .arch_misc()
        .acpi_tables
        .unwrap_or(0) as u64;
    let machine = machine_record(
        smp.as_ref().map(|s| s.ncpus()).unwrap_or(1),
        smp.as_ref().map(|s| s.bsp_cpu_id().raw()).unwrap_or(0),
        acpi_rsdp,
    );
    copy_struct_to_caller(caller_nr, proc_table, &machine, val_ptr, val_len)
}

/// GET_CPUINFO — copy the whole cpu_info[] array (unprobed slots zeroed).
///
/// C: do_getinfo.c — copy the whole cpu_info[] array
/// (length = sizeof(cpu_info) = CONFIG_MAX_CPUS × struct cpu_info,
/// including unprobed slots, which C leaves zero-filled).
///
/// The DATA IS PRODUCED by the kernel, mirroring C: smp::cpu_identify()
/// fills the global CPU_INFO table at boot (BSP: bsp_finish_booting
/// Step 0 — C main.c; APs: ap_finish_booting — C arch_smp.c,
/// pending SMP bring-up in 16-smp.md). Unprobed slots convert to the
/// all-zero record (C zero-fill behavior); see CpuInfoEntry for the
/// wire layout and the non-x86 mapping note.
fn getinfo_cpu_info(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let mut cpuinfo = [CpuInfoEntry::default(); crate::smp::MAX_CPUS];
    for (slot, entry) in cpuinfo.iter_mut().enumerate() {
        // SAFETY: CpuId::new_unchecked contract (id < MAX_CPUS) holds —
        // `slot` ranges over 0..MAX_CPUS.
        let cpu = CpuId::new_unchecked(slot as u32);
        if let Some(id) = crate::smp::cpu_identity(cpu) {
            *entry = CpuInfoEntry::from(id);
        }
    }
    copy_struct_to_caller(caller_nr, proc_table, &cpuinfo, val_ptr, val_len)
}

/// GET_IRQACTIDS — snapshot the IRQ handler-availability table.
///
/// C: do_getinfo.c — copy irq_actids[] array.
///
/// C: `sys_datacopy_check(caller_ptr, val_ptr, KERNEL, (vir_bytes)
///     irq_actids, sizeof(irq_actids))` where `irq_actids` is a
///     `u32_t[NR_IRQ_VECTORS]` global (glo.h).
///
/// We snapshot the global `IRQ_MANAGER.actids` under BKL and copy
/// it to the caller. If `IRQ_MANAGER` is not yet initialized
/// (e.g. in unit tests that skip boot), return EINVAL — matching
/// C's behavior of not having the data available.
///
/// SAFETY: BKL is held by kernel_call_dispatch (syscall.rs).
/// try_irq_manager() returns None before boot init (e.g. in unit
/// tests); we return EINVAL in that case.
fn getinfo_irq_actids(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let actids_snapshot: [u32; NR_IRQ_VECTORS] = match unsafe { crate::try_irq_manager() } {
        Some(mgr) => {
            let src = mgr.irq_actids();
            // src.len() is always NR_IRQ_VECTORS by construction;
            // the assert catches a future size mismatch if the
            // IrqManager layout ever diverges from this constant.
            debug_assert_eq!(src.len(), NR_IRQ_VECTORS);
            let mut arr = [0u32; NR_IRQ_VECTORS];
            arr.copy_from_slice(src);
            arr
        }
        None => return KcallResult::Ok(EINVAL),
    };
    copy_struct_to_caller(caller_nr, proc_table, &actids_snapshot, val_ptr, val_len)
}

/// GET_IDLETSC — the IDLE process's accumulated cycles.
///
/// C: do_getinfo.c — copy IDLE process's p_cycles.
///
/// C: `update_idle_time()` resets `idl->p_cycles = 0` then sums
/// all CPUs' `idle_proc.p_cycles`. In single-CPU Rust, we read
/// the IDLE process's `p_cycles.total` directly.
///
/// For SMP, each CPU's idle_proc is a separate KProcess slot;
/// summing would require iterating CpuLocal. Since the current
/// build is single-CPU, we read the single IDLE slot.
fn getinfo_idle_tsc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let idle_cycles: u64 = proc_table
        .get(crate::proc::proc_nr::IDLE)
        .map(|p| p.p_cycles.total.load(core::sync::atomic::Ordering::Acquire))
        .unwrap_or(0);
    copy_struct_to_caller(caller_nr, proc_table, &idle_cycles, val_ptr, val_len)
}

/// GET_RANDOMNESS — copy the whole krandom struct, then wipe all bins.
///
/// C: do_getinfo.c — copy entire krandom struct, then
/// wipe all bins.
///
/// C uses a static `copy` variable to preserve counters while
/// wiping the original. We snapshot under BKL, then wipe.
///
/// SAFETY: BKL is held by kernel_call_dispatch (syscall.rs).
fn getinfo_randomness(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let krandom_snapshot = match unsafe { crate::krandom::try_krandom() } {
        Some(kr) => {
            let snapshot = *kr;
            kr.wipe_all();
            snapshot
        }
        None => return KcallResult::Ok(EINVAL),
    };
    copy_struct_to_caller(caller_nr, proc_table, &krandom_snapshot, val_ptr, val_len)
}

/// GET_RANDOMNESS_BIN — copy one randomness bin by index, then wipe it.
///
/// C: do_getinfo.c — copy one randomness bin by index,
/// then wipe that bin after successful copy.
///
/// val_len2_e is the bin index (not an endpoint).
fn getinfo_randomness_bin(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_len2_e: i32,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let bin = val_len2_e;
    // C: if(bin < 0 || bin >= RANDOM_SOURCES) return EINVAL
    // RANDOM_SOURCES = 16 (include/minix/type.h).
    if bin < 0 || bin >= crate::krandom::RANDOM_SOURCES as i32 {
        return KcallResult::Ok(EINVAL);
    }
    // SAFETY: BKL is held by kernel_call_dispatch (syscall.rs).
    let bin_snapshot = match unsafe { crate::krandom::try_krandom() } {
        Some(kr) => {
            let bin_idx = bin as usize;
            // C: if(krandom.bin[bin].r_size < RANDOM_ELEMENTS)
            //         return ENOENT
            if kr.bin[bin_idx].r_size < crate::krandom::RANDOM_ELEMENTS as i32 {
                return KcallResult::Ok(ENOENT);
            }
            kr.bin[bin_idx]
        }
        None => return KcallResult::Ok(EINVAL),
    };
    let result = copy_struct_to_caller(caller_nr, proc_table, &bin_snapshot, val_ptr, val_len);
    // C: do_getinfo.c wipes the bin **after** the copy succeeds
    // (`if (r != OK) return r;` precedes `krandom.bin[wipe_rnd_bin].r_size = 0`).
    // Wiping first would destroy the source on E2BIG or a packing fault, and
    // the caller's retry would then see ENOENT.
    if result == KcallResult::Ok(0) {
        if let Some(kr) = unsafe { crate::krandom::try_krandom() } {
            kr.wipe_bin(bin as usize);
        }
    }
    result
}

/// GET_IRQHOOKS — snapshot the IRQ hook table.
///
/// C: do_getinfo.c — copy irq_hooks[] array.
///
/// C: `length = sizeof(struct irq_hook) * NR_IRQ_HOOKS`
///     `src_vir = (vir_bytes) irq_hooks`
///
/// Build a C-compatible snapshot of the IRQ hook table from
/// the global IrqManager. Rust uses index-based linked lists,
/// so `next` and `handler` are exported as 0 (user-space tools
/// only read the non-pointer fields).
fn getinfo_irq_hooks(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let mut hooks: [IrqHookStruct; crate::syscall_device::NR_IRQ_HOOKS] =
        [IrqHookStruct::default(); crate::syscall_device::NR_IRQ_HOOKS];
    // SAFETY: BKL is held by kernel_call_dispatch (syscall.rs).
    if let Some(mgr) = unsafe { crate::try_irq_manager() } {
        for (slot, hook) in hooks.iter_mut().enumerate() {
            if let (Some(irq), Some(id), Some(ep), Some(notify_id), Some(policy)) = (
                mgr.hook_irq(slot),
                mgr.hook_irq_id(slot),
                mgr.hook_owner(slot),
                mgr.hook_notify_id(slot),
                mgr.hook_policy(slot),
            ) {
                hook.irq = irq.get() as i32;
                hook.id = id.0 as i32;
                hook.proc_nr_e = ep.0;
                hook.notify_id = notify_id.get() as u64;
                hook.policy = policy.bits() as u64;
            }
        }
    }
    copy_struct_to_caller(caller_nr, proc_table, &hooks, val_ptr, val_len)
}

/// GET_IMAGE — copy the boot image table.
///
/// C: do_getinfo.c — copy boot image table.
///
/// C: `length = sizeof(struct boot_image) * NR_BOOT_PROCS`
///     `src_vir = (vir_bytes) image`
///
/// In C, `image[]` is a static table initialized in `table.c`.
/// In Rust, it is rebuilt from the process table + boot modules
/// in the same boot image order (see `build_boot_image`).
fn getinfo_image(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let boot_modules = crate::kernel_info()
        .map(|ki| ki.boot_modules)
        .unwrap_or(&[]);
    let image = build_boot_image(proc_table, boot_modules);
    copy_struct_to_caller(caller_nr, proc_table, &image, val_ptr, val_len)
}

/// GET_MONPARAMS — boot monitor parameter buffer.
///
/// C: do_getinfo.c — copy boot monitor parameter buffer.
///
/// C: `src_vir = (vir_bytes) kinfo.param_buf`
///     `length = sizeof(kinfo.param_buf)`
///
/// `kinfo.param_buf` is a fixed `MULTIBOOT_PARAM_BUF_SIZE` (1024,
/// param.h) array: C always copies the full 1024 bytes, zero-padded
/// past the parameter string (`kinfo` is static storage). Rust's
/// `KernelInfo.param_buf` (the `param_buf` field of `minix-boot/src/kernel_info.rs`) carries
/// only the bytes the boot-shim forwarded (the UEFI leg fills them from
/// `LoadOptions` via `collect_param_buf_into`); the zero padding reproduces
/// C's fixed-size copy, so a
/// consumer that sizes its buffer with `MULTIBOOT_PARAM_BUF_SIZE` (C
/// syslib.h `sys_getmonparams(v,vl)` macro) never sees E2BIG no
/// matter how many parameters booted.
///
/// Before boot (`kernel_info()` = None, unit tests only) there is no
/// buffer to copy — fail closed with EINVAL.
fn getinfo_mon_params(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    match crate::kernel_info() {
        Some(ki) => copy_monparams(caller_nr, proc_table, ki.param_buf, val_ptr, val_len),
        None => KcallResult::Ok(EINVAL),
    }
}

/// C: `char kinfo.param_buf[MULTIBOOT_PARAM_BUF_SIZE]` (param.h;
/// `MULTIBOOT_PARAM_BUF_SIZE = 1024` — earm multiboot.h).
const MULTIBOOT_PARAM_BUF_SIZE: usize = 1024;

/// Zero-padded fixed-size snapshot of the boot parameter buffer.
///
/// The GET_MONPARAMS wire length is the *buffer* length, not the string
/// length (do_getinfo.c `length = sizeof(kinfo.param_buf)`), so the
/// tail past the forwarded bytes must read as zeros exactly like C's
/// static array.
fn monparams_snapshot(param_buf: &[u8]) -> [u8; MULTIBOOT_PARAM_BUF_SIZE] {
    let mut buf = [0u8; MULTIBOOT_PARAM_BUF_SIZE];
    let n = param_buf.len().min(MULTIBOOT_PARAM_BUF_SIZE);
    buf[..n].copy_from_slice(&param_buf[..n]);
    buf
}

/// GET_MONPARAMS copy half: snapshot `param_buf` into the fixed C-shaped
/// buffer and run the common `do_getinfo` tail. Split from
/// [`getinfo_mon_params`] so the buffer shape is testable without the
/// process-global boot state.
fn copy_monparams(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    param_buf: &[u8],
    val_ptr: u64,
    val_len: i32,
) -> KcallResult {
    let snapshot = monparams_snapshot(param_buf);
    copy_struct_to_caller(caller_nr, proc_table, &snapshot, val_ptr, val_len)
}

/// Dispatch SYS_TRACE.
///
/// C: `do_trace()` — do_trace.c
///
/// Process tracing (ptrace). Validates the target endpoint and request
/// type, then delegates to request-specific handlers.
///
/// # Input validation (implemented)
///
/// 1. Parse and validate `TraceRequest` (C do_trace.c).
/// 2. Validate target endpoint via `isokendpt` (C do_trace.c).
/// 3. Reject kernel processes with EPERM (C do_trace.c).
/// 4. Reject empty process slots with EINVAL (C do_trace.c).
///
/// # Input validation + flag/state mutation (implemented)
///
/// Steps 1-4 (validate request type, target endpoint, iskerneln, isemptyp)
/// match C do_trace.c.
///
/// Step 5 (request-specific handler) covers `T_GETINS`/`T_GETDATA`/`T_GETUSER`/
/// `T_SETINS`/`T_SETDATA`/`T_SETUSER` through `data_copy_vmcheck`.
///
/// ## Implemented (pure flag/RTS operations + reply data writeback)
///
/// - `T_STOP`     → `RTS_SET(rp, RTS_P_STOP)` + clear `MF_SC_TRACE|MF_STEP` (C: do_trace.c)
/// - `T_RESUME`   → `RTS_UNSET(rp, RTS_P_STOP)` + write `data=0` (C: do_trace.c)
/// - `T_STEP`     → set `MF_STEP` + `RTS_UNSET(rp, RTS_P_STOP)` + write `data=0` (C: do_trace.c)
/// - `T_SYSCALL`  → set `MF_SC_TRACE` + `RTS_UNSET(rp, RTS_P_STOP)` + write `data=0` (C: do_trace.c)
/// - `T_DETACH`   → clear `MF_SC_ACTIVE` + fall through to `T_RESUME` behavior (C: do_trace.c)
///
/// ## Cross-address-space copy (wired to `data_copy_vmcheck`)
///
/// - `T_GETINS` / `T_GETDATA` → copy `sizeof(long)` bytes from target to kernel,
///   write result to reply. C: COPYFROMPROC (do_trace.c).
/// - `T_SETINS` / `T_SETDATA` → copy `sizeof(long)` bytes from kernel to target,
///   write `data=0` to reply. C: COPYTOPROC (do_trace.c).
/// - `T_READB_INS` → copy 1 byte from target to kernel, write result to reply.
///   C: do_trace.c.
/// - `T_WRITEB_INS` → copy 1 byte from kernel to target, write `data=0` to reply.
///   C: do_trace.c.
///
/// VMSUSPEND: if the target's page is not yet faulted in, `data_copy_vmcheck`
/// suspends the caller (debugger) and the syscall is retried after VM resolves
/// the fault. C's `virtual_copy` fails with EFAULT in this case; the Rust
/// version is more robust.
///
/// ## T_GETUSER (fully implemented)
///
/// - Reads a `u64` (C `long`) from the process struct or priv struct at byte
///   offset `tr_addr`.
/// - Proc-struct branch: builds a `ProcInfoStruct` snapshot from `KProcess`,
///   then reads at offset (C: do_trace.c).
/// - Priv-struct branch: aligns `sizeof(ProcInfoStruct)` up to `sizeof(long)`,
///   subtracts to get priv offset, builds `PrivInfoStruct` from `KPriv` (via
///   `priv_table`), then reads at offset (C: do_trace.c).
/// - C: do_trace.c.
///
/// ## T_SETUSER (fully implemented)
///
/// - Writes to the register area (`cpu_context`) via arch-specific
///   `CpuContextArch::write_user_register`.
/// - `dispatch_trace` takes `&mut ProcessTable` for `proc_table.get_mut()`.
/// - Arch layer handles segment register protection (x86: forbid
///   cs/ds/es/gs/fs/ss; PSW masked with user-bit mask) and offset mapping
///   (arm64/riscv64: psr/pc/sp/a0 + gp_regs[0..30]).
/// - C: do_trace.c.
///
/// All 13 TRACE requests are fully implemented.
pub fn dispatch_trace(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &mut Message,
    priv_table: &PrivTable,
) -> KcallResult {
    let tr = msg_trace(msg);
    // C: do_trace.c — extract parameters from mess_lsys_krn_sys_trace
    // IMPORTANT: Do NOT use msg_m1 here. The m1 overlay would swap
    // request/endpt and misread address/data.
    let tr_proc_nr_e: i32 = tr.endpt;
    let request = tr.request;
    let tr_addr = tr.address;
    let tr_data = tr.data;

    // C: do_trace.c — validate request type
    let req = match TraceRequest::try_from(request) {
        Ok(r) => r,
        Err(()) => return KcallResult::Ok(EINVAL),
    };

    // C: do_trace.c — isokendpt(tr_proc_nr_e, &tr_proc_nr)
    let target_endpoint = Endpoint(tr_proc_nr_e);
    let target_nr = match proc_table.endpoint_to_nr(target_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_trace.c — iskerneln(proc_nr) → EPERM
    if ProcessTable::is_kernel(target_nr) {
        return KcallResult::Ok(EPERM);
    }

    // C: do_trace.c — isemptyp(rp) → EINVAL.
    // A process slot is "empty" if its RTS flags contain SLOT_FREE.
    // endpoint_to_nr succeeded, so the slot is not empty.

    // C: do_trace.c — switch on request type.
    // We need &KProcess to mutate RTS/MiscFlags atomically.
    // RtsFlags::set/clear and MiscFlags::set/clear take &self (atomic),
    // so &ProcessTable is sufficient.
    let target = match proc_table.get(target_nr) {
        Some(p) => p,
        None => return KcallResult::Ok(EINVAL),
    };

    // Target's page-table root for cross-space copies (T_GETINS etc.).
    // PhysBytes is Copy, so this extracts the value without holding the borrow.
    let target_root = target.p_seg.phys_root;

    match req {
        // ── Implemented: pure flag/RTS operations ───────────────────

        // C: do_trace.c — T_STOP: set RTS_P_STOP, clear trace flags.
        // C returns OK directly (no data writeback for T_STOP).
        TraceRequest::Stop => {
            target.p_rts_flags.set(RtsFlagsBits::PROC_STOP);
            target
                .p_misc_flags
                .clear(MiscFlagsBits::SC_TRACE | MiscFlagsBits::STEP);
            KcallResult::Ok(0)
        }

        // C: do_trace.c — T_DETACH: clear MF_SC_ACTIVE, fall through
        // to T_RESUME (clear RTS_P_STOP), write data=0.
        TraceRequest::Detach => {
            target.p_misc_flags.clear(MiscFlagsBits::SC_ACTIVE);
            target.p_rts_flags.clear(RtsFlagsBits::PROC_STOP);
            write_trace_reply_data(msg, 0);
            KcallResult::Ok(0)
        }

        // C: do_trace.c — T_RESUME: clear RTS_P_STOP, write data=0.
        TraceRequest::Resume => {
            target.p_rts_flags.clear(RtsFlagsBits::PROC_STOP);
            write_trace_reply_data(msg, 0);
            KcallResult::Ok(0)
        }

        // C: do_trace.c — T_STEP: set MF_STEP + clear RTS_P_STOP,
        // write data=0.
        TraceRequest::Step => {
            target.p_misc_flags.set(MiscFlagsBits::STEP);
            target.p_rts_flags.clear(RtsFlagsBits::PROC_STOP);
            write_trace_reply_data(msg, 0);
            KcallResult::Ok(0)
        }

        // C: do_trace.c — T_SYSCALL: set MF_SC_TRACE + clear
        // RTS_P_STOP, write data=0.
        TraceRequest::Syscall => {
            target.p_misc_flags.set(MiscFlagsBits::SC_TRACE);
            target.p_rts_flags.clear(RtsFlagsBits::PROC_STOP);
            write_trace_reply_data(msg, 0);
            KcallResult::Ok(0)
        }

        // ── Cross-address-space copy (wired to data_copy_vmcheck) ──
        //
        // C's COPYFROMPROC/COPYTOPROC macros call virtual_copy, which is a
        // byte-level copy (like memcpy) — NO alignment requirement. Rust
        // uses `data_copy_vmcheck` which performs the same byte-level copy
        // via direct map + page-table walk, and additionally handles page faults
        // via VMSUSPEND (C's virtual_copy fails with EFAULT on unmapped
        // pages; data_copy_vmcheck asks VM to fault them in).

        // C: do_trace.c — T_GETINS / T_GETDATA:
        // COPYFROMPROC(tr_addr, &tr_data, sizeof(long)).
        TraceRequest::GetIns | TraceRequest::GetData => trace_copy_word_from_proc(
            caller_nr,
            proc_table,
            msg,
            target_endpoint,
            target_root,
            tr_addr,
        ),

        // C: do_trace.c — T_SETINS / T_SETDATA:
        // COPYTOPROC(tr_addr, &tr_data, sizeof(long)).
        TraceRequest::SetIns | TraceRequest::SetData => trace_copy_word_to_proc(
            caller_nr,
            proc_table,
            msg,
            target_endpoint,
            target_root,
            tr_addr,
            tr_data,
        ),

        // C: do_trace.c — T_READB_INS:
        // COPYFROMPROC(tr_addr, &ub, 1) — byte-level copy.
        TraceRequest::ReadBIns => trace_copy_byte_from_proc(
            caller_nr,
            proc_table,
            msg,
            target_endpoint,
            target_root,
            tr_addr,
        ),

        // C: do_trace.c — T_WRITEB_INS:
        // COPYTOPROC(tr_addr, &ub, 1) — byte-level copy.
        TraceRequest::WriteBIns => trace_copy_byte_to_proc(
            caller_nr,
            proc_table,
            msg,
            target_endpoint,
            target_root,
            tr_addr,
            tr_data,
        ),

        // C: do_trace.c — T_GETUSER: read from proc/priv struct.
        TraceRequest::GetUser => trace_get_user(proc_table, priv_table, target_nr, msg, tr_addr),

        // C: do_trace.c — T_SETUSER: write to p_reg (register area).
        TraceRequest::SetUser => trace_set_user(proc_table, target_nr, msg, tr_addr, tr_data),
    }
}

/// Word size used by C `long` in the struct proc / struct priv layout.
/// C: `sizeof(long)` — 8 on 64-bit, 4 on 32-bit. We pin it as 8 (the
/// Rust rewrite is 64-bit only; the doc explicitly targets 64-bit).
const TRACE_WORD_SIZE: u64 = 8;
const TRACE_WORD_MASK: u64 = TRACE_WORD_SIZE - 1;

/// T_GETINS / T_GETDATA — read one C `long` from the target's address space.
///
/// C: do_trace.c — `COPYFROMPROC(tr_addr, &tr_data, sizeof(long))`.
/// The read goes through `data_copy_vmcheck` (direct map + page-table walk); a page
/// fault on an unmapped page suspends the caller for VM handling (C fails
/// with EFAULT there — see the dispatcher's cross-space copy note).
fn trace_copy_word_from_proc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    target_endpoint: Endpoint,
    target_root: PhysBytes,
    tr_addr: u64,
) -> KcallResult {
    let mut buf: u64 = 0;
    let proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
        if ep == target_endpoint {
            Some(target_root)
        } else {
            None
        }
    };
    let src = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(tr_addr),
    };
    // `buf` is a kernel-stack local (in the image's high half), so
    // `virt_to_phys` yields a bogus physical address. Use AddressRef::Process
    // instead (the target page-table root maps the kernel higher half).
    let dst = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(&mut buf as *mut u64 as u64),
    };
    match data_copy_vmcheck(
        caller_nr,
        proc_table,
        src,
        dst,
        TRACE_WORD_SIZE as usize,
        proc_root,
    ) {
        CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
        CrossSpaceResult::Completed(Ok(())) => {
            write_trace_reply_data(msg, buf as i64);
        }
    }
    KcallResult::Ok(0)
}

/// T_SETINS / T_SETDATA — write one C `long` into the target's address space.
///
/// C: do_trace.c — `COPYTOPROC(tr_addr, &tr_data, sizeof(long))`.
fn trace_copy_word_to_proc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    target_endpoint: Endpoint,
    target_root: PhysBytes,
    tr_addr: u64,
    tr_data: i64,
) -> KcallResult {
    let buf: u64 = tr_data as u64;
    let proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
        if ep == target_endpoint {
            Some(target_root)
        } else {
            None
        }
    };
    // `buf` is a kernel-stack local; use AddressRef::Process instead (the
    // target page-table root maps the kernel higher half).
    let src = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(&buf as *const u64 as u64),
    };
    let dst = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(tr_addr),
    };
    match data_copy_vmcheck(
        caller_nr,
        proc_table,
        src,
        dst,
        TRACE_WORD_SIZE as usize,
        proc_root,
    ) {
        CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
        CrossSpaceResult::Completed(Ok(())) => {
            write_trace_reply_data(msg, 0);
        }
    }
    KcallResult::Ok(0)
}

/// T_READB_INS — read one byte from the target's instruction stream.
///
/// C: do_trace.c — `COPYFROMPROC(tr_addr, &ub, 1)` — byte-level copy.
fn trace_copy_byte_from_proc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    target_endpoint: Endpoint,
    target_root: PhysBytes,
    tr_addr: u64,
) -> KcallResult {
    let mut buf: u8 = 0;
    let proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
        if ep == target_endpoint {
            Some(target_root)
        } else {
            None
        }
    };
    let src = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(tr_addr),
    };
    // `buf` is a kernel-stack local; use AddressRef::Process instead (the
    // target page-table root maps the kernel higher half). 64-bit kernel: `*mut u8` is
    // 64-bit, so `as u64` does not truncate.
    let dst = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(&mut buf as *mut u8 as u64),
    };
    match data_copy_vmcheck(caller_nr, proc_table, src, dst, 1, proc_root) {
        CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
        CrossSpaceResult::Completed(Ok(())) => {
            write_trace_reply_data(msg, buf as i64);
        }
    }
    KcallResult::Ok(0)
}

/// T_WRITEB_INS — write one byte into the target's instruction stream.
///
/// C: do_trace.c — `COPYTOPROC(tr_addr, &ub, 1)` — byte-level copy.
fn trace_copy_byte_to_proc(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &mut Message,
    target_endpoint: Endpoint,
    target_root: PhysBytes,
    tr_addr: u64,
    tr_data: i64,
) -> KcallResult {
    let buf: u8 = tr_data as u8;
    let proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
        if ep == target_endpoint {
            Some(target_root)
        } else {
            None
        }
    };
    // `buf` is a kernel-stack local; use AddressRef::Process instead (the
    // target page-table root maps the kernel higher half).
    let src = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(&buf as *const u8 as u64),
    };
    let dst = AddressRef::Process {
        endpoint: target_endpoint,
        offset: VirBytes(tr_addr),
    };
    match data_copy_vmcheck(caller_nr, proc_table, src, dst, 1, proc_root) {
        CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
        CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
        CrossSpaceResult::Completed(Ok(())) => {
            write_trace_reply_data(msg, 0);
        }
    }
    KcallResult::Ok(0)
}

/// T_GETUSER — read a C `long` from the target's proc/priv struct image.
///
/// C: do_trace.c. C explicitly checks alignment:
/// `if ((tr_addr & (sizeof(long)-1)) != 0) return(EFAULT)`.
/// Step 2: if offset <= sizeof(proc) - WORD_SIZE → read from proc.
///         else → offset -= round_up(sizeof(proc)); if within priv → read priv.
/// Step 3: writeback tr_data into m_krn_lsys_sys_trace.data.
fn trace_get_user(
    proc_table: &mut crate::proc_table::ProcessTable,
    priv_table: &PrivTable,
    target_nr: ProcNr,
    msg: &mut Message,
    tr_addr: u64,
) -> KcallResult {
    // C: do_trace.c — alignment check
    if tr_addr & TRACE_WORD_MASK != 0 {
        return KcallResult::Ok(EFAULT);
    }
    // C: do_trace.c — read long from proc struct at offset.
    // Build a ProcInfoStruct snapshot, then read a u64 at the offset.
    let proc_info = proc_table
        .get(target_nr)
        .map(proc_info_from_kprocess)
        .unwrap_or_default();
    let proc_size = core::mem::size_of::<ProcInfoStruct>() as u64;
    // C: `tr_addr <= sizeof(struct proc) - sizeof(long)`. Subtract instead of
    // `tr_addr + TRACE_WORD_SIZE <= proc_size`: the latter wraps for tr_addr
    // near u64::MAX in release builds (no overflow check) and the read then
    // runs past the snapshot.
    let word: u64 = if proc_size >= TRACE_WORD_SIZE && tr_addr <= proc_size - TRACE_WORD_SIZE {
        read_word_at_offset(&proc_info, tr_addr as usize)
    } else {
        // C: do_trace.c — read from priv struct.
        // Align proc_size up to sizeof(long) boundary, then
        // subtract to get the priv-struct offset.
        let aligned = (proc_size + TRACE_WORD_MASK) & !TRACE_WORD_MASK;
        // Same wrap hazard on `tr_addr - aligned`: bound-check before subtracting.
        if tr_addr < aligned {
            return KcallResult::Ok(EFAULT);
        }
        let priv_offset = tr_addr - aligned;
        let priv_info = proc_table
            .get(target_nr)
            .and_then(|rp| rp.priv_id)
            .and_then(|pid| priv_table.get(pid))
            .map(priv_info_from_kpriv)
            .unwrap_or_default();
        let priv_size = core::mem::size_of::<PrivInfoStruct>() as u64;
        // C: `tr_addr > sizeof(struct priv) - sizeof(long)` (tr_addr is the priv offset here)
        if priv_size < TRACE_WORD_SIZE || priv_offset > priv_size - TRACE_WORD_SIZE {
            return KcallResult::Ok(EFAULT);
        }
        read_word_at_offset(&priv_info, priv_offset as usize)
    };
    write_trace_reply_data(msg, word as i64);
    KcallResult::Ok(0)
}

/// T_SETUSER — write a C `long` into the target's register area (p_reg).
///
/// C: do_trace.c. C checks alignment + bounds:
/// `tr_addr & (sizeof(reg_t)-1) != 0 || tr_addr > sizeof(stackframe_s) - sizeof(reg_t)` → EFAULT.
///
/// Implementation: alignment check matches C. The actual register
/// write uses `CpuContextArch::write_user_register`, which
/// provides arch-specific segment register protection (x86:
/// forbid cs/ds/es/gs/fs/ss) and PSW bit masking (SETPSW).
///
/// C bug note: on x86_64, the C source has no write path
/// (only `#if defined(__i386__)` is compiled). Rust implements
/// the correct behavior for all architectures.
fn trace_set_user(
    proc_table: &mut ProcessTable,
    target_nr: ProcNr,
    msg: &mut Message,
    tr_addr: u64,
    tr_data: i64,
) -> KcallResult {
    // C: do_trace.c — alignment + bounds check.
    if tr_addr & TRACE_WORD_MASK != 0 {
        return KcallResult::Ok(EFAULT);
    }
    // Delegate to arch layer for the actual write.
    // `write_user_register` returns Err(()) for protected
    // registers (segment selectors on x86) and out-of-bounds
    // offsets.
    use minix_arch::{CpuContextArch, CurrentCpuContextArch};
    let write_result = proc_table.get_mut(target_nr).map(|rp| {
        <CurrentCpuContextArch as CpuContextArch>::write_user_register(
            &mut rp.cpu_context,
            tr_addr as usize,
            tr_data as u64,
        )
    });
    match write_result {
        Some(Ok(())) => {
            write_trace_reply_data(msg, 0);
            KcallResult::Ok(0)
        }
        Some(Err(_)) => {
            // WriteUserRegError::BadAddress | Protected — both map
            // to EFAULT, matching C's do_trace.c T_SETUSER.
            KcallResult::Ok(EFAULT)
        }
        None => KcallResult::Ok(EINVAL),
    }
}

/// Dispatch SYS_UPDATE.
///
/// C: `do_update()` — do_update.c
///
/// Update a process (used by RS for live update). Swaps two process slots
/// so that the new version of a system service replaces the old one.
///
/// # Input validation (implemented)
///
/// 1. Validate source endpoint via `isokendpt` (C do_update.c).
/// 2. Validate source is a SYS_PROC (C do_update.c).
/// 3. Validate destination endpoint via `isokendpt` (C do_update.c).
/// 4. Validate destination is a SYS_PROC (C do_update.c).
/// 5. Validate `src != dst` — Rust explicit (C would corrupt state).
/// 6. Validate `proc_is_updatable(src) && proc_is_updatable(dst)`.
/// 7. Extract `flags` (SYS_UPD_ROLLBACK) for abort behavior.
///
///
/// All 12 steps implemented:
/// 1-7: validation (endpoint, SYS_PROC, updatable checks)
/// 8: inherit_priv_irq/io/mem (KPriv::add_irq/add_io/add_mem)
/// 9: copy s_ipc_to target mask
/// 10: abort_proc_ipc_send (SYS_UPD_ROLLBACK — clears RTS_SENDING +
///     unlinks src from target's caller_q via ipc::caller_q_remove_by_nr)
/// 11: slot swap (ProcessTable::swap_slots + PrivTable::swap_slots via
///     core::mem::swap + split_at_mut)
/// 12: adjust_proc_slot/adjust_priv_slot (restore identity fields:
///     endpoint, nr, priv_id, caller_q_head/tail, scheduler, cpu, cpu_mask
///     on proc; s_id, s_proc_nr, pending bits, alarm, diag_sig on priv)
///
/// `swap_proc_slot_pointer` (ptproc) is a no-op: both processes are
/// non-runnable (proc_is_updatable check), so the per-CPU "currently
/// running process" pointer never references either.
/// `swap_memreq` (vmrequest chain) IS wired: the chain anchors processes
/// by slot, and a slot-anchored entry goes stale across the content swap
/// when the requesting process moves (`ProcessTable::vm_swap_requestor`,
/// C do_update.c) — non-runnability does NOT imply absence from
/// the chain (RTS_VMREQUEST processes are stopped, hence updatable).
/// `adjust_asyn_table` (async message table copy via data_copy) is skipped:
/// it is non-fatal in C (warning on failure), requires data_copy between
/// process address spaces, and is only triggered when both src and dst
/// have non-zero asynsize + matching asynendpoint (live update scenario).
pub fn dispatch_update(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
    priv_table: &mut PrivTable,
) -> KcallResult {
    // C: do_update.c — SYS_UPDATE uses message format 1:
    //   m1i1 = SYS_UPD_SRC_ENDPT
    //   m1i2 = SYS_UPD_DST_ENDPT
    //   m1i3 = SYS_UPD_FLAGS
    // SAFETY: union member read. `msg` is the kernel's own stack copy
    // (kernel_call TOCTOU discipline — copied from user before dispatch),
    // and the dispatch table routed here on `m_type == SYS_UPDATE`,
    // which selects the `m_m1` member; reading m1i1/m1i2/m1i3 therefore
    // touches initialized bytes of the active variant.
    let (src_e, dst_e, flags): (i32, i32, i32) =
        unsafe { (msg.m_u.m_m1.m1i1, msg.m_u.m_m1.m1i2, msg.m_u.m_m1.m1i3) };

    // C: do_update.c — isokendpt(src_e, &src_p)
    let src_endpoint = Endpoint(src_e);
    let src_nr = match proc_table.endpoint_to_nr(src_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_update.c — src must be SYS_PROC
    let src_is_sys = proc_table
        .get(src_nr)
        .and_then(|p| p.priv_id)
        .and_then(|pid| priv_table.get(pid))
        .is_some_and(|kp| kp.is_sys_proc());
    if !src_is_sys {
        return KcallResult::Ok(EPERM);
    }

    // C: do_update.c — isokendpt(dst_e, &dst_p)
    let dst_endpoint = Endpoint(dst_e);
    let dst_nr = match proc_table.endpoint_to_nr(dst_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_update.c — dst must be SYS_PROC
    let dst_is_sys = proc_table
        .get(dst_nr)
        .and_then(|p| p.priv_id)
        .and_then(|pid| priv_table.get(pid))
        .is_some_and(|kp| kp.is_sys_proc());
    if !dst_is_sys {
        return KcallResult::Ok(EPERM);
    }

    // Rust-specific check: reject src == dst explicitly → EINVAL.
    // C does NOT check this — C's do_update.c has a different assert:
    //   `assert(!proc_is_runnable(src) && !proc_is_runnable(dst))`
    // which checks non-runnability (debug-only). Rust adds the self-swap
    // guard because a swapped-with-itself operation is nonsensical and
    // would corrupt state silently. C's runnability assert is omitted
    // because proc_is_updatable (checked next) is a stricter condition.
    if src_nr == dst_nr {
        return KcallResult::Ok(EINVAL);
    }

    // C: do_update.c — `proc_is_updatable(p)` macro:
    //   (RTS_NO_PRIV) || (RTS_SIG_PENDING)
    //   || (RTS_RECEIVING && !RTS_SENDING)
    // Either src or dst not "updatable" (i.e. doing something) → EBUSY.
    let src_updatable = proc_table
        .get(src_nr)
        .map(proc_is_updatable)
        .unwrap_or(false);
    let dst_updatable = proc_table
        .get(dst_nr)
        .map(proc_is_updatable)
        .unwrap_or(false);
    if !src_updatable || !dst_updatable {
        return KcallResult::Ok(EBUSY);
    }

    // C: do_update.c — inherit_priv_irq/io/mem.
    // Copy IRQ hooks, I/O ranges, and memory ranges from src's priv to
    // dst's priv. dst inherits src's hardware access permissions.
    let src_priv_id = proc_table.get(src_nr).and_then(|p| p.priv_id);
    let dst_priv_id = proc_table.get(dst_nr).and_then(|p| p.priv_id);
    if let (Some(src_pid), Some(dst_pid)) = (src_priv_id, dst_priv_id) {
        // Copy arrays out of src_priv (immutable borrow ends after scope)
        let (irqs, irq_count, io_tab, io_count, mem_tab, mem_count) = {
            let src_priv = match priv_table.get(src_pid) {
                Some(p) => p,
                None => return KcallResult::Ok(EINVAL),
            };
            (
                src_priv.io.s_irq_tab,
                src_priv.io.s_nr_irq as usize,
                src_priv.io.s_io_tab,
                src_priv.io.s_nr_io_range as usize,
                src_priv.mem.s_mem_tab,
                src_priv.mem.s_nr_mem_range as usize,
            )
        };
        // Now add each to dst's priv (mutable borrow is safe — src borrow ended)
        if let Some(dst_priv) = priv_table.get_mut(dst_pid) {
            // C: inherit_priv_irq/io/mem return the first non-OK error and
            // do_update() returns it without swapping. Ignoring the failure
            // would swap while dst is missing part of the inherited set.
            // C: priv_add_irq/io/mem return ENOMEM when the table is full.
            for irq in irqs.iter().take(irq_count) {
                if dst_priv.add_irq(*irq).is_err() {
                    return KcallResult::Ok(ENOMEM);
                }
            }
            for ior in io_tab.iter().take(io_count) {
                if dst_priv.add_io(ior).is_err() {
                    return KcallResult::Ok(ENOMEM);
                }
            }
            for memr in mem_tab.iter().take(mem_count) {
                if dst_priv.add_mem(memr).is_err() {
                    return KcallResult::Ok(ENOMEM);
                }
            }
        }

        // C: do_update.c — inherit the source's IPC target mask,
        // bit by bit through `set_sendto_bit` (system.c): a set
        // bit grants dst → id and, when id can reply, the reciprocal
        // id → dst; unassociated slots are never granted (the guard
        // degrades to an unset). A mask union would pre-authorize slots
        // nothing is bound to and leave the reply direction ungated.
        //
        // The source mask is re-read on every iteration: C evaluates
        // `get_sys_bit(priv_src->s_ipc_to, i)` live inside the loop, and a
        // reciprocal write earlier in the loop can set a bit in src's own
        // mask — C would pick it up, so the rewrite must too.
        for idx in 0..crate::kpriv::NR_SYS_PROCS {
            let bit_set = priv_table
                .get(src_pid)
                .map(|p| p.ipc.s_ipc_to.has_bit(idx))
                .unwrap_or(false);
            if bit_set {
                priv_table.set_sendto_bit(dst_pid, idx as crate::kpriv::PrivId);
            }
        }
    }

    // C: do_update.c — `if (flags & SYS_UPD_ROLLBACK) abort_proc_ipc_send(src)`.
    // Abort any pending send() on src: clear RTS_SENDING, remove src
    // from its send target's caller_q.
    if (flags & SYS_UPD_ROLLBACK) != 0 {
        use crate::proc::RtsFlagsBits;
        // Read src's send target and SENDING flag before mutation.
        let (sendto_e, is_sending) = proc_table
            .get(src_nr)
            .map(|p| (p.p_sendto_e, p.p_rts_flags.is_set(RtsFlagsBits::SENDING)))
            .unwrap_or((Endpoint::NONE, false));
        if is_sending {
            // Clear RTS_SENDING on src
            if let Some(src) = proc_table.get_mut(src_nr) {
                src.p_rts_flags.clear(RtsFlagsBits::SENDING);
                src.p_misc_flags
                    .clear(crate::proc::MiscFlagsBits::SENDING_FROM_KERNEL);
            }
            // Remove src from target's caller_q (intrusive chain walk —
            // C: abort_proc_ipc_send, do_update.c: walk the
            // target's p_caller_q chain via p_q_link, unlink src).
            if let Some(target_nr) = proc_table.endpoint_to_nr(sendto_e)
                && let Some(target_idx) = crate::proc_table::nr_to_idx(target_nr)
            {
                crate::ipc::caller_q_remove_by_nr(proc_table.procs_slice_mut(), target_idx, src_nr);
                // Clear src's own link (C: rp->p_q_link = NULL —
                // do_update.c; `caller_q_remove_by_nr` already
                // clears it when the unlink succeeds — this is the
                // not-found fallback, matching C's break-less exit).
                if let Some(src) = proc_table.get_mut(src_nr) {
                    src.send_q_link = None;
                }
            }
        }
    }

    // C: do_update.c — Save identity fields before swap.
    //
    // We save the "identity" fields that adjust_proc_slot/adjust_priv_slot
    // will restore after the swap (all Copy — direct value save).
    // `caller_q_head`/`caller_q_tail` are identity: the queue head belongs
    // to the slot, not the content (C: `rp->p_caller_q =
    // from_rp->p_caller_q` — do_update.c). `send_q_link` is content —
    // it swaps with the rest of the slot (C's `*src_rp = orig_dst_proc`
    // copies the link; adjust_proc_slot does not restore it).
    let src_endpoint = proc_table
        .get(src_nr)
        .map(|p| p.p_endpoint)
        .unwrap_or(Endpoint::NONE);
    let dst_endpoint = proc_table
        .get(dst_nr)
        .map(|p| p.p_endpoint)
        .unwrap_or(Endpoint::NONE);
    let src_nr_val = src_nr;
    let dst_nr_val = dst_nr;
    let src_priv_id_val = src_priv_id;
    let dst_priv_id_val = dst_priv_id;
    let src_scheduler = proc_table.get(src_nr).and_then(|p| p.p_sched.scheduler);
    let dst_scheduler = proc_table.get(dst_nr).and_then(|p| p.p_sched.scheduler);
    let src_cpu = proc_table
        .get(src_nr)
        .map(|p| p.p_sched.cpu.load(Ordering::Relaxed))
        .unwrap_or(0);
    let dst_cpu = proc_table
        .get(dst_nr)
        .map(|p| p.p_sched.cpu.load(Ordering::Relaxed))
        .unwrap_or(0);
    let src_cpu_mask = proc_table
        .get(src_nr)
        .map(|p| p.p_sched.cpu_mask)
        .unwrap_or_default();
    let dst_cpu_mask = proc_table
        .get(dst_nr)
        .map(|p| p.p_sched.cpu_mask)
        .unwrap_or_default();

    // Save caller queue heads (slot identity fields — Copy).
    let (src_q_head, src_q_tail) = proc_table
        .get(src_nr)
        .map(|p| (p.caller_q_head, p.caller_q_tail))
        .unwrap_or((None, None));
    let (dst_q_head, dst_q_tail) = proc_table
        .get(dst_nr)
        .map(|p| (p.caller_q_head, p.caller_q_tail))
        .unwrap_or((None, None));

    // Save priv identity fields
    let src_s_id = src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.identity.s_id));
    let dst_s_id = dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.identity.s_id));
    let src_asyn_pending =
        src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_asyn_pending));
    let dst_asyn_pending =
        dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_asyn_pending));
    let src_notify_pending =
        src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_notify_pending));
    let dst_notify_pending =
        dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_notify_pending));
    let src_int_pending =
        src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_int_pending));
    let dst_int_pending =
        dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_int_pending));
    let src_sig_pending =
        src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_sig_pending));
    let dst_sig_pending =
        dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.signals.s_sig_pending));
    let src_diag_sig = src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.mem.s_diag_sig));
    let dst_diag_sig = dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.mem.s_diag_sig));
    // C: do_update.c — s_alarm_timer is the 7th adjust_priv_slot field.
    // The alarm node is chain-anchored by PrivId (ClockState::timers_head +
    // `AlarmTimerNode::next: Option<PrivId>`), so the chain stays coherent
    // only if each slot keeps its own timer value across the content swap:
    // restoring per-slot makes every chain-referenced slot hold the same
    // timer it held before the swap — the service's armed alarm survives
    // the update and stays with its slot, exactly as in C.
    let src_alarm_timer =
        src_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.runtime.s_alarm_timer));
    let dst_alarm_timer =
        dst_priv_id.and_then(|pid| priv_table.get(pid).map(|p| p.runtime.s_alarm_timer));

    // C: do_update.c — Swap slots.
    proc_table.swap_slots(src_nr, dst_nr);
    if let (Some(src_pid), Some(dst_pid)) = (src_priv_id, dst_priv_id) {
        priv_table.swap_slots(src_pid, dst_pid);
    }

    // C: do_update.c — adjust_proc_slot.
    // Restore identity fields: endpoint, nr, priv_id, caller_q, scheduler,
    // cpu, cpu_mask stay with their original slot.
    if let Some(p) = proc_table.get_mut(src_nr) {
        p.p_endpoint = src_endpoint;
        p.p_nr = src_nr_val;
        p.priv_id = src_priv_id_val;
        p.p_sched.scheduler = src_scheduler;
        p.p_sched.cpu.store(src_cpu, Ordering::Relaxed);
        p.p_sched.cpu_mask = src_cpu_mask;
        p.caller_q_head = src_q_head;
        p.caller_q_tail = src_q_tail;
    }
    if let Some(p) = proc_table.get_mut(dst_nr) {
        p.p_endpoint = dst_endpoint;
        p.p_nr = dst_nr_val;
        p.priv_id = dst_priv_id_val;
        p.p_sched.scheduler = dst_scheduler;
        p.p_sched.cpu.store(dst_cpu, Ordering::Relaxed);
        p.p_sched.cpu_mask = dst_cpu_mask;
        p.caller_q_head = dst_q_head;
        p.caller_q_tail = dst_q_tail;
    }

    // C: do_update.c — adjust_priv_slot.
    // Restore identity fields on priv slots.
    if let (Some(src_pid), Some(dst_pid)) = (src_priv_id, dst_priv_id) {
        if let Some(p) = priv_table.get_mut(src_pid) {
            if let Some(v) = src_s_id {
                p.identity.s_id = v;
            }
            if let Some(v) = src_asyn_pending {
                p.signals.s_asyn_pending = v;
            }
            if let Some(v) = src_notify_pending {
                p.signals.s_notify_pending = v;
            }
            if let Some(v) = src_int_pending {
                p.signals.s_int_pending = v;
            }
            if let Some(v) = src_sig_pending {
                p.signals.s_sig_pending = v;
            }
            if let Some(v) = src_diag_sig {
                p.mem.s_diag_sig = v;
            }
            if let Some(v) = src_alarm_timer {
                p.runtime.s_alarm_timer = v;
            }
            p.identity.s_proc_nr = Some(src_nr_val);
        }
        if let Some(p) = priv_table.get_mut(dst_pid) {
            if let Some(v) = dst_s_id {
                p.identity.s_id = v;
            }
            if let Some(v) = dst_asyn_pending {
                p.signals.s_asyn_pending = v;
            }
            if let Some(v) = dst_notify_pending {
                p.signals.s_notify_pending = v;
            }
            if let Some(v) = dst_int_pending {
                p.signals.s_int_pending = v;
            }
            if let Some(v) = dst_sig_pending {
                p.signals.s_sig_pending = v;
            }
            if let Some(v) = dst_diag_sig {
                p.mem.s_diag_sig = v;
            }
            if let Some(v) = dst_alarm_timer {
                p.runtime.s_alarm_timer = v;
            }
            p.identity.s_proc_nr = Some(dst_nr_val);
        }
    }

    // C: do_update.c — swap_proc_slot_pointer(get_cpulocal_var_ptr(ptproc), src_rp, dst_rp)
    // No-op: both src and dst are non-runnable (checked by proc_is_updatable),
    // so the per-CPU "currently running process" pointer (ptproc) never
    // points to either. The swap would be a no-op in C as well.

    // C: do_update.c (do_update.c) — swap_memreq(src_rp, dst_rp).
    // The vmrequest chain anchors processes by slot: if the requesting
    // process moved to the other slot in the content swap above, its chain
    // entry is stale and must be re-anchored. Reachable for updatable
    // processes because proc_is_updatable does not exclude RTS_VMREQUEST
    // (e.g. a NO_PRIV user process suspended mid-kcall for VM assistance).
    proc_table.vm_swap_requestor(src_nr, dst_nr);

    let _ = caller_nr;
    KcallResult::Ok(0)
}

/// Check whether a process is "updatable" (i.e. quiescent enough for
/// its slot to be swapped with another).
///
/// C: `proc_is_updatable(p)` macro — do_update.c
///
/// The macro evaluates:
/// ```c
/// (RTS_NO_PRIV) || (RTS_SIG_PENDING)
/// || (RTS_RECEIVING && !RTS_SENDING)
/// ```
///
/// The macro is true when **any** of three conditions holds: the process has
/// no privilege structure (so it is not running inside the kernel), or it has
/// a pending signal, or it is blocked receiving and not sending. Each one is
/// sufficient on its own — the test below pins the disjunction, not a
/// conjunction.
///
/// # Rust translation
///
/// We re-implement the macro as a pure function for testability.
/// `RtsFlags` uses atomic bitflags, so `is_set` is safe to call.
pub fn proc_is_updatable(p: &crate::proc::KProcess) -> bool {
    use crate::proc::RtsFlagsBits;
    let flags = &p.p_rts_flags;
    // (RTS_NO_PRIV) || (RTS_SIG_PENDING)
    if flags.is_set(RtsFlagsBits::NO_PRIV) || flags.is_set(RtsFlagsBits::SIG_PENDING) {
        return true;
    }
    // || (RTS_RECEIVING && !RTS_SENDING)
    if flags.is_set(RtsFlagsBits::RECEIVING) && !flags.is_set(RtsFlagsBits::SENDING) {
        return true;
    }
    false
}

/// `SYS_UPD_ROLLBACK` flag: abort any pending `send()` on src before swap.
///
/// C: `#define SYS_UPD_ROLLBACK 0x01` — com.h
const SYS_UPD_ROLLBACK: i32 = 0x01;

// ── SPROF types ──

/// Statistical profiling action.
///
/// C: `PROF_START = 0`, `PROF_STOP = 1` — profile.h
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ProfAction {
    /// Start statistical profiling. C: `PROF_START = 0`
    Start = 0,
    /// Stop statistical profiling. C: `PROF_STOP = 1`
    Stop = 1,
}

impl TryFrom<i32> for ProfAction {
    type Error = ();

    fn try_from(value: i32) -> Result<Self, Self::Error> {
        match value {
            0 => Ok(Self::Start),
            1 => Ok(Self::Stop),
            _ => Err(()),
        }
    }
}

/// Statistical profiling interrupt source.
///
/// C: `PROF_RTC = 0`, `PROF_NMI = 1` — profile.h
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum ProfIntrType {
    /// RTC-based profiling. C: `PROF_RTC = 0`
    Rtc = 0,
    /// NMI-based profiling (profiles kernel too). C: `PROF_NMI = 1`
    Nmi = 1,
}

impl TryFrom<i32> for ProfIntrType {
    type Error = ();

    fn try_from(value: i32) -> Result<Self, Self::Error> {
        match value {
            0 => Ok(Self::Rtc),
            1 => Ok(Self::Nmi),
            _ => Err(()),
        }
    }
}

/// Profiling info struct copied to user space on PROF_STOP.
///
/// C: `struct sprof_info_s` — minix/profile.h.
///
/// Five `int` fields = 20 bytes on all architectures.
#[repr(C)]
#[derive(Debug, Clone, Copy, Default)]
pub struct SprofInfo {
    /// Number of bytes written to the sample buffer. C: `mem_used`
    pub mem_used: i32,
    /// Total samples collected. C: `total_samples`
    pub total_samples: i32,
    /// Samples taken while CPU was idle. C: `idle_samples`
    pub idle_samples: i32,
    /// Samples taken in kernel mode. C: `system_samples`
    pub system_samples: i32,
    /// Samples taken in user mode. C: `user_samples`
    pub user_samples: i32,
}

/// Sample buffer size for statistical profiling.
///
/// C: `SAMPLE_BUFFER_SIZE = (64 << 20)` = 64 MB — profile.h.
///
/// Rust uses a smaller buffer (256 KB) because:
/// 1. 64 MB of BSS in a `no_std` kernel is excessive for typical
///    profiling sessions (256 KB holds ~10K samples + proc records).
/// 2. The buffer size can be increased if longer profiling sessions
///    are needed.
pub const SAMPLE_BUFFER_SIZE: usize = 256 * 1024;

/// Global profiling state (set during PROF_START, read during PROF_STOP).
///
/// C: `sprof_ep`, `sprof_info_addr_vir`, `sprof_data_addr_vir`,
/// `sprof_mem_size`, `sprof_info` — profile.h, do_sprofile.c.
///
// The `SPROF_*` declarations moved to `globals.rs` (the single
// audit point for kernel statics) and the two `static mut`s were upgraded
// to `SyncUnsafeCell` wrappers (access shape: `get()` replaces
// `addr_of_mut!`). Imported here.
use crate::globals::{
    SPROF_DATA_ADDR, SPROF_EP, SPROF_INFO, SPROF_INFO_ADDR, SPROF_MEM_SIZE, SPROF_SAMPLE_BUFFER,
};
use minix_boot::BootReport;

/// Dispatch SYS_SPROF (statistical profiling).
///
/// C: `do_sprofile()` — do_sprofile.c
///
/// Start/stop statistical profiling. Input validation mirrors C:
/// - Unknown action → EINVAL
/// - PROF_START with invalid endpoint → EINVAL
/// - PROF_START with unknown intr_type → EINVAL
/// - PROF_START while already running → EBUSY
/// - PROF_STOP while not running → EBUSY
///
/// The profiling body runs through `profile_sample` and the clock handler;
/// C: `clean_seen_flag()` — do_sprofile.c. Clears `MF_SPROF_SEEN`
/// on every proc slot (matching C's `NR_TASKS + NR_PROCS` loop), so the
/// "first sample" gating in `profile_sample` saves proc records again for
/// this run. Called at PROF_START (fresh state) and PROF_STOP (clean up).
fn clean_seen_flag(proc_table: &mut ProcessTable) {
    for p in proc_table.iter_mut() {
        p.p_misc_flags.clear(MiscFlagsBits::SPROF_SEEN);
    }
}

pub fn dispatch_profile(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
) -> KcallResult {
    // C: do_sprofile.c — read from mess_lsys_krn_sys_sprof
    msg.debug_check_m_type_any(&[Syscall::Sprof as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    let sprof = unsafe { msg.m_u.m_lsys_krn_sys_sprof };

    match ProfAction::try_from(sprof.action) {
        Ok(ProfAction::Start) => {
            // C: do_sprofile.c — `if (sprofiling) return EBUSY`.
            // `compare_exchange` provides SMP-safe check-and-set:
            // if sprofiling is already 1, we see EBUSY; if 0, we set 1.
            if SPROFILING
                .compare_exchange(false, true, Ordering::AcqRel, Ordering::Acquire)
                .is_err()
            {
                return KcallResult::Ok(EBUSY);
            }

            // C: do_sprofile.c — `if(!isokendpt(endpt, &proc_nr)) return EINVAL`.
            if proc_table.endpoint_to_nr(Endpoint(sprof.endpt)).is_none() {
                // Roll back the state we set above so a future PROF_START
                // is not poisoned by a failed validation.
                SPROFILING.store(false, Ordering::Release);
                return KcallResult::Ok(EINVAL);
            }

            // C: do_sprofile.c — validate intr_type.
            let intr_type = match ProfIntrType::try_from(sprof.intr_type) {
                Ok(t) => t,
                Err(()) => {
                    SPROFILING.store(false, Ordering::Release);
                    return KcallResult::Ok(EINVAL);
                }
            };

            // C: do_sprofile.c — store profiling parameters.
            // Atomics: BKL held, but atomics document the cross-CPU visibility.
            SPROF_EP.store(sprof.endpt, Ordering::Relaxed);
            SPROF_INFO_ADDR.store(sprof.ctl_ptr, Ordering::Relaxed);
            SPROF_DATA_ADDR.store(sprof.mem_ptr, Ordering::Relaxed);
            SPROF_MEM_SIZE.store(
                (sprof.mem_size as usize).min(SAMPLE_BUFFER_SIZE),
                Ordering::Relaxed,
            );
            // C: do_sprofile.c — reset counters.
            // SAFETY: BKL is held; SPROFILING was just set to true (exclusive access).
            let info = SPROF_INFO.get();
            unsafe {
                *info = SprofInfo::default();
            }

            // C: do_sprofile.c — intr-specific initialization.
            //   PROF_RTC → init_profile_clock(freq)
            //   PROF_NMI → nmi_watchdog_start_profiling(freq)
            match intr_type {
                ProfIntrType::Rtc => {
                    // C: init_profile_clock(freq) — arch-specific timer setup.
                    match crate::clock::init_profile_clock(sprof.freq as u32) {
                        Ok(()) => {
                            // C: do_sprofile.c — clean_seen_flag() clears
                            // MF_SPROF_SEEN before profiling starts, so
                            // profile_sample saves proc records again this run.
                            clean_seen_flag(proc_table);
                            // Timer started; sprofiling stays true until PROF_STOP.
                            KcallResult::Ok(0)
                        }
                        Err(_) => {
                            SPROFILING.store(false, Ordering::Release);
                            KcallResult::Ok(EINVAL)
                        }
                    }
                }
                ProfIntrType::Nmi => {
                    // NMI watchdog profiling is WONTFIX — requires a complete NMI
                    // subsystem (per-arch NMI vector setup, separate NMI
                    // stack, NMI-enabled IPI mechanism). The current IRQ framework
                    // (`IrqManager`) handles only maskable interrupts; NMI requires
                    // arch-specific entry points that bypass the standard IRQ path.
                    //
                    // Minix3 itself wraps the entire `profile.c` in `#if SPROFILE`
                    // and the NMI handler `nmi_sprofile_handler` (profile.c)
                    // is a separate code path from `profile_clock_handler`.
                    //
                    // The non-NMI profile path (`ProfIntrType::Rtc`) is fully
                    // implemented — see `profile_sample` + `profile_clock_handler`
                    // + `clock::ack_profile_clock`. NMI is only needed for profiling
                    // through interrupt-disabled kernel critical sections.
                    //
                    // Return ENOSYS (function not implemented) to signal that the
                    // NMI sub-mechanism is not available; the user-space profiler
                    // should fall back to clock-based profiling.
                    SPROFILING.store(false, Ordering::Release);
                    KcallResult::Ok(ENOSYS)
                }
            }
        }
        Ok(ProfAction::Stop) => {
            // C: do_sprofile.c — `if (!sprofiling) return EBUSY`.
            // compare_exchange(true → false) returns Err if sprofiling
            // was already false (i.e., STOP before START).
            if SPROFILING
                .compare_exchange(true, false, Ordering::AcqRel, Ordering::Acquire)
                .is_err()
            {
                return KcallResult::Ok(EBUSY);
            }

            // C: do_sprofile.c — stop_profile_clock()
            // Only PROF_RTC was supported in START (PROF_NMI returns ENOSYS),
            // so unconditionally call stop_profile_clock() here.
            crate::clock::stop_profile_clock();

            // C: do_sprofile.c — copy sprof_info + sample buffer to user.
            //
            // data_copy(KERNEL, &sprof_info, sprof_ep, sprof_info_addr_vir, sizeof(sprof_info));
            // data_copy(KERNEL, sprof_sample_buffer, sprof_ep, sprof_data_addr_vir, sprof_info.mem_used);
            //
            // Atomics: BKL held, but atomics document cross-CPU visibility.
            // SPROF_INFO is read via addr_of! to avoid static_mut_refs.
            let sprof_ep = Endpoint(SPROF_EP.load(Ordering::Relaxed));
            let info_addr = SPROF_INFO_ADDR.load(Ordering::Relaxed);
            let data_addr = SPROF_DATA_ADDR.load(Ordering::Relaxed);
            // SAFETY: BKL is held; SPROF_INFO accessed only under BKL.
            let mem_used = unsafe {
                let info = SPROF_INFO.get();
                (*info).mem_used as usize
            };

            // Capture caller's page-table root for the proc_root closure.
            let caller_root = proc_table
                .get(caller_nr)
                .map(|c| c.p_seg.phys_root)
                .expect("getinfo: caller slot must exist");

            // Copy 1: sprof_info struct → user space.
            //
            // SAFETY: BKL is held; SPROF_INFO is a static that was reset during
            // PROF_START and is only written by the profiling ISR
            // (`profile_clock_hook`, via `profile_sample`).
            // SPROF_INFO is a kernel static (in the image's high half), so
            // `virt_to_phys` yields a bogus physical address. Use
            // AddressRef::Process instead (sprof_ep's page-table root, equal to caller_root,
            // maps the kernel higher half).
            let info_src_kva = SPROF_INFO.get() as u64;
            let info_proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
                if ep == sprof_ep {
                    Some(caller_root)
                } else {
                    None
                }
            };
            let info_src = crate::vm::AddressRef::Process {
                endpoint: sprof_ep,
                offset: minix_types::VirBytes(info_src_kva),
            };
            let info_dst = crate::vm::AddressRef::Process {
                endpoint: sprof_ep,
                offset: minix_types::VirBytes(info_addr),
            };
            match data_copy_vmcheck(
                caller_nr,
                proc_table,
                info_src,
                info_dst,
                core::mem::size_of::<SprofInfo>(),
                info_proc_root,
            ) {
                crate::vm::CrossSpaceResult::Completed(Ok(())) => {}
                crate::vm::CrossSpaceResult::Completed(Err(_)) => return KcallResult::Ok(EFAULT),
                crate::vm::CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
            }

            // Copy 2: sample buffer → user space (mem_used bytes).
            //
            // If no samples were collected (mem_used == 0), this is a no-op.
            if mem_used > 0 {
                // SPROF_SAMPLE_BUFFER is a kernel static; use
                // AddressRef::Process instead (sprof_ep's page-table root maps the kernel
                // higher half).
                let buf_src_kva = SPROF_SAMPLE_BUFFER.get() as u64;
                let buf_proc_root = |_pt: &crate::proc_table::ProcessTable, ep: Endpoint| {
                    if ep == sprof_ep {
                        Some(caller_root)
                    } else {
                        None
                    }
                };
                let buf_src = crate::vm::AddressRef::Process {
                    endpoint: sprof_ep,
                    offset: minix_types::VirBytes(buf_src_kva),
                };
                let buf_dst = crate::vm::AddressRef::Process {
                    endpoint: sprof_ep,
                    offset: minix_types::VirBytes(data_addr),
                };
                match data_copy_vmcheck(
                    caller_nr,
                    proc_table,
                    buf_src,
                    buf_dst,
                    mem_used,
                    buf_proc_root,
                ) {
                    crate::vm::CrossSpaceResult::Completed(Ok(())) => {}
                    crate::vm::CrossSpaceResult::Completed(Err(_)) => {
                        return KcallResult::Ok(EFAULT);
                    }
                    crate::vm::CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
                }
            }

            // C: do_sprofile.c — clean_seen_flag() clears MF_SPROF_SEEN
            // after the run, so a subsequent PROF_START starts fresh.
            clean_seen_flag(proc_table);

            KcallResult::Ok(OK)
        }
        Err(()) => {
            // C: do_sprofile.c — `default: return EINVAL`.
            KcallResult::Ok(EINVAL)
        }
    }
}

/// Global "statistical profiling is running" flag.
///
/// C: `int sprofiling` — `minix/kernel/profile.h` (declared but defined in
/// `sprofile.c`). The kernel treats this as a single global bool.
///
/// # SMP safety (SMP/BKL)
///
/// We use `AtomicBool` instead of C's plain int so concurrent PROF_START
/// requests from different CPUs are linearized. The state is checked
/// under the same ordering as the data it guards (the sample buffer
/// and the timer ISR), so an AcqRel fence on transition + Acquire on
/// read is sufficient.
///
/// # Lifecycle
///
/// `false` at boot. Set to `true` by `PROF_START` after all validation
/// passes; cleared by `PROF_STOP` or on a rolled-back start.
pub static SPROFILING: AtomicBool = AtomicBool::new(false);

// ── Statistical profiling sample collection ──────────────────────────────
//
// C: profile.c — sprof_save_sample, sprof_save_proc, profile_sample,
// profile_clock_handler.
//
// These functions run in interrupt context (the profile clock ISR) and
// write sample data into SPROF_SAMPLE_BUFFER. The buffer is later copied
// to user space by dispatch_profile (PROF_STOP).

/// A single profiling sample: process endpoint + program counter.
///
/// C: `struct sprof_sample { endpoint_t proc; void *pc; }` — include/minix/profile.h.
///
/// `#[repr(C)]` ensures the layout matches the C struct so the user-space
/// profiling tool can decode the buffer. On 64-bit, `proc` (4 bytes) is
/// followed by 4 bytes of alignment padding, then `pc` (8 bytes), total
/// 16 bytes.
#[repr(C)]
#[derive(Clone, Copy)]
pub struct SprofSample {
    /// Endpoint of the sampled process. C: `endpoint_t proc`
    pub proc: i32,
    /// Program counter at sample time. C: `void *pc`
    pub pc: u64,
}

/// A process record: endpoint + name (saved once per process).
///
/// C: `struct sprof_proc { endpoint_t proc; char name[PROC_NAME_LEN]; }`
/// — include/minix/profile.h.
///
/// Written to the sample buffer the first time a system process is
/// sampled (gated by `MF_SPROF_SEEN`). The user-space profiling tool
/// uses these records to map endpoints to human-readable names.
#[repr(C)]
#[derive(Clone, Copy)]
pub struct SprofProc {
    /// Endpoint of the process. C: `endpoint_t proc`
    pub proc: i32,
    /// Process name (NUL-terminated). C: `char name[PROC_NAME_LEN]`
    pub name: [u8; PROC_NAME_LEN],
}

/// Save a profiling sample (endpoint + PC) to the sample buffer.
///
/// C: `sprof_save_sample()` — profile.c.
///
/// Writes a `SprofSample` record at the current `mem_used` offset in
/// `SPROF_SAMPLE_BUFFER`, then advances `mem_used` by `sizeof(SprofSample)`.
///
/// # Safety
///
/// Caller must hold the BKL (interrupt context under BKL). `SPROF_INFO`
/// and `SPROF_SAMPLE_BUFFER` are `static mut` accessed only under BKL via
/// `addr_of_mut!` (Rust 2024 `static_mut_refs` compliance).
unsafe fn sprof_save_sample(endpoint: i32, pc: u64) {
    unsafe {
        // SAFETY: BKL held; access via addr_of_mut! avoids static_mut_refs.
        let info = SPROF_INFO.get();
        let offset = (*info).mem_used as usize;
        if offset + core::mem::size_of::<SprofSample>() > SAMPLE_BUFFER_SIZE {
            // Buffer overflow — should have been caught by the space check in
            // profile_sample. Mark as full to prevent further writes.
            (*info).mem_used = -1;
            return;
        }
        let sample = SprofSample { proc: endpoint, pc };
        let base = SPROF_SAMPLE_BUFFER.get() as *mut u8;
        let dst = base.add(offset) as *mut SprofSample;
        core::ptr::write_unaligned(dst, sample);
        (*info).mem_used += core::mem::size_of::<SprofSample>() as i32;
    }
}

/// Save a process record (endpoint + name) to the sample buffer.
///
/// C: `sprof_save_proc()` — profile.c.
///
/// Writes a `SprofProc` record at the current `mem_used` offset, then
/// advances `mem_used` by `sizeof(SprofProc)`. Called once per process
/// (gated by `MF_SPROF_SEEN`).
///
/// # Safety
///
/// Caller must hold the BKL. `SPROF_INFO` and `SPROF_SAMPLE_BUFFER` are
/// `static mut` accessed only under BKL via `addr_of_mut!`.
unsafe fn sprof_save_proc(proc: &KProcess) {
    unsafe {
        // SAFETY: BKL held; access via addr_of_mut! avoids static_mut_refs.
        let info = SPROF_INFO.get();
        let offset = (*info).mem_used as usize;
        if offset + core::mem::size_of::<SprofProc>() > SAMPLE_BUFFER_SIZE {
            (*info).mem_used = -1;
            return;
        }
        let record = SprofProc {
            proc: proc.p_endpoint.get(),
            name: *proc.p_name.as_bytes(),
        };
        let base = SPROF_SAMPLE_BUFFER.get() as *mut u8;
        let dst = base.add(offset) as *mut SprofProc;
        core::ptr::write_unaligned(dst, record);
        (*info).mem_used += core::mem::size_of::<SprofProc>() as i32;
    }
}

/// Collect a profiling sample for the current process.
///
/// C: `profile_sample()` — profile.c.
///
/// Called on every tick of the profiling clock. Classifies the sample
/// as idle / system / user and writes it to the sample buffer (system
/// samples only). Updates the counters in `SPROF_INFO`.
///
/// # Arguments
///
/// * `proc` — the currently running process (C: `get_cpulocal_var(proc_ptr)`)
/// * `pc` — the saved program counter from the trap frame (C: `p->p_reg.pc`)
/// * `priv_table` — privilege table for `SYS_PROC` check (C: `priv(p)`)
///
/// # Safety
///
/// Caller must hold the BKL. `SPROF_INFO` accessed via `addr_of_mut!`.
pub unsafe fn profile_sample(proc: &KProcess, pc: u64, priv_table: &PrivTable) {
    unsafe {
        // SAFETY: BKL held; access via addr_of_mut! avoids static_mut_refs.
        let info = SPROF_INFO.get();

        // C: profile.c — are we profiling, and not full?
        if !SPROFILING.load(Ordering::Acquire) || (*info).mem_used == -1 {
            return;
        }

        // C: profile.c — check if enough memory available before writing.
        //
        // C code checks: mem_used + sizeof(sprof_info) + 2*sizeof(sprof_sample)
        //                + 2*sizeof(sprof_sample) > sprof_mem_size
        //
        // NOTE: C has a typo — the second `2*sizeof(struct sprof_sample)` should
        // be `2*sizeof(struct sprof_proc)`. We replicate C's exact check for
        // semantic alignment, even though it's slightly less conservative than
        // intended (sizeof(sprof_sample) < sizeof(sprof_proc) on all platforms).
        let space_needed = (*info).mem_used as usize
            + core::mem::size_of::<SprofInfo>()
            + 2 * core::mem::size_of::<SprofSample>()
            + 2 * core::mem::size_of::<SprofSample>();
        let mem_size = SPROF_MEM_SIZE.load(Ordering::Relaxed);
        if space_needed > mem_size {
            (*info).mem_used = -1;
            return;
        }

        // C: profile.c — classify the sample.
        let endpoint = proc.p_endpoint.get();

        if endpoint == Endpoint::IDLE.get() {
            // C: profile.c — idle sample.
            (*info).idle_samples += 1;
        } else if endpoint == Endpoint::KERNEL.get() || (is_sys_proc_runnable(proc, priv_table)) {
            // C: profile.c — runnable system process.
            //
            // Save proc record if this is the first time we see it
            // (gated by MF_SPROF_SEEN, matching C's p_misc_flags check).
            if !proc.p_misc_flags.is_set(MiscFlagsBits::SPROF_SEEN) {
                proc.p_misc_flags.set(MiscFlagsBits::SPROF_SEEN);
                sprof_save_proc(proc);
            }
            sprof_save_sample(endpoint, pc);
            (*info).system_samples += 1;
        } else {
            // C: profile.c — user process.
            (*info).user_samples += 1;
        }

        // C: profile.c — total samples (always, unless early return).
        (*info).total_samples += 1;
    }
}

/// Check if a process is a runnable system process.
///
/// C: `priv(p)->s_flags & SYS_PROC && proc_is_runnable(p)` — profile.c.
///
/// Extracted as a helper for clarity. Returns `true` if the process has
/// `SYS_PROC` privilege AND is currently runnable.
fn is_sys_proc_runnable(proc: &KProcess, priv_table: &PrivTable) -> bool {
    let priv_id = match proc.priv_id {
        Some(id) => id,
        None => return false,
    };
    let priv_ = match priv_table.get(priv_id) {
        Some(p) => p,
        None => return false,
    };
    priv_.is_sys_proc() && proc.is_runnable()
}

/// Profile clock interrupt handler.
///
/// C: `profile_clock_handler()` — profile.c.
///
/// Called by the trap entry path on each profile clock tick. Collects
/// a sample for the currently running process, then acknowledges the
/// interrupt.
///
/// # Arguments
///
/// * `proc` — the currently running process (C: `get_cpulocal_var(proc_ptr)`)
/// * `pc` — the saved program counter from the trap frame (C: `p->p_reg.pc`)
/// * `priv_table` — privilege table for `SYS_PROC` check
///
/// # Safety
///
/// Caller must hold the BKL. Delegates to `profile_sample` which accesses
/// `static mut` profiling state.
///
/// # Trap entry integration
///
/// The arch-specific trap entry path should call this function when it
/// detects the profile clock IRQ (IRQ8 on x86-64 RTC). The generic
/// `dispatch_hardware_irq` does not pass the saved PC, so the trap entry
/// must call this handler directly with the PC extracted from the trap
/// frame before falling through to the generic IRQ dispatch.
pub unsafe fn profile_clock_handler(proc: &KProcess, pc: u64, priv_table: &PrivTable) {
    unsafe {
        profile_sample(proc, pc, priv_table);
        crate::clock::ack_profile_clock();
    }
}

// ── Profile clock IRQ wiring (C profile.c) ─────────────────────────
//
// C installs `profile_clock_handler` as the hook on the profile clock IRQ
// line (profile.c) and reads the sampled PC from `p->p_reg.pc`, which
// the assembler entry saved into the process context before the handler
// ran. The Rust IRQ path never saves the trap frame into the process
// context, so the PC travels through a one-shot slot instead: the trap
// entry stashes `frame.rip` when the profile clock line fires, and
// [`profile_clock_hook`] consumes it inside the hook chain.

/// Single-flight PC handoff from the trap entry to the profile hook.
///
/// Written by the trap entry (`stash_profile_pc`) when the profile clock
/// line interrupts a context, consumed (swapped back to 0) by
/// [`profile_clock_hook`] inside `IrqManager::dispatch`. A single slot is
/// sound: the profile clock is one line delivered to one CPU, the dispatch
/// machinery masks the line while its hook chain runs, and the chain
/// executes under the BKL the interrupted context held — a second fire
/// cannot interleave before the first handoff is consumed.
pub static PROFILE_TRAP_PC: AtomicU64 = AtomicU64::new(0);

/// Trap-entry side of the PC handoff: record the interrupted `frame.rip`
/// for the next profile tick.
///
/// Callers guard on the profile clock line and `SPROFILING`, so a line
/// fire outside an active profiling run never leaves a stale value here.
pub fn stash_profile_pc(pc: u64) {
    PROFILE_TRAP_PC.store(pc, Ordering::Release);
}

/// The profile clock's entry in the IRQ hook chain.
///
/// C: `profile_clock_handler(irq_hook_t *hook)` — profile.c, the
/// hook `init_profile_clock` installs on CMOS_CLOCK_IRQ. The `IrqHandler`
/// fn-pointer signature cannot carry a BKL witness (same constraint as
/// `clock_irq_handler`), so the root re-takes it here: the chain runs
/// under the BKL the interrupted context held.
pub fn profile_clock_hook(_ctx: &mut IrqHookContext) -> IrqAction {
    let section = unsafe { crate::smp::BklSection::assume_held() };
    let table = crate::proc_table_with(&section);
    let priv_table = crate::priv_table_with(&section);
    let smp = crate::smp_state_with(&section);
    let cur = smp
        .cpu_local(crate::current_cpu_id())
        .and_then(|l| l.proc_ptr);
    let pc = PROFILE_TRAP_PC.swap(0, Ordering::AcqRel);
    profile_clock_tick(cur, pc, table, priv_table);
    IrqAction::Completed
}

/// One profiling tick with explicit state — the hosted-testable core of
/// [`profile_clock_hook`].
///
/// Samples the running process at the stashed PC, then acknowledges the
/// clock line. C profile.c samples `proc_ptr` at `p->p_reg.pc`
/// and acks on every tick; the ack is unconditional because the RTC stops
/// generating interrupts entirely once register C goes unread. A tick
/// with no stashed PC (fire outside an active run) or no running process
/// (pre-scheduler bring-up, where profiling cannot be active anyway)
/// therefore only acks.
pub(crate) fn profile_clock_tick(
    cur_nr: Option<ProcNr>,
    pc: u64,
    table: &ProcessTable,
    priv_table: &PrivTable,
) {
    match cur_nr.and_then(crate::proc_table::nr_to_idx) {
        Some(idx) if pc != 0 => {
            // SAFETY: BKL held (the hook chain runs under the interrupted
            // context's BKL); SPROF_INFO is accessed under the same lock.
            unsafe { profile_clock_handler(&table.procs_slice()[idx], pc, priv_table) };
        }
        _ => {
            crate::clock::ack_profile_clock();
        }
    }
}

// ── Tests ──

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn tsc_per_tick_uses_the_fallback_rate_when_uncalibrated() {
        // TSC_PER_MS is 0 on every production leg (calibration is not ported).
        // Reading the raw static would make cycles/tick, and therefore every
        // reported tick count, exactly zero.
        let rate = crate::clock::effective_tsc_per_ms();
        assert!(rate > 0, "the fallback must never be zero");
        let per_tick = tsc_per_tick_from(rate, crate::clock::DEFAULT_HZ);
        assert!(
            per_tick > 0,
            "uncalibrated must still yield a usable divisor"
        );
    }

    #[test]
    fn tsc_per_tick_matches_c_operand_order() {
        // 1 GHz TSC at 100 Hz: 1e9 cycles/s / 100 ticks/s = 1e7 cycles/tick.
        assert_eq!(tsc_per_tick_from(1_000_000, 100), 10_000_000);
        // A 2 GHz TSC at 1000 Hz: 2e9 / 1000 = 2e6.
        assert_eq!(tsc_per_tick_from(2_000_000, 1000), 2_000_000);
        // The wrong operand order (hz * per_sec / 1000) would give 100_000_000
        // and 2_000_000_000 here; pin the values so a swap is caught.
        assert_ne!(tsc_per_tick_from(1_000_000, 100), 100_000_000);
        // Degenerate inputs stay at 0 instead of panicking.
        assert_eq!(tsc_per_tick_from(0, 100), 0);
        assert_eq!(tsc_per_tick_from(1_000_000, 0), 0);
        assert_eq!(tsc_per_tick_from(u64::MAX / 2, 100), 0);
    }

    /// The payload takes the **virtual** base from the stored `KernelInfo`:
    /// swapping `kern_virt_base` for `kern_phys_base` must fail here.
    #[test]
    fn test_kernel_virt_base_reads_the_virtual_field() {
        let info = minix_boot::KernelInfo {
            report: BootReport {
                memmap: &[],
                reserved_regions: &[],
                source_records: &[],
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                kern_virt_base: minix_types::VirBytes(0xffff_8000_0000_0000),
                kern_phys_base: minix_types::PhysBytes(0x0020_0000),
                kern_size: 0x40_0000,
            },
            authority: minix_boot::RamAuthority::DTB,
        };
        assert_eq!(
            kernel_virt_base_from(Some(&info)),
            Some(0xffff_8000_0000_0000),
            "the payload reports the virtual base, not the physical one"
        );
        assert_eq!(kernel_virt_base_from(None), None);
    }

    /// End to end: the stored `KernelInfo` reaches the payload. Dropping the
    /// global read (`kinfo_payload(None)`) or reading the wrong field must
    /// fail here — the pure functions below cannot catch either.
    #[test]
    fn test_getinfo_kinfo_reads_the_stored_kernel_image() {
        let _boot = crate::test_sync::lock_boot_globals();
        let info = crate::KernelInfo {
            report: BootReport {
                memmap: &[],
                reserved_regions: &[],
                source_records: &[],
                boot_modules: &[],
                platform_sources: &[],
                param_buf: &[],
                kern_virt_base: minix_types::VirBytes(0xffff_8000_0000_0000),
                kern_phys_base: minix_types::PhysBytes(0x0020_0000),
                kern_size: 0x40_0000,
            },
            authority: minix_boot::RamAuthority::DTB,
        };
        crate::store_kernel_info(&info);
        // Drive the real GET_KINFO arm: the seam records the payload the
        // dispatcher assembled, so a broken argument at the call site
        // (`kinfo_payload(None)`) is visible here.
        LAST_KINFO_PAYLOAD.store(0, core::sync::atomic::Ordering::Relaxed);
        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        // SAFETY: `m_type` is set to Getinfo; single-writer test local.
        let gi = unsafe { &mut msg.m_u.m_lsys_krn_sys_getinfo };
        gi.request = GetInfoRequest::KInfo as i32;
        gi.val_ptr = 0x4000;
        gi.val_len = core::mem::size_of::<KinfoStruct>() as i32;
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        // Release the one-shot slot for the other boot-global tests.
        // SAFETY: boot-globals lock held; single writer.
        unsafe { *crate::globals::KERNEL_INFO.get() = None };
        assert_eq!(result, KcallResult::VmSuspend);
        let seen = LAST_KINFO_PAYLOAD.load(core::sync::atomic::Ordering::Relaxed);
        assert_eq!(seen as u64, 0xffff_8000_0000_0000);
        assert_ne!(seen, 0, "GET_KINFO must not report zero");
    }

    #[test]
    fn test_kinfo_payload_field_mapping() {
        // Pins the GET_KINFO payload mapping: swapping user_sp and
        // freepde_start fails this test.
        let info = kinfo_payload(Some(0xffff_8000_0000_0000));
        assert_eq!(info.user_sp, minix_types::USER_STACK_TOP as i64);
        assert_eq!(info.freepde_start, 0);
        assert_eq!(info.vir_kern_start as u64, 0xffff_8000_0000_0000);
        assert_eq!(info.nr_procs, NR_PROCS as i32);
        assert_eq!(info.nr_tasks, NR_TASKS as i32);
        assert_eq!(
            &info.release[..],
            &strlcpy_fixed::<6>(minix_types::OS_RELEASE)[..]
        );
        assert_eq!(
            &info.version[..],
            &strlcpy_fixed::<6>(minix_types::OS_VERSION)[..]
        );
    }

    #[test]
    fn test_kinfo_payload_without_envelope_zeroes_the_address_fields() {
        let info = kinfo_payload(None);
        assert_eq!(info.user_sp, 0);
        assert_eq!(info.freepde_start, 0);
        assert_eq!(info.vir_kern_start, 0);
        // Constants, not envelope-derived: they keep their values.
        assert_eq!(info.nr_procs, NR_PROCS as i32);
        assert_eq!(info.nr_tasks, NR_TASKS as i32);
        assert_eq!(
            &info.release[..],
            &strlcpy_fixed::<6>(minix_types::OS_RELEASE)[..]
        );
        assert_eq!(
            &info.version[..],
            &strlcpy_fixed::<6>(minix_types::OS_VERSION)[..]
        );
    }

    #[test]
    fn test_getinfo_request_try_from() {
        // C: com.h — GET_* macro values
        assert_eq!(GetInfoRequest::try_from(0), Ok(GetInfoRequest::KInfo));
        assert_eq!(GetInfoRequest::try_from(11), Ok(GetInfoRequest::Proc));
        assert_eq!(GetInfoRequest::try_from(15), Ok(GetInfoRequest::LoadInfo));
        assert_eq!(GetInfoRequest::try_from(19), Ok(GetInfoRequest::WhoAmI));
        assert_eq!(GetInfoRequest::try_from(25), Ok(GetInfoRequest::CpuTicks));
        // 7 = GET_KMESSAGES (the new arm in chapter 04 §4.1) → Ok(KMessages).
        assert_eq!(GetInfoRequest::try_from(7), Ok(GetInfoRequest::KMessages));
        assert_eq!(GetInfoRequest::try_from(9), Err(())); // GET_KADDRESSES (not handled)
        assert_eq!(GetInfoRequest::try_from(10), Err(())); // GET_SCHEDINFO (not handled)
        assert_eq!(GetInfoRequest::try_from(99), Err(()));
    }

    // ── GET_MACHINE wire record ──

    #[test]
    fn test_machine_record_publishes_apic_mode_and_acpi_rsdp() {
        let m = machine_record(4, 2, 0x1_0000);
        assert_eq!(m.processors_count, 4);
        assert_eq!(m.bsp_id, 2);
        assert_eq!(m.acpi_rsdp, 0x1_0000);
        assert_eq!(m.padding, 0);
        assert_eq!(m.board_id, 0);
        #[cfg(target_arch = "x86_64")]
        assert_eq!(m.apic_enabled, 1);
        #[cfg(not(target_arch = "x86_64"))]
        assert_eq!(m.apic_enabled, 0);
        // C `struct machine` layout: 4+4+4+4+8+4 = 28, padded to 32.
        assert_eq!(core::mem::size_of::<MachineStruct>(), 32);
    }

    // ── GET_CPUINFO wire record ──

    /// C ABI layout: `struct cpu_info` (i386 archtypes.h) is
    /// 4 × u8 + u32 + u32[2] with natural (unpacked) alignment — 16 bytes,
    /// `freq` at offset 4, `flags` at offset 8. A wrong layout would
    /// silently corrupt every user-space reader of GET_CPUINFO.
    #[test]
    fn test_cpu_info_entry_layout_matches_c() {
        assert_eq!(core::mem::size_of::<CpuInfoEntry>(), 16);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, vendor), 0);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, family), 1);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, model), 2);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, stepping), 3);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, freq), 4);
        assert_eq!(core::mem::offset_of!(CpuInfoEntry, flags), 8);
    }

    /// X86 identity maps onto the C record: vendor codes
    /// (archconst.h: INTEL=0 / AMD=2 / UNKNOWN=0xff), identity
    /// fields copied, ECX/EDX feature bits split across flags[2], freq
    /// stays 0 (no TSC calibration backfill yet).
    #[test]
    fn test_cpu_info_entry_from_x86_identity() {
        use minix_arch::cpu_identity::X86Identity;

        let mk = |vendor| {
            CpuInfoEntry::from(CpuIdentity::X86(X86Identity {
                vendor,
                family: 6,
                model: 142,
                stepping: 10,
                feature_ecx: 0x7654_3210,
                feature_edx: 0xFEBA_EBAD,
            }))
        };

        let intel = mk(X86Vendor::Intel);
        assert_eq!(intel.vendor, CPU_VENDOR_INTEL);
        assert_eq!((intel.family, intel.model, intel.stepping), (6, 142, 10));
        assert_eq!(intel.flags, [0x7654_3210, 0xFEBA_EBAD]);
        assert_eq!(intel.freq, 0);

        assert_eq!(mk(X86Vendor::Amd).vendor, CPU_VENDOR_AMD);
        assert_eq!(mk(X86Vendor::Unknown).vendor, CPU_VENDOR_UNKNOWN);
    }

    /// ARM/RISC-V identities have no counterpart in the C x86 wire shape —
    /// they report CPU_VENDOR_UNKNOWN with zeroed fields (documented ABI;
    /// the typed identity stays reachable via smp::cpu_identity).
    #[test]
    fn test_cpu_info_entry_from_non_x86_is_unknown_zeroed() {
        use minix_arch::cpu_identity::{ArmIdentity, RiscvIdentity};

        let arm = CpuInfoEntry::from(CpuIdentity::Arm(ArmIdentity {
            implementer: 0x41,
            variant: 0,
            arch: 0xF,
            part: 0xD08,
            revision: 3,
        }));
        assert_eq!(arm.vendor, CPU_VENDOR_UNKNOWN);
        assert_eq!(arm.family, 0);
        assert_eq!(arm.model, 0);
        assert_eq!(arm.stepping, 0);
        assert_eq!(arm.freq, 0);
        assert_eq!(arm.flags, [0, 0]);

        let riscv = CpuInfoEntry::from(CpuIdentity::Riscv(RiscvIdentity {
            mvendorid: 0,
            marchid: 0x210,
            mimpid: 0x100,
        }));
        assert_eq!(riscv.vendor, CPU_VENDOR_UNKNOWN);
        assert_eq!(riscv.family, 0);
        assert_eq!(riscv.model, 0);
        assert_eq!(riscv.stepping, 0);
        assert_eq!(riscv.freq, 0);
        assert_eq!(riscv.flags, [0, 0]);
    }

    #[test]
    fn test_build_boot_image_matches_c_layout() {
        // C: table.c — image[] in boot image order; the i-th multiboot
        // module corresponds to image[NR_TASKS + i] and keeps its fixed
        // com.h proc number (com.h), which is not the image order.
        let mut proc_table = crate::test_helpers::test_proc_table();
        for &(name, nr) in crate::proc::KERNEL_TASKS.iter() {
            proc_table.get_mut(nr).unwrap().set_boot_name(name);
        }
        for (i, name) in [
            "ds", "rs", "pm", "sched", "vfs", "memory", "tty", "mib", "vm", "pfs", "mfs", "init",
        ]
        .iter()
        .enumerate()
        {
            proc_table
                .get_mut(BOOT_MODULE_PROC_NRS[i])
                .unwrap()
                .set_boot_name(name);
        }

        let modules: [minix_boot::BootModule; NR_BOOT_MODULES] = [
            minix_boot::BootModule {
                name: "ds",
                start: minix_types::PhysBytes(0x10_0000),
                len: 0x1000,
            },
            minix_boot::BootModule {
                name: "rs",
                start: minix_types::PhysBytes(0x11_0000),
                len: 0x2000,
            },
            minix_boot::BootModule {
                name: "pm",
                start: minix_types::PhysBytes(0x12_0000),
                len: 0x3000,
            },
            minix_boot::BootModule {
                name: "sched",
                start: minix_types::PhysBytes(0x13_0000),
                len: 0x4000,
            },
            minix_boot::BootModule {
                name: "vfs",
                start: minix_types::PhysBytes(0x14_0000),
                len: 0x5000,
            },
            minix_boot::BootModule {
                name: "memory",
                start: minix_types::PhysBytes(0x15_0000),
                len: 0x6000,
            },
            minix_boot::BootModule {
                name: "tty",
                start: minix_types::PhysBytes(0x16_0000),
                len: 0x7000,
            },
            minix_boot::BootModule {
                name: "mib",
                start: minix_types::PhysBytes(0x17_0000),
                len: 0x8000,
            },
            minix_boot::BootModule {
                name: "vm",
                start: minix_types::PhysBytes(0x18_0000),
                len: 0x9000,
            },
            minix_boot::BootModule {
                name: "pfs",
                start: minix_types::PhysBytes(0x19_0000),
                len: 0xA000,
            },
            minix_boot::BootModule {
                name: "mfs",
                start: minix_types::PhysBytes(0x1A_0000),
                len: 0xB000,
            },
            minix_boot::BootModule {
                name: "init",
                start: minix_types::PhysBytes(0x1B_0000),
                len: 0xC000,
            },
        ];

        let image = build_boot_image(&mut proc_table, &modules);

        assert_eq!(image.len(), NR_BOOT_PROCS);
        // Kernel tasks: image[0..NR_TASKS], proc_nr -5..-1, no module data.
        for (i, &(name, nr)) in crate::proc::KERNEL_TASKS.iter().enumerate() {
            assert_eq!(image[i].proc_nr, nr.0);
            assert_eq!(image[i].endpoint, nr.0); // generation 0
            assert_eq!(image[i].start_addr, 0);
            assert_eq!(image[i].len, 0);
            let name_bytes = name.as_bytes();
            assert_eq!(&image[i].proc_name[..name_bytes.len()], name_bytes);
        }
        // Boot modules: image[NR_TASKS + i] with C com.h proc numbers.
        for (i, module) in modules.iter().enumerate() {
            let idx = NR_TASKS + i;
            let nr = BOOT_MODULE_PROC_NRS[i].0;
            assert_eq!(image[idx].proc_nr, nr);
            assert_eq!(image[idx].endpoint, nr); // generation 0
            assert_eq!(image[idx].start_addr, module.start.0);
            assert_eq!(image[idx].len, module.len as u64);
            let name_bytes = module.name.as_bytes();
            assert_eq!(&image[idx].proc_name[..name_bytes.len()], name_bytes);
        }
        // Spot-check the non-contiguous entries (image order ≠ proc numbers).
        assert_eq!(image[NR_TASKS + 0].proc_nr, 6); // DS
        assert_eq!(image[NR_TASKS + 1].proc_nr, 2); // RS
        assert_eq!(image[NR_TASKS + 2].proc_nr, 0); // PM
        assert_eq!(image[NR_TASKS + 8].proc_nr, 8); // VM
        assert_eq!(image[NR_TASKS + 11].proc_nr, 11); // INIT
    }

    #[test]
    fn test_monparams_snapshot_zero_pads_to_c_buffer_size() {
        // C: do_getinfo.c `length = sizeof(kinfo.param_buf)` — the wire
        // length is the fixed 1024-byte buffer (param.h), not the string:
        // the tail past the forwarded bytes reads as zeros (static storage).
        let snap = monparams_snapshot(b"processor=2\n");
        assert_eq!(snap.len(), MULTIBOOT_PARAM_BUF_SIZE);
        assert_eq!(MULTIBOOT_PARAM_BUF_SIZE, 1024); // multiboot.h
        assert_eq!(&snap[..12], b"processor=2\n");
        assert!(snap[12..].iter().all(|&b| b == 0));
        // Exact-size input fills the buffer verbatim.
        let exact = [7u8; MULTIBOOT_PARAM_BUF_SIZE];
        assert_eq!(monparams_snapshot(&exact), exact);
        // Over-long input truncates at the buffer end (the boot-side
        // validation caps param_buf at 1024; this cap stays defensive).
        let long = [9u8; MULTIBOOT_PARAM_BUF_SIZE + 16];
        assert_eq!(monparams_snapshot(&long), [9u8; MULTIBOOT_PARAM_BUF_SIZE]);
        // An empty boot-shim buffer (no load options on this boot path)
        // still yields the full 1024 bytes, zero-padded.
        assert_eq!(monparams_snapshot(&[]), [0u8; MULTIBOOT_PARAM_BUF_SIZE]);
    }

    #[test]
    fn test_getinfo_monparams_copy_uses_c_buffer_length() {
        // C: do_getinfo.c — src = kinfo.param_buf, length =
        // sizeof(kinfo.param_buf) = 1024 regardless of the string length;
        // the common tail (do_getinfo.c) E2BIGs when val_len is
        // shorter. A full-size buffer passes the E2BIG gate and reaches the
        // cross-space copy, which in mock mode misses the page-table walk →
        // VmSuspend; a non-suspended process yields EINVAL.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = Endpoint::from_generation_slot(1, 0);
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let full = copy_monparams(
            ProcNr(0),
            &mut proc_table,
            b"processor=2\n",
            0x4000,
            MULTIBOOT_PARAM_BUF_SIZE as i32,
        );
        assert_eq!(full, KcallResult::VmSuspend);
        // val_len shorter than the fixed buffer → E2BIG, never EINVAL.
        let short = copy_monparams(ProcNr(0), &mut proc_table, b"processor=2\n", 0x4000, 100);
        assert_eq!(short, KcallResult::Ok(E2BIG));
    }

    #[test]
    fn test_trace_request_try_from() {
        // C: ptrace.h — T_* macro values
        assert_eq!(TraceRequest::try_from(-1), Ok(TraceRequest::Stop));
        assert_eq!(TraceRequest::try_from(1), Ok(TraceRequest::GetIns)); // PT_READ_I
        assert_eq!(TraceRequest::try_from(7), Ok(TraceRequest::Resume)); // PT_CONTINUE
        assert_eq!(TraceRequest::try_from(104), Ok(TraceRequest::Step));
        assert_eq!(TraceRequest::try_from(14), Ok(TraceRequest::Syscall)); // PT_SYSCALL
        // PM-handled requests → Err (→ EINVAL in kernel dispatch)
        assert_eq!(TraceRequest::try_from(0), Err(())); // T_OK (PT_TRACE_ME) — PM handles
        assert_eq!(TraceRequest::try_from(8), Err(())); // T_EXIT (PT_KILL) — PM handles
        assert_eq!(TraceRequest::try_from(99), Err(()));
    }

    /// Helper: create a proc_table with one user process activated at `nr`.
    fn make_proc_table_with_user(nr: i32, endpoint_val: i32) -> crate::test_helpers::TestProcTable {
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        if let Some(p) = proc_table.get_mut(ProcNr(nr)) {
            p.p_endpoint = Endpoint(endpoint_val);
            p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        proc_table
    }

    #[test]
    fn test_dispatch_trace_step_clears_proc_stop_and_sets_step_flag() {
        let mut proc_table = make_proc_table_with_user(0, 100);
        // Pre-set PROC_STOP on target.
        proc_table
            .get_mut(ProcNr(0))
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::PROC_STOP);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100; // target endpoint
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Step as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0));
        // Verify side effects.
        let target = proc_table.get(ProcNr(0)).unwrap();
        assert!(target.p_misc_flags.is_set(MiscFlagsBits::STEP));
        assert!(!target.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP));
    }

    #[test]
    fn test_dispatch_trace_resume_clears_proc_stop() {
        // C: do_trace.c — T_RESUME: clear RTS_P_STOP, write data=0.
        let mut proc_table = make_proc_table_with_user(0, 100);
        proc_table
            .get_mut(ProcNr(0))
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::PROC_STOP);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Resume as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0));
        let target = proc_table.get(ProcNr(0)).unwrap();
        assert!(!target.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP));
    }

    #[test]
    fn test_dispatch_trace_stop_sets_proc_stop_and_clears_trace_flags() {
        // C: do_trace.c — T_STOP: set RTS_P_STOP + clear MF_SC_TRACE|MF_STEP.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Stop as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0));
        let target = proc_table.get(ProcNr(0)).unwrap();
        assert!(target.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP));
        assert!(!target.p_misc_flags.is_set(MiscFlagsBits::SC_TRACE));
        assert!(!target.p_misc_flags.is_set(MiscFlagsBits::STEP));
    }

    #[test]
    fn test_dispatch_trace_detach_clears_sc_active_and_proc_stop() {
        // C: do_trace.c — T_DETACH: clear MF_SC_ACTIVE + RTS_P_STOP.
        let mut proc_table = make_proc_table_with_user(0, 100);
        proc_table
            .get_mut(ProcNr(0))
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::PROC_STOP);
        proc_table
            .get_mut(ProcNr(0))
            .unwrap()
            .p_misc_flags
            .set(MiscFlagsBits::SC_ACTIVE);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Detach as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0));
        let target = proc_table.get(ProcNr(0)).unwrap();
        assert!(!target.p_misc_flags.is_set(MiscFlagsBits::SC_ACTIVE));
        assert!(!target.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP));
    }

    #[test]
    fn test_dispatch_trace_syscall_sets_sc_trace_and_clears_proc_stop() {
        // C: do_trace.c — T_SYSCALL: set MF_SC_TRACE + clear RTS_P_STOP.
        let mut proc_table = make_proc_table_with_user(0, 100);
        proc_table
            .get_mut(ProcNr(0))
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::PROC_STOP);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Syscall as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0));
        let target = proc_table.get(ProcNr(0)).unwrap();
        assert!(target.p_misc_flags.is_set(MiscFlagsBits::SC_TRACE));
        assert!(!target.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP));
    }

    #[test]
    fn test_dispatch_trace_exit_returns_einval() {
        // C: do_trace.c — T_EXIT (PT_KILL=8) is NOT in the kernel's
        // switch; it falls to `default: return EINVAL`. T_EXIT is handled
        // by the Process Manager (PM) via SIGKILL, not the kernel.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = 8; // T_EXIT = PT_KILL = 8
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_trace_getins_wired_to_data_copy_vmcheck() {
        // C: do_trace.c — T_GETINS: COPYFROMPROC(tr_addr, &tr_data, sizeof(long)).
        // Wired to `data_copy_vmcheck`. In mock mode
        // the page-table walk always misses (MockPteWalk::walk returns None), so the
        // copy suspends with a Src page fault → KcallResult::VmSuspend, and
        // RTS_VMREQUEST is set on the caller (mirrors C's vm_suspend() path).
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetIns as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    // ── TRACE memory copy tests ──────────────────────────────────
    //
    // C's COPYFROMPROC/COPYTOPROC use virtual_copy (byte-level copy, no
    // alignment requirement). Rust delegates to `data_copy_vmcheck`, which
    // performs the same byte-level copy via direct map + page-table walk. In mock
    // mode the walk always misses, so every copy suspends (VmSuspend) —
    // verifying the copy path is actually invoked rather than short-circuited
    // by an alignment check. Only T_GETUSER/T_SETUSER have C-mandated
    // alignment checks (tested separately below).

    #[test]
    fn test_dispatch_trace_getins_unaligned_no_alignment_check() {
        // C: do_trace.c — COPYFROMPROC is byte-level (no alignment check).
        // Unaligned address must NOT return EFAULT. Wired path suspends
        // (Src page fault) rather than rejecting the address — proving the
        // byte-level copy semantics match C.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetIns as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x1001; // unaligned (1 byte off 8-byte boundary)
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_trace_getdata_aligned_wired_to_data_copy_vmcheck() {
        // C: do_trace.c — T_GETDATA: COPYFROMPROC with aligned addr.
        // Wired to `data_copy_vmcheck`. Mock page-table walk
        // misses → VmSuspend + RTS_VMREQUEST on caller.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetData as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x1000; // aligned
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_trace_setins_unaligned_no_alignment_check() {
        // C: do_trace.c — COPYTOPROC is byte-level (no alignment check).
        // Unaligned address must NOT return EFAULT. Wired path suspends
        // (Dst page fault) rather than rejecting the address.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetIns as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x1003; // unaligned
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_trace_setdata_aligned_wired_to_data_copy_vmcheck() {
        // C: do_trace.c — T_SETDATA: COPYTOPROC with aligned addr.
        // Wired to `data_copy_vmcheck`. Mock page-table walk
        // misses → VmSuspend + RTS_VMREQUEST on caller.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetData as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x1000; // aligned
        msg.m_u.m_lsys_krn_sys_trace.data = 0xDEAD_BEEF; // data to write
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_trace_getuser_rejects_unaligned_address() {
        // C: do_trace.c — `if ((tr_addr & (sizeof(long) - 1)) != 0) return(EFAULT)`.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x4; // unaligned
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EFAULT));
    }

    #[test]
    fn test_dispatch_trace_setuser_rejects_unaligned_address() {
        // C: do_trace.c — alignment check before offset range check.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0x2; // unaligned
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EFAULT));
    }

    #[test]
    fn test_dispatch_trace_setuser_writes_rip() {
        // T_SETUSER writing to rip (offset 56 on x86_64) succeeds.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 56; // rip offset
        msg.m_u.m_lsys_krn_sys_trace.data = 0xdead_beef;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0), "writing rip should succeed");
    }

    #[test]
    fn test_dispatch_trace_setuser_rejects_segment_register() {
        // T_SETUSER writing to cs (offset 8 on x86_64) is protected → EFAULT.
        // C: do_trace.c — segment registers (cs/ds/es/fs/gs/ss) are
        // protected because writing them could crash the kernel at context
        // switch.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 8; // cs offset (protected)
        msg.m_u.m_lsys_krn_sys_trace.data = 0x10;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EFAULT));
    }

    #[test]
    fn test_dispatch_trace_setuser_psw_succeeds() {
        // T_SETUSER writing to psw (offset 0) succeeds — PSW is writable
        // with user-bit masking (C: SETPSW). The arch layer applies
        // PSW_USER_MASK internally.
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::SetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = 0; // psw offset
        msg.m_u.m_lsys_krn_sys_trace.data = 0x0200; // IF (bit 9)
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(0), "writing psw should succeed");
    }

    #[test]
    fn test_dispatch_trace_rejects_invalid_request() {
        let mut proc_table = make_proc_table_with_user(0, 100);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = 99; // out of range
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_trace_rejects_invalid_target_endpoint() {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 9999; // not in proc table
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Step as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_trace_rejects_kernel_target() {
        use crate::proc::proc_nr::KERNEL;
        // KERNEL = -1; endpoint_to_nr rejects negative endpoints, so we
        // manually activate a kernel slot and test that is_kernel(nr) triggers EPERM.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        if let Some(p) = proc_table.get_mut(KERNEL) {
            p.p_endpoint = Endpoint(50);
            p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 50;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::Step as i32;
        let result = dispatch_trace(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &crate::test_helpers::test_priv_table(),
        );
        // ProcessTable::is_kernel(KERNEL=-1) returns true → EPERM.
        assert_eq!(result, KcallResult::Ok(EPERM));
    }

    #[test]
    fn test_dispatch_trace_getuser_priv_struct() {
        // C: do_trace.c — T_GETUSER reading from priv struct.
        // When tr_addr exceeds sizeof(ProcInfoStruct) (aligned up), the
        // read should fall through to the priv struct snapshot.
        let (mut proc_table, priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        let proc_size = core::mem::size_of::<ProcInfoStruct>() as u64;
        let priv_offset = 0u64; // s_proc_nr is first field of PrivInfoStruct
        let tr_addr = ((proc_size + 7) & !7) + priv_offset;
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = tr_addr as u64;
        let result = dispatch_trace(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(
            result,
            KcallResult::Ok(0),
            "priv-struct read should succeed"
        );
        // The first field of PrivInfoStruct is s_proc_nr (i32). For slot 0
        // with assign_static(0), s_proc_nr should be 0.
        msg.debug_check_m_type_any(&[Syscall::Trace as i32]);
        // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
        let reply = unsafe { msg.m_u.m_lsys_krn_sys_trace.data };
        assert_eq!(reply & 0xFFFF_FFFF, 0, "s_proc_nr should be 0 for slot 0");
    }

    #[test]
    fn test_dispatch_trace_getuser_priv_struct_out_of_range() {
        // C: do_trace.c — priv-struct offset beyond sizeof(struct priv)
        // returns EFAULT.
        let (mut proc_table, priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_type = Syscall::Trace as i32;
        let proc_size = core::mem::size_of::<ProcInfoStruct>() as u64;
        let priv_size = core::mem::size_of::<PrivInfoStruct>() as u64;
        let tr_addr = ((proc_size + 7) & !7) + priv_size; // one past end
        msg.m_u.m_lsys_krn_sys_trace.endpt = 100;
        msg.m_u.m_lsys_krn_sys_trace.request = TraceRequest::GetUser as i32;
        msg.m_u.m_lsys_krn_sys_trace.address = tr_addr;
        let result = dispatch_trace(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(result, KcallResult::Ok(EFAULT));
    }

    // ── dispatch_update tests ───────────────────────────────────────

    /// Helper: set up a ProcessTable with two active SYS_PROC slots.
    /// Returns (proc_table, priv_table, src_endpoint, dst_endpoint).
    fn make_two_sys_procs(
        src_slot: usize,
        src_endpoint: i32,
        dst_slot: usize,
        dst_endpoint: i32,
    ) -> (
        crate::test_helpers::TestProcTable,
        crate::test_helpers::TestPrivTable,
    ) {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        use crate::proc::RtsFlagsBits;
        // Activate both slots and assign a SYS_PROC privilege to each.
        for (slot_i32, ep) in [
            (src_slot as i32, src_endpoint),
            (dst_slot as i32, dst_endpoint),
        ] {
            if let Some(p) = proc_table.get_mut(ProcNr(slot_i32)) {
                p.p_endpoint = Endpoint(ep);
                p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE); // mark slot occupied
                p.p_rts_flags.set(RtsFlagsBits::NO_PRIV); // not in kernel
                p.p_rts_flags.clear(RtsFlagsBits::SIG_PENDING);
                p.p_rts_flags.clear(RtsFlagsBits::SENDING);
                p.p_rts_flags.clear(RtsFlagsBits::RECEIVING);
                let pid = priv_table
                    .assign_static(ProcNr(slot_i32))
                    .expect("static priv slot");
                if let Some(kpriv) = priv_table.get_mut(pid) {
                    kpriv.flags.s_flags = crate::capability::ProcessCapability::SYS_PROC;
                }
                p.priv_id = Some(pid);
            }
        }
        (proc_table, priv_table)
    }

    #[test]
    fn test_dispatch_update_rejects_none_src_endpoint() {
        // C: do_update.c — isokendpt fails → EINVAL.
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = minix_types::Endpoint::NONE.0; // src = NONE
        msg.m_u.m_m1.m1i2 = 200;
        msg.m_u.m_m1.m1i3 = 0;
        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_update_rejects_self_swap() {
        // src == dst is nonsensical and would corrupt state. Rust rejects
        // it explicitly with EINVAL. C's assert would have crashed.
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = 100; // src = 100
        msg.m_u.m_m1.m1i2 = 100; // dst = 100 (same)
        msg.m_u.m_m1.m1i3 = 0;
        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_update_rejects_busy_process() {
        // C: do_update.c — proc_is_updatable returns false
        // when the process has NO_PRIV unset AND no SIG_PENDING AND
        // not in (RECEIVING && !SENDING) state. Make src be in
        // "kernel mode" (NO_PRIV unset), no sig pending, no receiving.
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        use crate::proc::RtsFlagsBits;
        if let Some(p) = proc_table.get_mut(ProcNr(0)) {
            p.p_rts_flags.clear(RtsFlagsBits::NO_PRIV); // in kernel mode
            p.p_rts_flags.clear(RtsFlagsBits::SIG_PENDING);
            p.p_rts_flags.clear(RtsFlagsBits::RECEIVING);
        }
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = 100;
        msg.m_u.m_m1.m1i2 = 200;
        msg.m_u.m_m1.m1i3 = 0;
        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(EBUSY));
    }

    #[test]
    fn test_dispatch_update_quiescent_swaps_slots() {
        // Both processes are quiescent — proc_is_updatable is true for both.
        // The swap exchanges runtime state while preserving the identity
        // fields (endpoint, nr, priv_id, caller_q, etc.).
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = 100;
        msg.m_u.m_m1.m1i2 = 200;
        msg.m_u.m_m1.m1i3 = 0;
        // Verify pre-swap endpoints
        assert_eq!(proc_table.get(ProcNr(0)).unwrap().p_endpoint, Endpoint(100));
        assert_eq!(proc_table.get(ProcNr(1)).unwrap().p_endpoint, Endpoint(200));

        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(0), "swap should succeed");

        // Post-swap: identity fields preserved (endpoint, nr stay in original slot)
        assert_eq!(proc_table.get(ProcNr(0)).unwrap().p_endpoint, Endpoint(100));
        assert_eq!(proc_table.get(ProcNr(0)).unwrap().p_nr, ProcNr(0));
        assert_eq!(proc_table.get(ProcNr(1)).unwrap().p_endpoint, Endpoint(200));
        assert_eq!(proc_table.get(ProcNr(1)).unwrap().p_nr, ProcNr(1));
    }

    #[test]
    fn test_dispatch_update_reanchors_vmrequest_chain_entry() {
        // C: do_update.c + do_update.c — end-to-end wiring: a
        // VMREQUEST process suspended in the vmrequest chain is updated; the
        // content swap moves it to the other slot and the chain entry must
        // be re-anchored to that slot (a lost re-anchor leaves the chain
        // pointing at a process with no pending request).
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = 100; // src endpoint
        msg.m_u.m_m1.m1i2 = 200; // dst endpoint
        msg.m_u.m_m1.m1i3 = 0;

        use crate::vm::{VmCheckParams, VmSuspendContext, VmSuspendState, VmSuspendType};
        use minix_types::VirBytes;
        // The process at dst slot (nr 1) is suspended in a VM request and
        // enqueued — pre-swap the chain anchors it at its own slot.
        {
            let p = proc_table.get_mut(ProcNr(1)).unwrap();
            p.p_rts_flags.set(RtsFlagsBits::VMREQUEST);
            let target_ep = p.p_endpoint;
            p.p_vm_suspend = Some(VmSuspendContext {
                saved_m_user: None,
                resume_skip_eager_reply: false,
                state: VmSuspendState::Pending,
                suspend_type: VmSuspendType::KernelCall,
                target: target_ep,
                check_params: VmCheckParams {
                    start: VirBytes(0x2000),
                    length: VirBytes(0x100),
                    write_flag: false,
                },
                saved_msg: Default::default(),
                copy_context: None,
            });
        }
        proc_table.vm_enqueue(ProcNr(1));

        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(0), "swap should succeed");

        // Post-swap the requesting process lives at the src slot (nr 0):
        // its VMREQUEST flag moved there with the content swap, and the
        // chain must now anchor THAT slot.
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST),
            "VMREQUEST flag follows the process to the src slot"
        );
        let head = proc_table.vm_request_queue().head();
        assert_eq!(
            head,
            Some(ProcNr(
                crate::proc_table::nr_to_idx(ProcNr(0)).unwrap() as i32
            )),
            "chain must be re-anchored to the slot now holding the process"
        );
        // The re-anchored entry still carries the pending request.
        assert!(proc_table.get(ProcNr(0)).unwrap().p_vm_suspend.is_some());
    }

    #[test]
    fn test_dispatch_update_preserves_alarm_timers_per_slot() {
        // C: do_update.c — adjust_priv_slot restores s_alarm_timer so the
        // armed alarm stays with its PRIV SLOT across the content swap. The
        // clock chain (ClockState::timers_head + AlarmTimerNode::next, both
        // PrivId-anchored) references slots, so a lost restore would make the
        // chain read the swapped-in timer of the other process.
        let (mut proc_table, mut priv_table) = make_two_sys_procs(0, 100, 1, 200);
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = 100;
        msg.m_u.m_m1.m1i2 = 200;
        msg.m_u.m_m1.m1i3 = 0;

        // Arm a distinct alarm on each priv slot (values chosen so a lost
        // restore would swap them and fail the assert).
        let src_pid = proc_table.get(ProcNr(0)).unwrap().priv_id.unwrap();
        let dst_pid = proc_table.get(ProcNr(1)).unwrap().priv_id.unwrap();
        priv_table
            .get_mut(src_pid)
            .unwrap()
            .runtime
            .s_alarm_timer
            .exp_time = 1111;
        priv_table
            .get_mut(src_pid)
            .unwrap()
            .runtime
            .s_alarm_timer
            .action = Some(crate::clock::TimerAction::NotifyAlarm {
            endpoint: Endpoint(100),
        });
        priv_table
            .get_mut(dst_pid)
            .unwrap()
            .runtime
            .s_alarm_timer
            .exp_time = 2222;
        priv_table
            .get_mut(dst_pid)
            .unwrap()
            .runtime
            .s_alarm_timer
            .action = Some(crate::clock::TimerAction::NotifyAlarm {
            endpoint: Endpoint(200),
        });

        let result = dispatch_update(ProcNr(0), &mut proc_table, &msg, &mut priv_table);
        assert_eq!(result, KcallResult::Ok(0), "swap should succeed");

        // Post-swap: each slot retains its own armed alarm.
        let src_t = priv_table.get(src_pid).unwrap().runtime.s_alarm_timer;
        let dst_t = priv_table.get(dst_pid).unwrap().runtime.s_alarm_timer;
        assert_eq!(src_t.exp_time, 1111, "src slot alarm must stay at src slot");
        assert_eq!(
            src_t.action,
            Some(crate::clock::TimerAction::NotifyAlarm {
                endpoint: Endpoint(100)
            })
        );
        assert_eq!(dst_t.exp_time, 2222, "dst slot alarm must stay at dst slot");
        assert_eq!(
            dst_t.action,
            Some(crate::clock::TimerAction::NotifyAlarm {
                endpoint: Endpoint(200)
            })
        );
    }

    #[test]
    fn test_proc_is_updatable_user_mode_returns_true() {
        // C: do_update.c — `RTS_NO_PRIV` set means user-mode (no
        // kernel privilege). proc_is_updatable allows user-mode processes.
        let mut proc_table = crate::test_helpers::test_proc_table();
        use crate::proc::RtsFlagsBits;
        if let Some(p) = proc_table.get_mut(ProcNr(0)) {
            p.p_endpoint = Endpoint(100);
            p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            p.p_rts_flags.set(RtsFlagsBits::NO_PRIV); // user-mode (no priv)
            p.p_rts_flags.clear(RtsFlagsBits::SIG_PENDING);
            p.p_rts_flags.clear(RtsFlagsBits::RECEIVING);
        }
        let p = proc_table.get(ProcNr(0)).unwrap();
        assert!(proc_is_updatable(p));
    }

    #[test]
    fn test_proc_is_updatable_receiving_only_returns_true() {
        // In kernel mode, no sig pending, RECEIVING without SENDING.
        // The C macro returns true via the third clause (RECEIVING && !SENDING):
        // a process blocked on receive is "updatable" because the swap will
        // preserve its receive state and the kernel will redrive it.
        let mut proc_table = crate::test_helpers::test_proc_table();
        use crate::proc::RtsFlagsBits;
        if let Some(p) = proc_table.get_mut(ProcNr(0)) {
            p.p_endpoint = Endpoint(100);
            p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            p.p_rts_flags.clear(RtsFlagsBits::NO_PRIV); // in kernel
            p.p_rts_flags.clear(RtsFlagsBits::SIG_PENDING);
            p.p_rts_flags.set(RtsFlagsBits::RECEIVING);
            p.p_rts_flags.clear(RtsFlagsBits::SENDING);
        }
        let p = proc_table.get(ProcNr(0)).unwrap();
        assert!(proc_is_updatable(p));
    }

    #[test]
    fn test_proc_is_updatable_kernel_blocked_returns_false() {
        // In kernel mode, no sig pending, no RECEIVING/SENDING.
        // proc_is_updatable returns false: the process is actively
        // executing kernel code and cannot be swapped safely.
        let mut proc_table = crate::test_helpers::test_proc_table();
        use crate::proc::RtsFlagsBits;
        if let Some(p) = proc_table.get_mut(ProcNr(0)) {
            p.p_endpoint = Endpoint(100);
            p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            p.p_rts_flags.clear(RtsFlagsBits::NO_PRIV); // in kernel
            p.p_rts_flags.clear(RtsFlagsBits::SIG_PENDING);
            p.p_rts_flags.clear(RtsFlagsBits::RECEIVING);
            p.p_rts_flags.clear(RtsFlagsBits::SENDING);
        }
        let p = proc_table.get(ProcNr(0)).unwrap();
        assert!(!proc_is_updatable(p));
    }

    #[test]
    fn test_getinfo_proc_self_replaces_with_caller_endpoint() {
        use crate::proc::RtsFlagsBits;

        let mut proc_table = crate::test_helpers::test_proc_table();
        // Activate slot 0 so endpoint_to_nr succeeds for caller's endpoint
        let caller_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = caller_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }

        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        // Set request = GET_PROC (11), val_len2_e = SELF (-1)
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Proc as i32;
        msg.m_u.m_m1.m1p3 = Endpoint::SELF.0 as u64; // val_len2_e = SELF
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        // Endpoint is valid (SELF replaced with caller's). data_copy_vmcheck
        // wired to `data_copy_vmcheck`. In mock mode the page-table walk
        // always misses, so the copy suspends → VmSuspend + RTS_VMREQUEST.
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    /// `dispatch_getinfo` must reach `getinfo_kinfo` and its cross-space copy:
    /// replacing the `&info` argument with a different payload (or bypassing
    /// `copy_struct_to_caller`) must fail here. Short `val_len` takes the
    /// E2BIG branch before any copy; a full-length buffer reaches the wired
    /// copy, which in mock mode misses the page-table walk → VmSuspend.
    #[test]
    fn test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck() {
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        // Use the getinfo payload layout: `m1` maps val_ptr to offset 16
        // (val_len), so the union view is the only correct one.
        // SAFETY: `m_type` is set to Getinfo; single-writer test local.
        let gi = unsafe { &mut msg.m_u.m_lsys_krn_sys_getinfo };
        gi.request = GetInfoRequest::KInfo as i32;
        gi.val_ptr = 0x4000;
        // Short val_len: the fixed-size payload exceeds it → E2BIG, no copy.
        gi.val_len = core::mem::size_of::<KinfoStruct>() as i32 - 1;
        let short = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(short, KcallResult::Ok(E2BIG));
        // Full val_len: the copy is wired, so mock VM suspends.
        // SAFETY: as above; same test-local union view.
        let gi = unsafe { &mut msg.m_u.m_lsys_krn_sys_getinfo };
        gi.val_len = core::mem::size_of::<KinfoStruct>() as i32;
        let full = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(full, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_proc_returns_proc_info() {
        // GET_PROC with a valid endpoint: data_copy_vmcheck is wired, so the
        // result is VmSuspend (mock page-table walk misses) rather than ENOSYS.
        use crate::proc::RtsFlagsBits;

        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }

        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        // Set request = GET_PROC (11), val_len2_e = valid endpoint
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Proc as i32;
        msg.m_u.m_m1.m1p3 = target_ep.0 as u64; // val_len2_e = valid endpoint
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_proc_invalid_endpoint_returns_einval() {
        // C: do_getinfo.c — GET_PROC with invalid endpoint → EINVAL.

        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Proc as i32;
        msg.m_u.m_m1.m1p3 = 9999u64; // val_len2_e = invalid
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_getinfo_proctab_wired_to_data_copy_vmcheck() {
        // GET_PROCTAB: chunked copy is wired. Mock page-table walk misses on the
        // very first element → VmSuspend + RTS_VMREQUEST.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::ProcTab as i32;
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_priv_wired_to_data_copy_vmcheck() {
        // GET_PRIV with a valid endpoint + assigned privilege: the priv
        // snapshot is built and data_copy_vmcheck suspends in mock mode.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        let target_ep = Endpoint::from_generation_slot(1, 0);
        let pid = priv_table
            .assign_static(ProcNr(0))
            .expect("static priv slot");
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            target.priv_id = Some(pid);
        }
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Priv as i32;
        msg.m_u.m_m1.m1p3 = target_ep.0 as u64;
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_privtab_wired_to_data_copy_vmcheck() {
        // GET_PRIVTAB: chunked copy is wired. First element suspends.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::PrivTab as i32;
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_regs_wired_to_data_copy_vmcheck() {
        // GET_REGS with a valid endpoint: cpu_context raw-byte copy is wired.
        use crate::proc::RtsFlagsBits;
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Regs as i32;
        msg.m_u.m_m1.m1p3 = target_ep.0 as u64;
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::VmSuspend);
        assert!(
            proc_table
                .get(ProcNr(0))
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::VMREQUEST)
        );
    }

    #[test]
    fn test_dispatch_getinfo_regs_invalid_endpoint_returns_einval() {
        // C: do_getinfo.c — GET_REGS with invalid endpoint → EINVAL.

        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Regs as i32;
        msg.m_u.m_m1.m1p3 = 9999u64; // val_len2_e = invalid
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    /// C wipes a randomness bin only after the copy succeeds
    /// (`do_getinfo.c`: `if (r != OK) return r;` precedes
    /// `krandom.bin[wipe_rnd_bin].r_size = 0`). Wiping first would destroy
    /// the source on E2BIG, so the caller's retry would see ENOENT.
    #[test]
    fn test_getinfo_randomness_bin_keeps_the_bin_when_the_copy_fails() {
        // SAFETY: single-threaded test; reset then initialise the global.
        unsafe { *crate::globals::KRANDOM.get() = crate::krandom::KRandomness::new() };
        crate::krandom::init();
        let bin = 3usize;
        // SAFETY: single-threaded test, init() ran above.
        let kr = unsafe { crate::krandom::krandom() };
        kr.bin[bin].r_size = crate::krandom::RANDOM_ELEMENTS as i32;

        let mut proc_table = crate::test_helpers::test_proc_table();
        // val_len below the bin size takes the E2BIG branch before any copy.
        let result = getinfo_randomness_bin(ProcNr(0), &mut proc_table, bin as i32, 0x4000, 8);
        assert_eq!(result, KcallResult::Ok(E2BIG));

        // SAFETY: single-threaded test.
        let kr = unsafe { crate::krandom::krandom() };
        assert_eq!(
            kr.bin[bin].r_size,
            crate::krandom::RANDOM_ELEMENTS as i32,
            "a failed copy must not wipe the bin (C wipes after success)"
        );
    }

    #[test]
    fn test_getinfo_priv_rejects_invalid_endpoint() {
        // C: do_getinfo.c — GET_PRIV: same endpoint validation as GET_PROC.

        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Getinfo as i32;
        // Set request = GET_PRIV (17), val_len2_e = invalid endpoint
        msg.m_u.m_m1.m1i1 = GetInfoRequest::Priv as i32;
        msg.m_u.m_m1.m1p3 = 9999u64; // val_len2_e = invalid
        let result = dispatch_getinfo(
            ProcNr(0),
            &mut proc_table,
            &mut msg,
            &priv_table,
            &crate::clock::ClockState::new(),
        );
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    // ── SPROF input validation tests ──

    /// Test-only spinlock for SPROFILING state-machine tests.
    ///
    /// SPROFILING is a process-wide static that is mutated by every
    /// `dispatch_profile` call. Cargo's test harness runs tests in parallel
    /// by default; without explicit synchronization, parallel sprof tests
    /// race on the static. We use a simple AtomicBool-based spin lock
    /// (no_std compatible) to serialize test-side setup/teardown.
    ///
    /// # Why not just rely on `AtomicBool` for SPROFILING itself?
    ///
    /// `SPROFILING: AtomicBool` ensures individual load/store atomicity,
    /// but cannot enforce "set → dispatch → assert" as a single test
    /// transaction. A second test running between our `store(true)` and
    /// our dispatch would observe `true` and possibly corrupt the
    /// assertion. The spin lock guarantees test isolation.
    #[cfg(test)]
    static SPROF_TEST_LOCK: AtomicBool = AtomicBool::new(false);

    /// Acquire the SPROF_TEST_LOCK spinlock and reset SPROFILING.
    ///
    /// Returns the previous lock state (false=acquired). The caller must
    /// release the lock at the end of the test by calling
    /// `sprof_test_teardown`. This function busy-waits until the lock is
    /// acquired; tests run briefly so contention is rare in practice.
    #[cfg(test)]
    fn sprof_test_setup() -> bool {
        while SPROF_TEST_LOCK
            .compare_exchange(false, true, Ordering::AcqRel, Ordering::Acquire)
            .is_err()
        {
            core::hint::spin_loop();
        }
        SPROFILING.store(false, Ordering::Release);
        true
    }

    /// Release the SPROF_TEST_LOCK spinlock.
    #[cfg(test)]
    fn sprof_test_teardown() {
        SPROFILING.store(false, Ordering::Release);
        SPROF_TEST_LOCK.store(false, Ordering::Release);
    }

    #[test]
    fn test_sprof_rejects_unknown_action() {
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = 99; // unknown action
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_start_rejects_invalid_endpoint() {
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = 9999; // invalid endpoint
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = ProfIntrType::Rtc as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_start_rejects_unknown_intr_type() {
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Activate a slot so endpoint validation passes
        let target_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target
                .p_rts_flags
                .clear(crate::proc::RtsFlagsBits::SLOT_FREE);
        }

        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = target_ep.0;
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = 99; // unknown intr_type
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_start_valid_returns_ok() {
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target
                .p_rts_flags
                .clear(crate::proc::RtsFlagsBits::SLOT_FREE);
        }

        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = target_ep.0;
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = ProfIntrType::Rtc as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        // Validation passes, init_profile_clock wired → OK (0)
        assert_eq!(result, KcallResult::Ok(0));
        // SPROFILING must remain true after successful START
        assert!(SPROFILING.load(Ordering::Acquire));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_start_clears_seen_flags() {
        // C: do_sprofile.c — clean_seen_flag() clears MF_SPROF_SEEN on
        // every proc before profiling starts, so profile_sample's
        // "first sample" gating saves proc records again this run.
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_ep = Endpoint::from_generation_slot(1, 0);
        if let Some(target) = proc_table.get_mut(ProcNr(0)) {
            target.p_endpoint = target_ep;
            target
                .p_rts_flags
                .clear(crate::proc::RtsFlagsBits::SLOT_FREE);
            // Simulate a flag left set by a previous profiling run.
            target.p_misc_flags.set(MiscFlagsBits::SPROF_SEEN);
        }

        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = target_ep.0;
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = ProfIntrType::Rtc as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(0));

        // clean_seen_flag ran: every proc slot's SPROF_SEEN is cleared.
        assert!(
            proc_table
                .iter()
                .all(|p| !p.p_misc_flags.is_set(MiscFlagsBits::SPROF_SEEN))
        );
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_stop_returns_ebusy_when_not_running() {
        // C: do_sprofile.c — PROF_STOP without prior PROF_START yields EBUSY.
        // Sole test for that edge; ENOSYS needs SPROFILING pre-set.
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Stop as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EBUSY));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_stop_after_start_returns_ok_or_vmsuspend() {
        // PROF_STOP after PROF_START now reaches the data_copy path.
        // In mock mode, the page table walk returns None (page fault),
        // causing data_copy_vmcheck to return VmSuspend.
        // On real hardware, it would return OK after copying sprof_info.
        let _lock = sprof_test_setup();
        // Simulate PROF_START having succeeded: set SPROFILING + state.
        SPROFILING.store(true, Ordering::Release);
        // Set up SPROF state (normally done by PROF_START).
        SPROF_EP.store(100, Ordering::Relaxed);
        SPROF_INFO_ADDR.store(0x1000, Ordering::Relaxed);
        SPROF_DATA_ADDR.store(0x2000, Ordering::Relaxed);
        // SAFETY: BKL is held (simulated by test lock); SPROF_INFO accessed via addr_of_mut!.
        let info = SPROF_INFO.get();
        unsafe {
            *info = SprofInfo::default();
        }
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Stop as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        // In mock mode: VmSuspend (page table walk fails).
        // On real hardware: Ok(OK) (data_copy succeeds).
        // We accept either outcome; the key assertion is that SPROFILING
        // is cleared (STOP was reached and processed).
        assert!(
            result == KcallResult::VmSuspend || result == KcallResult::Ok(OK),
            "expected VmSuspend or Ok(OK), got {:?}",
            result
        );
        // After STOP, SPROFILING must be cleared.
        assert!(!SPROFILING.load(Ordering::Acquire));
        sprof_test_teardown();
    }

    // ── EBUSY state machine tests ───────────────────────────────────

    #[test]
    fn test_sprof_double_start_returns_ebusy() {
        // C: do_sprofile.c — second PROF_START while already running → EBUSY.
        // We simulate "already running" by manually setting SPROFILING=true
        // (mimicking the timer init that would have set it).
        let _lock = sprof_test_setup();
        SPROFILING.store(true, Ordering::Release);
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = 100;
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = ProfIntrType::Rtc as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EBUSY));
        sprof_test_teardown();
    }

    #[test]
    fn test_sprof_start_rollback_on_invalid_endpoint() {
        // After PROF_START validation failure (invalid endpoint), the
        // SPROFILING flag must be rolled back to false so a future
        // PROF_START is not poisoned.
        let _lock = sprof_test_setup();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Sprof as i32;
        msg.m_u.m_lsys_krn_sys_sprof.action = ProfAction::Start as i32;
        msg.m_u.m_lsys_krn_sys_sprof.endpt = 9999; // invalid
        msg.m_u.m_lsys_krn_sys_sprof.intr_type = ProfIntrType::Rtc as i32;
        let result = dispatch_profile(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
        // Verify rollback.
        assert!(!SPROFILING.load(Ordering::Acquire));
        sprof_test_teardown();
    }

    // ── profile_sample tests ──

    /// Helper: set up profiling state for sample collection tests.
    ///
    /// Sets SPROFILING=true, resets SPROF_INFO to default, and sets
    /// SPROF_MEM_SIZE to a reasonable value. Returns a guard that
    /// tears down on drop.
    fn profile_sample_setup(mem_size: usize) -> impl Drop {
        let lock = sprof_test_setup();
        SPROFILING.store(true, Ordering::Release);
        SPROF_MEM_SIZE.store(mem_size, Ordering::Relaxed);
        // SAFETY: BKL is held (simulated by test lock); SPROF_INFO accessed via addr_of_mut!.
        let info = SPROF_INFO.get();
        unsafe {
            *info = SprofInfo::default();
        }
        // Return a guard that calls sprof_test_teardown on drop.
        struct ProfileSampleGuard;
        impl Drop for ProfileSampleGuard {
            fn drop(&mut self) {
                SPROF_MEM_SIZE.store(0, Ordering::Relaxed);
                // SAFETY: test lock is still held (sprof_test_setup guard).
                let info = SPROF_INFO.get();
                unsafe {
                    *info = SprofInfo::default();
                }
                SPROFILING.store(false, Ordering::Release);
                sprof_test_teardown();
            }
        }
        let _ = lock;
        ProfileSampleGuard
    }

    #[test]
    fn test_profile_sample_noop_when_not_profiling() {
        // C: profile.c — `if (!sprofiling) return`.
        let _lock = sprof_test_setup();
        // SPROFILING is false (not set).
        let priv_table = crate::test_helpers::test_priv_table();
        let proc = KProcess::new(ProcNr(0), Endpoint(100));
        // SAFETY: BKL is held (test lock); SPROF_INFO is in default state.
        unsafe {
            profile_sample(&proc, 0xDEAD, &priv_table);
        }
        // No counters should have changed.
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.total_samples, 0);
        assert_eq!(info.mem_used, 0);
        sprof_test_teardown();
    }

    #[test]
    fn test_profile_sample_noop_when_buffer_full() {
        // C: profile.c — `if (sprof_info.mem_used == -1) return`.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        // SAFETY: BKL is held; SPROF_INFO accessed via addr_of_mut!.
        let info = SPROF_INFO.get();
        unsafe {
            (*info).mem_used = -1;
        }
        let priv_table = crate::test_helpers::test_priv_table();
        let proc = KProcess::new(ProcNr(0), Endpoint(100));
        // SAFETY: BKL is held.
        unsafe {
            profile_sample(&proc, 0xDEAD, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.total_samples, 0);
        assert_eq!(info.mem_used, -1);
    }

    #[test]
    fn test_profile_sample_idle_increments_idle_samples() {
        // C: profile.c — `if (p->p_endpoint == IDLE) idle_samples++`.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let priv_table = crate::test_helpers::test_priv_table();
        let proc = KProcess::new(ProcNr(0), Endpoint::IDLE);
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0x1000, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.idle_samples, 1);
        assert_eq!(info.system_samples, 0);
        assert_eq!(info.user_samples, 0);
        assert_eq!(info.total_samples, 1);
        // No buffer writes for idle samples.
        assert_eq!(info.mem_used, 0);
    }

    #[test]
    fn test_profile_sample_kernel_endpoint_saves_system_sample() {
        // C: profile.c — `if (p->p_endpoint == KERNEL)`.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let priv_table = crate::test_helpers::test_priv_table();
        let proc = KProcess::new(ProcNr(0), Endpoint::KERNEL);
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0xBADC0DE, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.system_samples, 1);
        assert_eq!(info.idle_samples, 0);
        assert_eq!(info.user_samples, 0);
        assert_eq!(info.total_samples, 1);
        // Should have written a SprofProc record + a SprofSample record.
        let expected = core::mem::size_of::<SprofProc>() + core::mem::size_of::<SprofSample>();
        assert_eq!(info.mem_used as usize, expected);
    }

    #[test]
    fn test_profile_sample_user_process_increments_user_samples() {
        // C: profile.c — user process (not SYS_PROC or not runnable).
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let priv_table = crate::test_helpers::test_priv_table();
        // A user process with no priv_id → is_sys_proc_runnable returns false.
        let proc = KProcess::new(ProcNr(0), Endpoint(100));
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0x2000, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.user_samples, 1);
        assert_eq!(info.system_samples, 0);
        assert_eq!(info.idle_samples, 0);
        assert_eq!(info.total_samples, 1);
        // No buffer writes for user samples.
        assert_eq!(info.mem_used, 0);
    }

    #[test]
    fn test_profile_sample_runnable_sys_proc_saves_sample_and_proc() {
        // C: profile.c — `priv(p)->s_flags & SYS_PROC && proc_is_runnable(p)`.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let mut priv_table = crate::test_helpers::test_priv_table();
        // Set up privilege slot 0 with SYS_PROC flag.
        if let Some(p) = priv_table.get_mut(0u16) {
            p.flags.s_flags |= crate::capability::ProcessCapability::SYS_PROC;
        }
        let mut proc = crate::test_helpers::scratch_kproc(KProcess::new(ProcNr(0), Endpoint(50)));
        proc.priv_id = Some(0u16);
        // Make the process runnable (clear SLOT_FREE).
        proc.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0x3000, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.system_samples, 1);
        assert_eq!(info.total_samples, 1);
        // Should have written SprofProc + SprofSample.
        let expected = core::mem::size_of::<SprofProc>() + core::mem::size_of::<SprofSample>();
        assert_eq!(info.mem_used as usize, expected);
        // MF_SPROF_SEEN should be set.
        assert!(proc.p_misc_flags.is_set(MiscFlagsBits::SPROF_SEEN));
    }

    #[test]
    fn test_profile_sample_second_sample_does_not_resave_proc() {
        // C: profile.c — MF_SPROF_SEEN gates proc record saving.
        // On the second sample for the same process, only SprofSample is written
        // (not SprofProc again).
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let mut priv_table = crate::test_helpers::test_priv_table();
        if let Some(p) = priv_table.get_mut(0u16) {
            p.flags.s_flags |= crate::capability::ProcessCapability::SYS_PROC;
        }
        let mut proc = crate::test_helpers::scratch_kproc(KProcess::new(ProcNr(0), Endpoint(50)));
        proc.priv_id = Some(0u16);
        proc.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0x3000, &priv_table);
            profile_sample(&proc, 0x3004, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.system_samples, 2);
        assert_eq!(info.total_samples, 2);
        // 1 SprofProc + 2 SprofSample.
        let expected = core::mem::size_of::<SprofProc>() + 2 * core::mem::size_of::<SprofSample>();
        assert_eq!(info.mem_used as usize, expected);
    }

    /// Place a runnable SYS_PROC process at `ProcNr(0)`'s table slot — the
    /// fixture for tick tests that go through the real table path.
    fn setup_runnable_sys_proc(
        table: &mut ProcessTable,
        priv_table: &mut PrivTable,
        endpoint: Endpoint,
    ) {
        if let Some(p) = priv_table.get_mut(0u16) {
            p.flags.s_flags |= crate::capability::ProcessCapability::SYS_PROC;
        }
        let idx = crate::proc_table::nr_to_idx(ProcNr(0)).unwrap();
        let procs = table.procs_slice_mut();
        let slot = &mut procs[idx];
        slot.p_endpoint = endpoint;
        slot.priv_id = Some(0u16);
        slot.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
    }

    #[test]
    fn test_profile_clock_tick_samples_stashed_pc() {
        // C profile.c — the hook samples `proc_ptr` at the stashed PC
        // (the interrupted context's rip). The tick must record the pc it
        // was handed, not a placeholder.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let mut table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        setup_runnable_sys_proc(&mut table, &mut priv_table, Endpoint(50));
        profile_clock_tick(Some(ProcNr(0)), 0x1234, &table, &priv_table);
        // SAFETY: BKL is held (test lock).
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.system_samples, 1);
        assert_eq!(info.total_samples, 1);
        // The sample record carries the stashed PC verbatim (buffer layout:
        // SprofProc record first, SprofSample behind it).
        // `read_unaligned`: the buffer is a byte array, and the sample sits at
        // an offset that is not a multiple of its alignment.
        let sample = unsafe {
            core::ptr::read_unaligned(
                SPROF_SAMPLE_BUFFER
                    .get()
                    .cast::<u8>()
                    .add(core::mem::size_of::<SprofProc>())
                    .cast::<SprofSample>(),
            )
        };
        assert_eq!(sample.pc, 0x1234);
        assert_eq!(sample.proc, 50);
    }

    #[test]
    fn test_profile_clock_tick_without_pc_only_acks() {
        // A fire with nothing stashed (line noise outside an active run)
        // must not fabricate a sample at pc 0 — C would never reach the
        // handler with a stale pc because its hook is unregistered then.
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let mut table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        setup_runnable_sys_proc(&mut table, &mut priv_table, Endpoint(50));
        profile_clock_tick(Some(ProcNr(0)), 0, &table, &priv_table);
        // SAFETY: BKL is held (test lock).
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.total_samples, 0);
        assert_eq!(info.system_samples, 0);
        assert_eq!(info.mem_used, 0);
    }

    #[test]
    fn test_profile_clock_tick_without_current_process_only_acks() {
        // Pre-scheduler bring-up there is no running process; profiling
        // cannot be active then, and the tick must still be a no-sample
        // ack so the clock line survives (C: proc_ptr is always valid,
        // so this arm has no C counterpart — it is the wiring-bug-shaped
        // state made safe).
        let _guard = profile_sample_setup(SAMPLE_BUFFER_SIZE);
        let table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();
        profile_clock_tick(None, 0x9999, &table, &priv_table);
        // SAFETY: BKL is held (test lock).
        let info = unsafe { *SPROF_INFO.get() };
        assert_eq!(info.total_samples, 0);
        assert_eq!(info.mem_used, 0);
        // The stash is untouched by the tick itself — consumption happens
        // in the hook via swap before the tick runs.
        assert_eq!(PROFILE_TRAP_PC.load(Ordering::Acquire), 0);
    }

    #[test]
    fn test_profile_sample_buffer_full_marks_mem_used_minus1() {
        // C: profile.c — space check fails → mem_used = -1.
        // Set SPROF_MEM_SIZE to a very small value so the space check fails.
        let _guard = profile_sample_setup(10);
        let priv_table = crate::test_helpers::test_priv_table();
        let proc = KProcess::new(ProcNr(0), Endpoint::KERNEL);
        // SAFETY: BKL is held; SPROFILING is true.
        unsafe {
            profile_sample(&proc, 0xDEAD, &priv_table);
        }
        // SAFETY: BKL is held.
        let info = unsafe { *SPROF_INFO.get() };
        // mem_used should be -1 (buffer full marker).
        assert_eq!(info.mem_used, -1);
        // No sample should have been counted.
        assert_eq!(info.total_samples, 0);
    }
}
