//! Process management system calls: fork, exec, exit, clear, runctl, schedctl, statectl.
//!
//! # Minix3 C Source Mapping
//!
//! - `do_fork.c` — SYS_FORK
//! - `do_exec.c` — SYS_EXEC
//! - `do_exit.c` — SYS_EXIT
//! - `do_clear.c` — SYS_CLEAR
//! - `do_runctl.c` — SYS_RUNCTL
//! - `do_schedctl.c` — SYS_SCHEDCTL
//! - `do_statectl.c` — SYS_STATECTL
//!
//! # Design Decisions (17-syscall-process.md §3)
//!
//! - **D1**: `clone_from()` for proc struct copy (Rust semantics clear)
//! - **D2**: `Endpoint::from_generation_slot()` for endpoint generation
//! - **D3**: `p_reg.retreg = 0` for fork return value (C behavior alignment)
//! - **D4**: Signal subsystem call for exit (decoupled)
//! - **D5**: Sequential subsystem calls for clear (modular)
//! - **D6**: Conditional SMP call for runctl (single/multi-core compatible)
//! - **D7**: enum + match for statectl sub-requests (type-safe)
//! - **D8**: `KcallResult::Ok(errno)` preserves C error code semantics

use minix_types::{Endpoint, MessLsysKrnSchedctl, MessLsysKrnSysStatectl, Message, MessageM1};

use crate::capability::ProcessCapability;
use crate::kpriv::{PrivTable, USER_PRIV_ID};
use crate::proc::{CpuId, KProcess, MiscFlagsBits, ProcNr, RtsFlagsBits, complete_fork_setup};
use crate::proc_table::ProcessTable;
use crate::syscall::{KcallResult, Syscall};
use crate::syscall_signal::{SIGABRT, cause_signal};

// ── Minix3 error codes ──
// Centralized in `crate::errno` to prevent value drift.
use crate::errno::*;

// ── Runctl actions ──

/// Runctl action: stop the process. C: `RC_STOP` — do_runctl.c
const RC_STOP: i32 = 0;
/// Runctl action: resume the process. C: `RC_RESUME` — do_runctl.c
const RC_RESUME: i32 = 1;
/// Runctl flag: delay stop if sending. C: `RC_DELAY` — do_runctl.c
const RC_DELAY: i32 = 1;

// ── Schedctl flags ──

/// Schedctl flag: kernel becomes the scheduler. C: `SCHEDCTL_FLAG_KERNEL`
const SCHEDCTL_FLAG_KERNEL: u32 = 0x01;

// ── Statectl requests ──

/// Statectl request types. C: do_statectl.c, com.h:442-446
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
#[repr(i32)]
pub enum StatectlRequest {
    /// Clear IPC references for all processes communicating with the caller.
    /// C: SYS_STATE_CLEAR_IPC_REFS = 1 (com.h:442)
    ClearIpcRefs = 1,
    /// Set state table for the caller.
    /// C: SYS_STATE_SET_STATE_TABLE = 2 (com.h:443)
    SetStateTable = 2,
    /// Add IPC blacklist filter.
    /// C: SYS_STATE_ADD_IPC_BL_FILTER = 3 (com.h:444)
    AddIpcBlFilter = 3,
    /// Add IPC whitelist filter.
    /// C: SYS_STATE_ADD_IPC_WL_FILTER = 4 (com.h:445)
    AddIpcWlFilter = 4,
    /// Clear IPC filters.
    /// C: SYS_STATE_CLEAR_IPC_FILTERS = 5 (com.h:446)
    ClearIpcFilters = 5,
}

impl TryFrom<i32> for StatectlRequest {
    type Error = ();

    fn try_from(value: i32) -> Result<Self, Self::Error> {
        match value {
            1 => Ok(Self::ClearIpcRefs),
            2 => Ok(Self::SetStateTable),
            3 => Ok(Self::AddIpcBlFilter),
            4 => Ok(Self::AddIpcWlFilter),
            5 => Ok(Self::ClearIpcFilters),
            _ => Err(()),
        }
    }
}

// ── Helper: access message fields safely ──

/// Read m1 format fields from a message.
fn msg_m1(msg: &Message) -> MessageM1 {
    // SAFETY: `m_type` has been validated by the caller to select the
    // `MessageM1` format. All union variants share the same size and `#[repr(C)]`
    // layout, so reading a different variant is sound.
    unsafe { msg.m_u.m_m1 }
}

/// Read statectl fields from a message.
/// C: `m_ptr->m_lsys_krn_sys_statectl.*` — uses mess_lsys_krn_sys_statectl union member.
fn msg_statectl(msg: &Message) -> MessLsysKrnSysStatectl {
    msg.debug_check_m_type_any(&[Syscall::Statectl as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    unsafe { msg.m_u.m_lsys_krn_sys_statectl }
}

/// Read schedctl fields from a message.
/// C: `m_ptr->m_lsys_krn_schedctl.*` — uses mess_lsys_krn_schedctl union member.
///
/// Using `MessageM1`/`MessageM2` overlays is **incorrect** for `quantum`/`cpu`:
/// `m2.m2i1`/`m2.m2i2` alias `flags`/`endpoint` (offset 0/4), not
/// `quantum`/`cpu` (offset 12/16). The dedicated union member preserves
/// the C layout exactly.
fn msg_schedctl(msg: &Message) -> MessLsysKrnSchedctl {
    msg.debug_check_m_type_any(&[Syscall::Schedctl as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    unsafe { msg.m_u.m_lsys_krn_schedctl }
}

// ── Process management syscall dispatch ──

/// Dispatch SYS_FORK.
///
/// C: `do_fork()` — do_fork.c
///
/// Creates a child process by copying the parent's proc struct.
/// The child gets a new endpoint with incremented generation.
/// The child's return register is set to 0 so it knows it's the child.
///
/// E-FORKMSG: on success the reply fields are written **in place** into
/// the request message (`m_krn_lsys_sys_fork.{endpt,msgaddr}` — C
/// do_fork.c:111-112) and `Ok(0)` is returned, so `kernel_call_finish`
/// copies the message back with `m_type = OK` and both out-params on
/// board — exactly C's shape. `msgaddr` is the **parent's**
/// `p_delivermsg_vir`, an out-param VM uses to eagerly CoW the deliver
/// buffer in both the parent's and the child's page tables
/// (fork.c:100-108); the kernel's own reply is written into the caller
/// (VM)'s deliver buffer, not this one. Note the parent is resolved from the request
/// `endpt` (C: `rpp`), *not* `caller_nr`: in this design VM issues
/// SYS_FORK on the parent's behalf, so the caller and the parent are
/// different processes (C's `do_fork` likewise never touches `caller`).
pub fn dispatch_fork(
    _caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &mut Message,
    priv_table: &PrivTable,
) -> KcallResult {
    // The C fork wire has a dedicated request struct
    // (`m_lsys_krn_sys_fork` — ipc.h:1173-1177, endpt/slot/flags); the
    // former `MessageM1` overlay happened to align with its first three
    // fields, but the dedicated arm is the contract (same discipline as
    // the dispatch_schedule field-layout note).
    msg.debug_check_m_type_any(&[Syscall::Fork as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    let fork_req = unsafe { msg.m_u.m_lsys_krn_sys_fork };
    let parent_endpt_i = fork_req.endpt; // C: m_lsys_krn_sys_fork.endpt
    let child_slot: ProcNr = ProcNr(fork_req.slot); // C: m_lsys_krn_sys_fork.slot
    let fork_flags = fork_req.flags; // C: m_lsys_krn_sys_fork.flags

    // Resolve the parent process from the request endpoint — C `rpp`.
    // The caller (VM) is only the agent issuing SYS_FORK on the parent's
    // behalf, so every parent-specific operation below keys off this slot,
    // not `caller_nr` (matching C do_fork.c:41,44, which derives `rpp` from
    // the message and never uses `caller`).
    // C: do_fork.c:41 — isokendpt(m_ptr->m_lsys_krn_sys_fork.endpt, &p_proc)
    // (`endpoint_to_nr` also excludes free slots, covering C's isemptyp(rpp)
    // guard at do_fork.c:46.)
    let parent_nr = match proc_table.endpoint_to_nr(Endpoint(parent_endpt_i)) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // Validate: parent must be receiving (synchronous fork) — so we know
    // where its deliver-message buffer is (C uses rpp, not the caller).
    // C: do_fork.c:51
    if !proc_table
        .get(parent_nr)
        .is_some_and(|c| c.p_rts_flags.is_set(RtsFlagsBits::RECEIVING))
    {
        return KcallResult::Ok(EINVAL);
    }

    // Validate: child slot must be empty
    // C: do_fork.c:46 — isemptyp(rpc)
    if !proc_table.is_empty(child_slot) {
        return KcallResult::Ok(EINVAL);
    }

    // C: do_fork.c:57 — save_fpu(rpp) flushes the parent's live FPU
    // registers into its buffer before the struct copy. In this codebase
    // the per-CPU FPU ownership path (`smp.rs` `fpu_owner`) is not wired
    // yet, so the flush is a no-op; `fork_from` copies the parent's
    // `fpu_state` buffer when `EXT_REG_INITIALIZED` is set.

    // C: do_fork.c:59,69-72 — increment endpoint generation
    // gen = _ENDPOINT_G(rpc->p_endpoint); gen++; rpc->p_endpoint = _ENDPOINT(gen, rpc->p_nr);
    // Get the child's current (old) endpoint to extract generation
    let child_old_endpoint = proc_table
        .get(child_slot)
        .map(|p| p.p_endpoint)
        .unwrap_or(Endpoint::from_generation_slot(0, child_slot.0));
    let child_endpoint = Endpoint::fork_new_endpoint(child_old_endpoint, child_slot.0);

    // C: do_fork.c:63 — *rpc = *rpp (copy parent to child)
    // Use fork_from to create child from the parent (rpp) with corrections.
    let mut child = KProcess::fork_from(
        proc_table
            .get(parent_nr)
            .expect("dispatch_fork: parent slot must exist"),
        child_slot,
        child_endpoint,
    );

    // C: do_fork.c:105-107 — if parent is SYS_PROC, downgrade child privilege
    // Check the parent's privilege flags to determine if child needs downgrade.
    let parent_is_sys_proc = proc_table
        .get(parent_nr)
        .and_then(|c| c.priv_id)
        .and_then(|id| priv_table.get(id))
        .map(|p| p.flags.s_flags.contains(ProcessCapability::SYS_PROC))
        .unwrap_or(false);

    // C: do_fork.c:105-107 — rpc->p_priv = priv_addr(USER_PRIV_ID)
    // All forked children get USER_PRIV_ID regardless of parent status.
    // If parent is SYS_PROC, the child also gets RTS_NO_PRIV set
    // (meaning it needs a new privilege assignment before running).
    child.priv_id = Some(USER_PRIV_ID);

    // Apply fork completion: RTS_NO_PRIV (if sys proc parent),
    // VMINHIBIT (if requested), name suffix "*F".
    // C: do_fork.c:84-87,105-107,115-116
    complete_fork_setup(&mut child, parent_is_sys_proc, fork_flags);

    // Write child back to process table
    *proc_table.get_mut(child_slot).unwrap() = child;

    // C: do_fork.c:63 `*rpc = *rpp` — child inherits the parent's register
    // frame + trap style; do_fork.c:74 `retreg = 0` — both done inside
    // `fork_from` (child sees pid = 0 → takes the child branch).
    // C: do_fork.c:122 — clear signal flags (RTS_SIGNALED|SIG_PENDING|P_STOP)
    // already handled by fork_from().

    // C: do_fork.c:111-112 — write the reply fields in place:
    // `m_krn_lsys_sys_fork.endpt = rpc->p_endpoint` and
    // `m_krn_lsys_sys_fork.msgaddr = rpp->p_delivermsg_vir` — the deliver
    // message address comes from the parent (rpp) and rides back as an
    // out-param so VM can eagerly CoW that buffer in both the parent's and
    // the child's page tables (fork.c:100-108); the kernel's reply itself is
    // copied into the caller (VM)'s deliver buffer. kernel_call_finish then
    // stamps m_type = OK over this same message and copies it back.
    {
        // SAFETY: arm selection is by this function's contract (SYS_FORK);
        // the union arm is plain-old-data.
        let reply_arm = unsafe { &mut msg.m_u.m_krn_lsys_sys_fork };
        reply_arm.endpt = child_endpoint.0;
        reply_arm.msgaddr = proc_table
            .get(parent_nr)
            .map(|c| c.p_delivermsg_vir.0)
            .expect("dispatch_fork: parent slot must exist");
    }

    // C: do_fork.c returns OK — the child endpoint rides in the reply
    // struct above, not in the return value (do_fork.c:135).
    KcallResult::Ok(0)
}

/// Dispatch SYS_EXEC.
///
/// C: `do_exec()` — do_exec.c:20-59
///
/// Patches up a process after a successful exec:
/// clears old state (delivermsg, receiving, FPU) on the **target process**
/// specified by `endpt`, not the caller.
///
/// # Semantic alignment with C
///
/// C operates on `proc_addr(proc_nr)` where `proc_nr` comes from
/// `isokendpt(m_ptr->m_lsys_krn_sys_exec.endpt, &proc_nr)`.
/// The caller (typically PM) passes the endpoint of the process that
/// just did exec; the kernel patches that target process.
pub fn dispatch_exec(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
) -> KcallResult {
    // C: do_exec.c:27 — extract fields from mess_lsys_krn_sys_exec.
    // Use the typed message (not `MessageM1`) because SYS_EXEC's layout differs
    // from MessageM1 on 64-bit (ip at offset 8, not m1p1 at offset 16).
    msg.debug_check_m_type_any(&[Syscall::Exec as i32]);
    // SAFETY: `m_type` verified above (debug) / guaranteed by dispatch (release).
    let exec_msg = unsafe { msg.m_u.m_lsys_krn_sys_exec };
    let endpt = exec_msg.endpt;

    // C: do_exec.c:27,30 — isokendpt(endpt, &proc_nr)
    let target_endpoint = Endpoint(endpt);
    let target_nr = match proc_table.endpoint_to_nr(target_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_exec.c:32-34 — clear MF_DELIVERMSG on the target
    if let Some(rp) = proc_table.get_mut(target_nr) {
        rp.p_misc_flags.clear(MiscFlagsBits::DELIVERMSG);
    }

    // C: do_exec.c:37-42 — copy process name from caller's address space
    // C: data_copy(src, dst, sizeof(rp->p_name)) + null termination (do_exec.c:43)
    {
        use crate::proc::{PROC_NAME_LEN, ProcName};
        use minix_types::VirBytes;

        let mut name_buf = [0u8; PROC_NAME_LEN];
        // C parity, external behavior: do_exec.c:37-42 always issues the
        // copy and falls back to "<unset>" when it fails. A faulting copy in
        // this port returns `VmSuspend`, and the caller here is VM itself
        // (exec_bootproc) — resolving the fault through VM would suspend VM
        // waiting for itself (the E5(d) U-Boot deadlock: riscv's bootstrap
        // root does not map user VA 0, while x86's low identity window made
        // the same copy silently succeed and store garbage). A zero name
        // pointer means "no name supplied": take the C fallback directly and
        // never issue the copy.
        if exec_msg.name == 0 {
            const UNSET: &[u8] = b"<unset>";
            name_buf[..UNSET.len()].copy_from_slice(UNSET);
            if UNSET.len() < PROC_NAME_LEN {
                name_buf[UNSET.len()] = 0;
            }
            if let Some(rp) = proc_table.get_mut(target_nr) {
                rp.p_name = ProcName::from_array(name_buf);
            }
        } else {
            use crate::cross_space::data_copy_vmcheck;
            use crate::vm::{AddressRef, CrossSpaceResult};

            let name_ptr = exec_msg.name;

            // Capture caller's endpoint and CR3 before mutable borrow.
            let caller_endpt = proc_table
                .get(caller_nr)
                .map(|c| c.p_endpoint)
                .expect("dispatch_exec: caller slot must exist");
            let caller_root = proc_table
                .get(caller_nr)
                .map(|c| c.p_seg.phys_root)
                .expect("dispatch_exec: caller slot must exist");

            let proc_root = |_pt: &crate::proc_table::ProcessTable, endpt: Endpoint| {
                if endpt == caller_endpt {
                    Some(caller_root)
                } else {
                    None
                }
            };

            let src = AddressRef::Process {
                endpoint: caller_endpt,
                offset: VirBytes(name_ptr),
            };
            // Root cause of the boot panic: `name_buf` is a kernel-stack local whose
            // VA lands in the higher-half kernel image segment [KERN_VIRT_BASE,
            // KERNEL_DIRECT_MAP_BASE). That segment lies outside both Direct Map
            // windows, so `CurrentDirectMap::virt_to_phys`'s DM subtraction yields a
            // bogus physical address (real hardware showed `virt=0xffff8000003ffb30
            // -> phys=0xffff7fff803ffb30`, i.e. bit 47 carried through) →
            // cross_space_copy writes into the wrong place → early boot panic. Use
            // AddressRef::Process instead: the caller's CR3 also maps the kernel
            // higher-half (SYSCALL does not switch page tables), so
            // `resolve_physical` walks the real page table and gets the correct PA.
            // Semantically equivalent to C `data_copy(..., (vir_bytes)&name, ...)`
            // (using a kernel stack address directly), and the same shape as the
            // `copy_struct_from_user` fix in syscall.rs.
            let dst = AddressRef::Process {
                endpoint: caller_endpt,
                offset: VirBytes(name_buf.as_mut_ptr() as u64),
            };

            match data_copy_vmcheck(caller_nr, proc_table, src, dst, PROC_NAME_LEN, proc_root) {
                CrossSpaceResult::Completed(Ok(())) => {
                    // C: ensure null termination (do_exec.c:43)
                    name_buf[PROC_NAME_LEN - 1] = 0;
                    if let Some(rp) = proc_table.get_mut(target_nr) {
                        rp.p_name = ProcName::from_array(name_buf);
                    }
                }
                // C do_exec.c:38-40: a failed name copy is NON-FATAL — C falls
                // through with the literal "<unset>"; arch_proc_init (the
                // context install below) runs unconditionally. This port
                // previously returned EFAULT here, so every boot-module exec
                // with name_ptr=0 (VM's exec_bootproc convention) aborted
                // BEFORE the context install — the process restored with its
                // zero seed context and #PF'd at rip=0 (2026-09-22; on the wire
                // the positive-errno reply masked that fault).
                CrossSpaceResult::Completed(Err(_)) => {
                    const UNSET: &[u8] = b"<unset>";
                    name_buf[..UNSET.len()].copy_from_slice(UNSET);
                    if UNSET.len() < PROC_NAME_LEN {
                        name_buf[UNSET.len()] = 0;
                    }
                    if let Some(rp) = proc_table.get_mut(target_nr) {
                        rp.p_name = ProcName::from_array(name_buf);
                    }
                }
                CrossSpaceResult::Suspended(_) => return KcallResult::VmSuspend,
            }
        }
    }

    // C: do_exec.c:45-48 — arch_proc_init(rp, ip, stack, ps_str, name)
    //
    // Sets the process's CPU context with the new entry point (IP),
    // stack pointer (SP), and ps_strings. In Rust, this maps to
    // `CpuContextArch::build_cpu_context` with `ProcKind::UserProcess`
    // and `EntrySpec::loaded(ip, sp, ps_str)`.
    //
    // The C `arch_proc_init` also zeroes some registers (retreg=0, fp=0)
    // and sets the ps_strings register — all of which are handled
    // arch-internally by `build_cpu_context` for `ProcKind::UserProcess`.
    {
        use minix_arch::{CpuContextArch, CurrentCpuContextArch, EntrySpec, ProcKind};
        let entry = EntrySpec::loaded(
            minix_types::VirBytes(exec_msg.ip),
            minix_types::VirBytes(exec_msg.stack),
            minix_types::VirBytes(exec_msg.ps_str),
        );
        let cpu_context = <CurrentCpuContextArch as CpuContextArch>::build_cpu_context(
            ProcKind::UserProcess,
            target_nr,
            entry,
        );
        if let Some(rp) = proc_table.get_mut(target_nr) {
            // Use `set_boot_cpu_context` here (matching C arch_proc_init →
            // arch_proc_reset → setcontext(KTS_FULLCONTEXT) at memory.c:725):
            // installing a new context through exec must seed the style as
            // well, otherwise the first scheduling of the exec'd process hits
            // the return gate and panics.
            rp.set_boot_cpu_context(cpu_context);
        }
    }

    // C: do_exec.c:51 — RTS_UNSET(rp, RTS_RECEIVING)
    // rts_unset automatically enqueues the process if it becomes runnable.
    proc_table.rts_unset(target_nr, RtsFlagsBits::RECEIVING);

    // C: do_exec.c:55-57 — clear FPU initialized flag, release FPU
    // C uses MF_FPU_INITIALIZED; Rust uses EXT_REG_INITIALIZED
    if let Some(rp) = proc_table.get_mut(target_nr) {
        rp.p_misc_flags.clear(MiscFlagsBits::EXT_REG_INITIALIZED);
    }
    // release_fpu(rp) — clearing EXT_REG_INITIALIZED + lazy FPU model
    // means the next FPU instruction traps and re-initializes.

    KcallResult::Ok(OK)
}

/// Dispatch SYS_EXIT.
///
/// C: `do_exit()` — do_exit.c
///
/// A system process has requested to exit. Raise SIGABRT on itself through
/// the full `cause_sig` semantics (do_exit.c:21): the signal manager
/// (typically PM) is notified so it can execute its cleanup hooks and
/// finally reclaim the slot via SYS_CLEAR. A self-managed process that
/// exits — a system service nobody else can reap — triggers the lethal
/// self path: promote the backup manager if one was designated, else panic.
/// Returns EDONTREPLY (no reply to the caller).
///
/// The "self-kill → delegate → reclaim" three-phase contract is preserved: the
/// kernel does not free resources here; it only makes the death observable.
pub fn dispatch_exit(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    _msg: &Message,
    priv_table: &mut PrivTable,
) -> KcallResult {
    // C: do_exit.c:21 — cause_sig(caller->p_nr, SIGABRT); EDONTREPLY
    // SIGABRT ∈ SIGS_IS_LETHAL (signal.h:280-282), so an exit from a
    // self-managed process takes the lethal SELF sub-path of cause_signal
    // (promote the backup manager or panic).
    cause_signal(caller_nr, SIGABRT, proc_table, priv_table);

    // C: do_exit.c:23 — return EDONTREPLY
    KcallResult::NoReply
}

/// Dispatch SYS_CLEAR.
///
/// C: `do_clear()` — do_clear.c
///
/// Clean up a process table slot: release address space, IRQ hooks,
/// alarm timer, IPC endpoint, FPU, and mark slot as free.
///
/// # Semantic alignment with C
///
/// C operates on `rc = proc_addr(exit_p)` where `exit_p` comes from
/// `isokendpt(m_ptr->m_lsys_krn_sys_clear.endpt, &exit_p)`.
/// The caller (typically PM) passes the endpoint of the process to be
/// cleaned up; the kernel clears that **target** process, not the caller.
///
/// # Operation status (re-inventoried 2026-09-08 — all C do_clear.c steps live)
///
/// Every C operation is implemented; the former "subsystem deferrals" were
/// closed when VM and IPC integration landed:
/// - `release_address_space(rc)` — `syscall::release_address_space`
///   (C do_clear.c:35)
/// - IRQ hook cleanup (`rm_irq_handler`) — global `irq_manager()`
///   (C do_clear.c:41-46)
/// - `reset_kernel_timer(&priv(rc)->s_alarm_timer)` —
///   `clock::reset_alarm_timer` (C do_clear.c:52)
/// - `clear_endpoint(rc)` — full sequence via `syscall::clear_endpoint`
///   (C do_clear.c:49; 2026-08-13 Phase 8)
///
/// The remaining core operations (endpoint validation, RTS_SLOT_FREE,
/// FPU flag clear, SYS_PROC privilege release) prevent slot leaks and
/// make the slot reusable by a new process.
pub fn dispatch_clear(
    _caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
    priv_table: &mut PrivTable,
    clock_state: &mut crate::clock::ClockState,
) -> KcallResult {
    let m1 = msg_m1(msg);
    // C: do_clear.c:29 — extract endpoint
    let endpt = m1.m1i1; // m_lsys_krn_sys_clear.endpt

    // C: do_clear.c:29 — isokendpt(endpt, &exit_p)
    //
    // C's isokendpt does not exclude freed slots (it only checks the proc range
    // and the endpoint match), so repeated clear is idempotent: after the first
    // clear empties the slot, the second isokendpt still resolves to that slot
    // and falls through isemptyp → OK (do_clear.c:38). Rust's endpoint_to_nr
    // skips SLOT_FREE slots, which would turn the second clear into EINVAL (a
    // deviation from C), so this uses a resolution that does not exclude freed
    // slots.
    let target_endpoint = Endpoint(endpt);
    let target_nr = match proc_table
        .iter()
        .find(|p| p.p_endpoint == target_endpoint)
        .map(|p| p.p_nr)
    {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_clear.c:33 — rc = proc_addr(exit_p)
    // IMPORTANT: C operates on the TARGET process, not the caller.
    // The previous Rust code incorrectly operated on `caller`, which
    // would mark the PM's own slot as SLOT_FREE — a P0 semantic drift.

    // C: do_clear.c:38 — if(isemptyp(rc)) return OK
    // (idempotent path: a repeated clear lands here → OK)
    if proc_table
        .get(target_nr)
        .is_none_or(|p| p.p_rts_flags.is_set(RtsFlagsBits::SLOT_FREE))
    {
        return KcallResult::Ok(OK);
    }

    // C: do_clear.c:35 — release_address_space(rc)
    // Implemented (2026-08-13, Phase 8): clears p_seg.virt_root (the
    // kernel-virtual alias of the page directory). The actual page-table
    // reclamation is performed by VM via a separate flow.
    if let Some(target) = proc_table.get_mut(target_nr) {
        crate::syscall::release_address_space(target);
    }

    // C: do_clear.c:41-46 — rm_irq_handler for all hooks owned by this process.
    // C iterates: `for (i=0; i < NR_IRQ_HOOKS; i++)` if `irq_hooks[i].proc_nr_e == rc->p_endpoint`.
    // Rust: use the global IrqManager (same accessor as dispatch_irqctl).
    // A1 chain root: syscall dispatch holds the BKL (dispatch entry
    // convention); real witnesses are not threaded through dispatch yet.
    {
        let section = unsafe { crate::smp::BklSection::assume_held() };
        let irq_mgr = crate::irq_manager_with(&section);
        // Iterate all hook slots; remove those owned by the target.
        for slot in 0..crate::syscall_device::NR_IRQ_HOOKS {
            if let Some(owner) = irq_mgr.hook_owner(slot)
                && owner == target_endpoint
            {
                // Endpoint teardown clears the hook loop: the target is
                // dying, so a failed remove_hook_by_slot has nowhere to be
                // reported.
                #[allow(clippy::let_underscore_must_use)]
                let _ = irq_mgr.remove_hook_by_slot(slot);
            }
        }
    }

    // C: do_clear.c:49 — clear_endpoint(rc)
    // Implemented (2026-08-13, Phase 8): full clear_endpoint sequence —
    // RTS_NO_ENDPOINT + s_asynsize clear + clear_ipc + clear_ipc_refs +
    // clear_memreq. See `syscall::clear_endpoint` for details.
    crate::syscall::clear_endpoint(proc_table, priv_table, target_nr);

    // C: do_clear.c:52 — reset_kernel_timer(&priv(rc)->s_alarm_timer)
    // Cancel any pending alarm timer for this process. Chain-aware: the
    // node is embedded in the priv slot and unlinked from the clock's
    // sorted chain (C: `reset_kernel_timer` → `tmrs_clrtimer`).
    if let Some(pid) = proc_table.get(target_nr).and_then(|p| p.priv_id) {
        crate::clock::reset_alarm_timer(priv_table, clock_state, pid);
    }

    // C: do_clear.c:57 — RTS_SETFLAGS(rc, RTS_SLOT_FREE)
    // Whole-value assign (not a bit-set): C overwrites `p_rts_flags` with
    // exactly `RTS_SLOT_FREE`, wiping the `RTS_NO_ENDPOINT` that
    // `clear_endpoint` set just above. An exact assign is what makes
    // `is_empty` (`== RTS_SLOT_FREE`, mirroring C `isemptyp`) see the freed
    // slot so `fork` can reuse it — `rts_set` here would leave
    // `SLOT_FREE | NO_ENDPOINT` and strand the slot (§26 #8).
    proc_table.rts_setflags(target_nr, RtsFlagsBits::SLOT_FREE);

    // C: do_clear.c:60-61 — release_fpu(rc), clear MF_FPU_INITIALIZED
    // Clear the FPU initialized flag so the slot's FPU state is not
    // mistakenly used by a new process assigned to this slot.
    if let Some(target) = proc_table.get_mut(target_nr) {
        target
            .p_misc_flags
            .clear(MiscFlagsBits::EXT_REG_INITIALIZED);
    }

    // C: do_clear.c:68 — if SYS_PROC, release privilege structure
    // priv(rc)->s_proc_nr = NONE — marks the privilege slot as unassigned.
    if let Some(target) = proc_table.get(target_nr)
        && let Some(priv_id) = target.priv_id
        && let Some(kpriv) = priv_table.get_mut(priv_id)
        && kpriv.is_sys_proc()
    {
        kpriv.identity.s_proc_nr = None;
    }

    KcallResult::Ok(OK)
}

/// Dispatch SYS_RUNCTL.
///
/// C: `do_runctl()` — do_runctl.c
///
/// Control a process's RTS_PROC_STOP flag. The target process is
/// specified by `RC_ENDPT` (not the caller). If the target is on
/// a different CPU, use IPI to stop it (SMP path deferred).
pub fn dispatch_runctl(
    _caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
) -> KcallResult {
    let m1 = msg_m1(msg);
    // C: do_runctl.c:34-35 — extract parameters
    let endpt = m1.m1i1; // RC_ENDPT
    let action = m1.m1i2; // RC_ACTION
    let flags = m1.m1i3; // RC_FLAGS

    // C: do_runctl.c:30 — isokendpt(m_ptr->RC_ENDPT, &proc_nr)
    let target_endpoint = Endpoint(endpt);
    let target_nr = match proc_table.endpoint_to_nr(target_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    // C: do_runctl.c:31 — iskerneln(proc_nr) → EPERM
    if ProcessTable::is_kernel(target_nr) {
        return KcallResult::Ok(EPERM);
    }

    match action {
        RC_STOP => {
            // C: do_runctl.c:44-50 — check RC_DELAY
            if (flags & RC_DELAY) != 0 {
                // If the target is sending or syscall-traced, set MF_SIG_DELAY
                let target = proc_table.get(target_nr);
                if let Some(rp) = target
                    && (rp.p_rts_flags.is_set(RtsFlagsBits::SENDING)
                        || rp.p_misc_flags.is_set(MiscFlagsBits::SC_DEFER))
                    && let Some(rp) = proc_table.get_mut(target_nr)
                {
                    rp.p_misc_flags.set(MiscFlagsBits::SIG_DELAY);
                }
                // Check if SIG_DELAY was set (by us or already present)
                let sig_delay_set = proc_table
                    .get(target_nr)
                    .is_some_and(|rp| rp.p_misc_flags.is_set(MiscFlagsBits::SIG_DELAY));
                if sig_delay_set {
                    return KcallResult::Ok(EBUSY);
                }
            }

            // C: do_runctl.c:55-62 — SMP check
            // if (rp->p_cpu != cpuid) { smp_schedule_stop_proc(rp); }
            // else { RTS_SET(rp, RTS_PROC_STOP); }
            //
            // If the target is running on a different CPU, send an IPI
            // to stop it remotely (smp_schedule_stop_proc). Otherwise,
            // set RTS_PROC_STOP directly (local stop).
            let target_cpu = proc_table
                .get(target_nr)
                .map(|p| {
                    CpuId::new_unchecked(p.p_sched.cpu.load(core::sync::atomic::Ordering::Acquire))
                })
                .unwrap_or(CpuId::BSP);

            // Check if SMP is enabled and target is on a different CPU.
            // SAFETY: BKL is held by kernel_call_dispatch. try_smp_state
            // returns None if SMP_STATE is not yet initialized (single-CPU
            // boot or unit tests).
            let smp_enabled = unsafe { crate::try_smp_state() }.is_some();
            use minix_arch::SmpArch;
            let current_cpu_id = minix_arch::CurrentSmpArch::current_cpu();
            let current_cpu = CpuId::new_unchecked(current_cpu_id);

            if smp_enabled && target_cpu != current_cpu {
                // C: smp_schedule_stop_proc(rp) — send STOP_PROC IPI to
                // the target's CPU. The IPI handler will set RTS_PROC_STOP
                // on the remote CPU.
                // SAFETY: BKL is held; smp_state is initialized (checked above).
                let smp_state = unsafe { crate::smp_state() };
                smp_state.schedule_stop_proc::<minix_arch::CurrentSmpArch>(
                    proc_table,
                    target_nr,
                    current_cpu,
                );
            } else {
                // Single-CPU path: set RTS_PROC_STOP via rts_set which
                // automatically dequeues the process from the scheduler.
                proc_table.rts_set(target_nr, RtsFlagsBits::PROC_STOP);
            }
        }
        RC_RESUME => {
            // C: do_runctl.c:65 — assert(RTS_ISSET(rp, RTS_PROC_STOP))
            debug_assert!(
                proc_table
                    .get(target_nr)
                    .is_some_and(|rp| rp.p_rts_flags.is_set(RtsFlagsBits::PROC_STOP)),
                "RC_RESUME on process without RTS_PROC_STOP: {:?}",
                target_nr,
            );
            // C: do_runctl.c:66 — RTS_UNSET(rp, RTS_PROC_STOP)
            // rts_unset automatically enqueues the process if it becomes runnable.
            proc_table.rts_unset(target_nr, RtsFlagsBits::PROC_STOP);
        }
        _ => return KcallResult::Ok(EINVAL),
    }

    KcallResult::Ok(OK)
}

/// Dispatch SYS_SCHEDCTL.
///
/// C: `do_schedctl()` — do_schedctl.c:7-46
///
/// Set scheduling parameters for a process, or designate the caller as
/// the user-space scheduler for a target process.
///
/// # C Semantic Alignment
///
/// 1. Validate `flags` (only `SCHEDCTL_FLAG_KERNEL` is defined).
/// 2. Resolve the **target** endpoint via `isokendpt` (NOT the caller).
/// 3. If `SCHEDCTL_FLAG_KERNEL` is set:
///    - Call `sched_proc(target, priority, quantum, cpu, FALSE)`.
///    - Set `target.p_scheduler = None` (kernel becomes the scheduler).
/// 4. Otherwise:
///    - Set `target.p_scheduler = Some(caller.p_nr)` (caller becomes scheduler).
///
/// # Why target, not caller
///
/// C operates on `p = proc_addr(proc_nr)` where `proc_nr` comes from the
/// message's `endpoint` field. The caller (typically the `sched` server or
/// PM) designates scheduling parameters for **another** process. Operating
/// on `caller` would be a P0 semantic drift (the caller would accidentally
/// re-schedule itself).
pub fn dispatch_schedctl(
    caller_nr: ProcNr,
    proc_table: &mut ProcessTable,
    msg: &Message,
) -> KcallResult {
    let sc = msg_schedctl(msg);
    // C: do_schedctl.c:16 — extract flags
    let flags = sc.flags;
    // C: do_schedctl.c:23,26 — extract target endpoint, priority, quantum, cpu
    let target_endpoint = Endpoint(sc.endpoint);
    let priority = sc.priority;
    let quantum = sc.quantum;
    let cpu = sc.cpu;

    // C: do_schedctl.c:16-17 — validate flags (only SCHEDCTL_FLAG_KERNEL defined)
    if flags & !SCHEDCTL_FLAG_KERNEL != 0 {
        return KcallResult::Ok(EINVAL);
    }

    // C: do_schedctl.c:23-24 — isokendpt(endpoint, &proc_nr)
    // Resolve the TARGET process (not the caller). C uses `p = proc_addr(proc_nr)`.
    let target_nr = match proc_table.endpoint_to_nr(target_endpoint) {
        Some(nr) => nr,
        None => return KcallResult::Ok(EINVAL),
    };

    if flags & SCHEDCTL_FLAG_KERNEL != 0 {
        // C: do_schedctl.c:28-34 — kernel becomes the scheduler.
        // Extract scheduling parameters and call sched_proc(p, ..., FALSE).
        // `niced = FALSE` matches C: do_schedctl.c:37 — sched_proc is called
        // with the literal `FALSE`, not a message field (unlike SYS_SCHEDULE).
        //
        // Design decision §3.8 (11-scheduling-primitives.md): convert C's i32 -1 sentinel
        // ("keep current") to Option. Negative values other than -1 are
        // rejected early to match C semantics (system.c:644-648).
        let priority_opt = match priority {
            -1 => None,
            // Priority is bounded 0..=255 by the u8 target type; values
            // outside this range are rejected to avoid silent truncation.
            v if (0..=u8::MAX as i32).contains(&v) => Some(v as u8),
            _ => return KcallResult::Ok(EINVAL), // priority < 0 && != -1, or > 255
        };
        let quantum_opt = match quantum {
            -1 => None,
            v if v >= 1 => Some(v as u32),
            _ => return KcallResult::Ok(EINVAL), // quantum < 1 && != -1
        };
        // C: do_schedctl.c:32-34 — cpu is `int`; -1 means "keep current".
        // Non-negative i32 fits in u32 without truncation.
        let cpu_opt = if cpu == -1 { None } else { Some(cpu as u32) };

        // Pass the table (the scheduler-aware rts wrappers need it).
        match crate::sched::sched_proc(
            proc_table,
            target_nr,
            crate::sched::SchedParams {
                priority: priority_opt,
                quantum: quantum_opt,
                cpu: cpu_opt,
                niced: false,
            },
        ) {
            Ok(()) => {
                // C: do_schedctl.c:39 — p->p_scheduler = NULL
                // Kernel is now the scheduler; clear any user-space scheduler.
                //
                // # Assignment timing
                //
                // The C source sets `p_scheduler = NULL` **after** `sched_proc`
                // returns OK (do_schedctl.c:37 → do_schedctl.c:39). The Rust
                // translation preserves this order: if `sched_proc` fails we
                // return early and leave `p_scheduler` untouched. This avoids
                // a bug where a failed `sched_proc` (e.g. EINVAL on bad
                // priority) would prematurely clear an existing user-space
                // scheduler, leaving the target orphaned with no scheduler.
                if let Some(target) = proc_table.get_mut(target_nr) {
                    target.p_sched.scheduler = None;
                }
            }
            Err(e) => {
                // Propagate the errno from sched_proc (EINVAL / EBADCPU).
                return KcallResult::Ok(e.to_errno().to_i32()); // D2: ToErrno
            }
        }
    } else {
        // C: do_schedctl.c:41-42 — caller becomes the scheduler.
        // p->p_scheduler = caller (store the caller's slot number, not a
        // pointer, to match Rust ownership model).
        let target = match proc_table.get_mut(target_nr) {
            Some(p) => p,
            None => return KcallResult::Ok(EINVAL),
        };
        target.p_sched.scheduler = Some(caller_nr);
    }

    KcallResult::Ok(OK)
}

/// Dispatch SYS_STATECTL.
///
/// C: `do_statectl()` — do_statectl.c
///
/// Handle state control requests: IPC filter management, IPC ref cleanup,
/// state table setup.
///
/// # C Semantic Alignment (do_statectl.c:15-51)
///
/// - `SYS_STATE_CLEAR_IPC_REFS` (1): clear_ipc_refs(caller, EDEADSRCDST) — IMPLEMENTED
/// - `SYS_STATE_SET_STATE_TABLE` (2): priv(caller)->s_state_table/entries — IMPLEMENTED
/// - `SYS_STATE_ADD_IPC_BL_FILTER` (3): add_ipc_filter(BLACKLIST) — IMPLEMENTED
/// - `SYS_STATE_ADD_IPC_WL_FILTER` (4): add_ipc_filter(WHITELIST) — IMPLEMENTED
/// - `SYS_STATE_CLEAR_IPC_FILTERS` (5): clear_ipc_filters(caller) — IMPLEMENTED
pub(crate) fn dispatch_statectl(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    msg: &Message,
    priv_table: &mut PrivTable,
    pool: &mut crate::ipc_filter::IpcFilterPool,
) -> KcallResult {
    let sc = msg_statectl(msg);
    let request = sc.request;

    let req = match StatectlRequest::try_from(request) {
        Ok(r) => r,
        Err(()) => return KcallResult::Ok(EINVAL),
    };

    match req {
        // C: do_statectl.c:21-26 — clear_ipc_refs(caller, EDEADSRCDST)
        // Clears all IPC references for the caller: pending notification
        // and async message bits in all privilege slots, and wakes up any
        // processes blocked on the caller's endpoint.
        //
        // See `syscall::clear_ipc_refs` for the full semantics and design
        // gap notes (return value register, async send cancellation).
        StatectlRequest::ClearIpcRefs => {
            crate::syscall::clear_ipc_refs(proc_table, priv_table, caller_nr, EDEADSRCDST);
        }
        // C: do_statectl.c:29-30 — priv(caller)->s_state_table = address; s_state_entries = length
        StatectlRequest::SetStateTable => {
            if let Some(pid) = proc_table.get(caller_nr).and_then(|c| c.priv_id)
                && let Some(priv_) = priv_table.get_mut(pid)
            {
                priv_.runtime.s_state_table = sc.address as usize;
                priv_.runtime.s_state_entries = sc.length;
            }
        }
        // C: do_statectl.c:32-36 — add_ipc_filter(caller, IPCF_BLACKLIST, address, length)
        StatectlRequest::AddIpcBlFilter => {
            // C: do_statectl.c:34-36 — add_ipc_filter(caller, IPCF_BLACKLIST,
            // address, length); the implementation is in add_ipc_filter_arm.
            return add_ipc_filter_arm(
                caller_nr,
                proc_table,
                sc,
                priv_table,
                pool,
                crate::ipc_filter::IpcFilterType::Blacklist,
            );
        }
        // C: do_statectl.c:37-41 — add_ipc_filter(caller, IPCF_WHITELIST, address, length)
        StatectlRequest::AddIpcWlFilter => {
            return add_ipc_filter_arm(
                caller_nr,
                proc_table,
                sc,
                priv_table,
                pool,
                crate::ipc_filter::IpcFilterType::Whitelist,
            );
        }
        StatectlRequest::ClearIpcFilters => {
            // C clear_ipc_filters (system.c:751-770) — free the WHOLE
            // filter chain (filters link through `next`; clearing only the
            // head would orphan the rest).
            if let Some(pid) = proc_table.get(caller_nr).and_then(|c| c.priv_id)
                && let Some(priv_) = priv_table.get_mut(pid)
                && let Some(head) = priv_.mem.s_ipcf.take()
            {
                crate::ipc_filter::free_chain(pool, Some(head));
            }
        }
    }

    KcallResult::Ok(OK)
}

/// SYS_STATECTL ADD_IPC_{BL,WL}_FILTER — C `add_ipc_filter` (system.c:705-747):
/// validate (length byte-aligned to the element size, 1..=MAX elements →
/// E2BIG) → allocate a new slot → data_copy the elements into the slot →
/// EL_CHECK each element + aggregate the MATCH flags (fill_flags) → **append at
/// the chain tail** (C system.c:742-745; this fixes the old implementation's
/// deviation of replacing instead of appending). Failure paths free only the
/// new slot; filters already on the chain are unaffected.
fn add_ipc_filter_arm(
    caller_nr: ProcNr,
    proc_table: &mut crate::proc_table::ProcessTable,
    sc: MessLsysKrnSysStatectl,
    priv_table: &mut PrivTable,
    pool: &mut crate::ipc_filter::IpcFilterPool,
    filter_type: crate::ipc_filter::IpcFilterType,
) -> KcallResult {
    use crate::cross_space::data_copy_vmcheck;
    use crate::vm::{AddressRef, CrossSpaceResult};
    use minix_types::VirBytes;

    // C system.c:708-717 — validate length (byte-aligned to the element
    // size) and element count (1..=IPCF_MAX_ELEMENTS → E2BIG).
    let length = sc.length as usize;
    let el_size = core::mem::size_of::<crate::ipc_filter::IpcFilterElement>();
    if !length.is_multiple_of(el_size) {
        return KcallResult::Ok(EINVAL);
    }
    let num_elements = length / el_size;
    // C system.c:713-716 — num_elements <= 0 or above the cap → E2BIG.
    if num_elements == 0 || num_elements > crate::ipc_filter::IPCF_MAX_ELEMENTS {
        return KcallResult::Ok(E2BIG);
    }

    // C system.c:719-722 — allocate a fresh slot; the chain append
    // happens after validation, so early failures free only the new slot.
    let new_idx = match pool.allocate(filter_type) {
        Some(idx) => idx,
        None => return KcallResult::Ok(ENOMEM),
    };

    let caller_endpt = proc_table
        .get(caller_nr)
        .map(|c| c.p_endpoint)
        .expect("syscall_process: caller slot must exist");
    let caller_root = proc_table
        .get(caller_nr)
        .map(|c| c.p_seg.phys_root)
        .expect("syscall_process: caller slot must exist");

    // C system.c:729-731 — data_copy elements directly into the slot.
    // The pool slot's element buffer is kernel static data (in the higher-half
    // image region, outside both DM windows), so `virt_to_phys` produces a bogus
    // physical address. Use AddressRef::Process instead (the caller's CR3 maps
    // the kernel higher-half, so resolve_physical walks the real page table and
    // gets the correct PA).
    let dst_kva = match pool.get_mut(new_idx) {
        Some(slot) => slot.elements.as_mut_ptr() as u64,
        None => unreachable!("slot was just allocated"),
    };
    let src = AddressRef::Process {
        endpoint: caller_endpt,
        offset: VirBytes(sc.address),
    };
    let dst = AddressRef::Process {
        endpoint: caller_endpt,
        offset: VirBytes(dst_kva),
    };

    match data_copy_vmcheck(caller_nr, proc_table, src, dst, length, |_pt, endpt| {
        if endpt == caller_endpt {
            Some(caller_root)
        } else {
            None
        }
    }) {
        CrossSpaceResult::Completed(Ok(())) => {}
        CrossSpaceResult::Completed(Err(_)) => {
            pool.free(new_idx);
            return KcallResult::Ok(EFAULT);
        }
        CrossSpaceResult::Suspended(_) => {
            // The resume path (arch_do_syscall) re-executes the whole
            // add; freeing here avoids leaking the slot across suspend.
            pool.free(new_idx);
            return KcallResult::VmSuspend;
        }
    }

    // C check_ipc_filter (system.c:776-798) — EL_CHECK each element
    // (isokendpt resolved through proc_table) + aggregate the MATCH flags
    // (fill_flags) + append at the chain tail (C system.c:742-745). On
    // validation failure finalize does not free; this function frees the new
    // slot and then returns EINVAL.
    let caller_priv_id = match proc_table.get(caller_nr).and_then(|c| c.priv_id) {
        Some(id) => id,
        None => return KcallResult::Ok(EPERM),
    };
    match finalize_ipc_filter(
        proc_table,
        caller_priv_id,
        pool,
        new_idx,
        num_elements,
        priv_table,
    ) {
        Ok(()) => KcallResult::Ok(OK),
        Err(EINVAL) => {
            pool.free(new_idx);
            KcallResult::Ok(EINVAL)
        }
        Err(e) => KcallResult::Ok(e),
    }
}

/// C `check_ipc_filter(ipcf, TRUE)` (system.c:776-798) + append at the chain
/// tail (system.c:742-745). Validate each element (EL_CHECK with isokendpt
/// resolved through `proc_table`), aggregate the MATCH flags into `slot.flags`,
/// then append `new_idx` to the filter chain tail of `caller_priv_id`.
/// Validation failure returns `Err(EINVAL)` and does **not** free the slot (the
/// caller decides) — filters already on the chain are unaffected.
pub(crate) fn finalize_ipc_filter(
    proc_table: &crate::proc_table::ProcessTable,
    caller_priv_id: u16,
    pool: &mut crate::ipc_filter::IpcFilterPool,
    new_idx: usize,
    num_elements: usize,
    caller_priv_table: &mut PrivTable,
) -> Result<(), i32> {
    let _ = caller_priv_id; // the chain head is read through caller_priv_table
    if let Some(slot) = pool.get_mut(new_idx) {
        slot.num_elements = num_elements;
        let mut aggregated = 0i32;
        for el in &slot.elements[..num_elements] {
            let src_ep = minix_types::Endpoint(el.m_source);
            let source_ok = proc_table.endpoint_to_nr(src_ep).is_some();
            if !crate::ipc_filter::el_check(el, source_ok) {
                return Err(EINVAL);
            }
            aggregated |= (el.flags
                & (crate::ipc_filter::IpcFilterElFlags::MATCH_M_SOURCE
                    | crate::ipc_filter::IpcFilterElFlags::MATCH_M_TYPE))
                as i32;
        }
        slot.flags = aggregated;
    }
    // C system.c:742-745 — append at the end of the IPC filter chain.
    let old_head = caller_priv_table
        .get(caller_priv_id)
        .and_then(|p| p.mem.s_ipcf);
    let new_head = crate::ipc_filter::append_to_chain(pool, old_head, new_idx);
    if let Some(priv_) = caller_priv_table.get_mut(caller_priv_id) {
        priv_.mem.s_ipcf = new_head;
    }
    Ok(())
}

// ── Tests ──

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_statectl_request_from_i32() {
        assert_eq!(
            StatectlRequest::try_from(1),
            Ok(StatectlRequest::ClearIpcRefs)
        );
        assert_eq!(
            StatectlRequest::try_from(2),
            Ok(StatectlRequest::SetStateTable)
        );
        assert_eq!(
            StatectlRequest::try_from(3),
            Ok(StatectlRequest::AddIpcBlFilter)
        );
        assert_eq!(
            StatectlRequest::try_from(4),
            Ok(StatectlRequest::AddIpcWlFilter)
        );
        assert_eq!(
            StatectlRequest::try_from(5),
            Ok(StatectlRequest::ClearIpcFilters)
        );
        assert_eq!(StatectlRequest::try_from(0), Err(()));
        assert_eq!(StatectlRequest::try_from(99), Err(()));
    }

    /// Helper: build a statectl Message with the given request/address/length.
    /// SAFETY: caller must ensure no concurrent access to the union field.
    fn build_statectl_msg(request: i32, address: u64, length: i32) -> Message {
        let statectl = MessLsysKrnSysStatectl {
            request,
            address,
            length,
            _padding: [0; 36],
        };
        let mut msg = Message::default();
        msg.m_type = Syscall::Statectl as i32;
        // SAFETY: we just constructed `statectl` and `msg`; no aliasing.
        msg.m_u.m_lsys_krn_sys_statectl = statectl;
        msg
    }

    /// Helper: prepare a caller process with a working priv_id, returning
    /// (caller, priv_table). The priv_id must map to a real KPriv slot so
    /// dispatch_statectl can update `s_ipcf`.
    #[test]
    fn test_dispatch_statectl_add_ipc_filter_rejects_unaligned_length() {
        // C system.c:710-712 — length not aligned to the element size → EINVAL.
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        let msg = build_statectl_msg(3, 0xdead_beef, 5);
        assert_eq!(
            dispatch_statectl(ProcNr(0), &mut proc_table, &msg, &mut priv_table, &mut pool),
            KcallResult::Ok(EINVAL)
        );
        assert_eq!(pool.allocated_count(), 0);
    }

    #[test]
    fn test_dispatch_statectl_add_ipc_filter_rejects_zero_length() {
        // C system.c:713-716 — num_elements <= 0 → E2BIG (length 0 = 0
        // elements).
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        let msg = build_statectl_msg(3, 0xdead_beef, 0);
        assert_eq!(
            dispatch_statectl(ProcNr(0), &mut proc_table, &msg, &mut priv_table, &mut pool),
            KcallResult::Ok(E2BIG)
        );
        assert_eq!(pool.allocated_count(), 0);
    }

    #[test]
    fn test_dispatch_statectl_add_ipc_filter_suspends_and_frees_on_copy_fault() {
        // data_copy_vmcheck cannot resolve under the hosted mock (PteWalk None
        // → Suspended) → VmSuspend, and the new slot has already been freed (no
        // leak across the suspension).
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        let msg = build_statectl_msg(3, 0xdead_beef, 12); // 1 element
        assert_eq!(
            dispatch_statectl(ProcNr(0), &mut proc_table, &msg, &mut priv_table, &mut pool),
            KcallResult::VmSuspend
        );
        assert_eq!(pool.allocated_count(), 0, "suspend must free the new slot");
    }

    /// finalize validates the elements (EL_CHECK), aggregates the MATCH flags,
    /// and appends at the chain tail. An illegal source (isokendpt failure) →
    /// Err(EINVAL) with the slot retained (the caller frees it).
    #[test]
    fn test_finalize_ipc_filter_appends_and_aggregates() {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        // Target endpoint: slot ProcNr(1) occupied (SLOT_FREE cleared) →
        // isokendpt passes.
        proc_table
            .get_mut(ProcNr(1))
            .unwrap()
            .p_rts_flags
            .clear(RtsFlagsBits::SLOT_FREE);
        let a_ep = proc_table.get(ProcNr(1)).unwrap().p_endpoint;

        let idx = pool
            .allocate(crate::ipc_filter::IpcFilterType::Whitelist)
            .unwrap();
        if let Some(slot) = pool.get_mut(idx) {
            slot.elements[0] = crate::ipc_filter::IpcFilterElement {
                flags: crate::ipc_filter::IpcFilterElFlags::MATCH_M_SOURCE,
                m_source: a_ep.0,
                m_type: 0,
            };
        }
        assert!(finalize_ipc_filter(&proc_table, 0, &mut pool, idx, 1, &mut priv_table).is_ok());
        // The chain head is set; the MATCH flags are aggregated into
        // slot.flags.
        assert_eq!(priv_table.get(0).unwrap().mem.s_ipcf, Some(idx));
        assert_eq!(
            pool.get(idx).unwrap().flags,
            crate::ipc_filter::IpcFilterElFlags::MATCH_M_SOURCE as i32
        );

        // The second filter is appended at the chain tail (chained semantics:
        // chain length 2).
        let idx2 = pool
            .allocate(crate::ipc_filter::IpcFilterType::Blacklist)
            .unwrap();
        assert!(finalize_ipc_filter(&proc_table, 0, &mut pool, idx2, 0, &mut priv_table).is_ok());
        assert_eq!(pool.get(idx).unwrap().next, Some(idx2));
        assert_eq!(priv_table.get(0).unwrap().mem.s_ipcf, Some(idx), "链头不变");
    }

    /// Negative case: MATCH_M_SOURCE points at an unresolvable endpoint
    /// (isokendpt failure) → Err(EINVAL), and the caller frees the slot.
    #[test]
    fn test_finalize_ipc_filter_invalid_source_rejected() {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        let idx = pool
            .allocate(crate::ipc_filter::IpcFilterType::Blacklist)
            .unwrap();
        if let Some(slot) = pool.get_mut(idx) {
            slot.elements[0] = crate::ipc_filter::IpcFilterElement {
                flags: crate::ipc_filter::IpcFilterElFlags::MATCH_M_SOURCE,
                m_source: 0x7FFF, // no occupied slot resolves to this
                m_type: 0,
            };
        }
        assert_eq!(
            finalize_ipc_filter(&proc_table, 0, &mut pool, idx, 1, &mut priv_table),
            Err(EINVAL)
        );
        // finalize does not free — the caller (add_ipc_filter_arm) does.
        assert_eq!(pool.allocated_count(), 1);
    }

    #[test]
    fn test_dispatch_statectl_invalid_request_returns_einval() {
        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut pool = crate::ipc_filter::IpcFilterPool::new();
        let msg = build_statectl_msg(99, 0, 0);
        assert_eq!(
            dispatch_statectl(ProcNr(0), &mut proc_table, &msg, &mut priv_table, &mut pool),
            KcallResult::Ok(EINVAL)
        );
    }

    /// Occupies the exiting process slot and binds its priv slot.
    /// The exiting process is managed by `sig_mgr` (typically PM).
    fn occupy_exiting_proc(
        procs: &mut ProcessTable,
        privs: &mut PrivTable,
        nr: ProcNr,
        pid: u16,
        sig_mgr: Endpoint,
    ) -> Endpoint {
        let p = procs.get_mut(nr).expect("exit slot");
        p.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        p.priv_id = Some(pid);
        let ep = p.p_endpoint;
        let priv_ = privs.get_mut(pid).expect("priv slot");
        priv_.identity.s_proc_nr = Some(nr);
        priv_.signals.s_sig_mgr = sig_mgr;
        ep
    }

    #[test]
    fn test_dispatch_exit_returns_no_reply() {
        // C: do_exit.c:23 — return EDONTREPLY (no message written back)
        let mut procs = crate::test_helpers::test_proc_table();
        let mut privs = crate::test_helpers::test_priv_table();
        let mgr_ep = occupy_exiting_proc(
            &mut procs,
            &mut privs,
            ProcNr(0),
            0,
            Endpoint::from_generation_slot(0, 1),
        );
        // The manager slot (nr 1) must be occupied, otherwise the notification
        // target of the external path is invalid.
        let _ = occupy_exiting_proc(&mut procs, &mut privs, ProcNr(1), 1, mgr_ep);

        let msg = Message::default();
        assert_eq!(
            dispatch_exit(ProcNr(0), &mut procs, &msg, &mut privs),
            KcallResult::NoReply
        );
    }

    #[test]
    fn test_dispatch_exit_sets_sigabrt_and_notifies_manager() {
        // C: do_exit.c:21 — cause_sig(caller, SIGABRT)
        // External-manager path: SIGABRT is recorded in the target's p_pending,
        // RTS_SIGNALED|RTS_SIG_PENDING is set, and the signal manager is
        // notified (the typical PM scenario).
        let mut procs = crate::test_helpers::test_proc_table();
        let mut privs = crate::test_helpers::test_priv_table();
        let mgr_ep = occupy_exiting_proc(
            &mut procs,
            &mut privs,
            ProcNr(0),
            0,
            Endpoint::from_generation_slot(0, 1),
        );
        // The manager (playing PM) is listening → the notification is delivered
        // directly as DELIVERMSG.
        let _ = occupy_exiting_proc(&mut procs, &mut privs, ProcNr(1), 1, mgr_ep);
        {
            let m = procs.get_mut(ProcNr(1)).unwrap();
            m.p_rts_flags.set(RtsFlagsBits::RECEIVING);
            m.p_getfrom_e = Endpoint::ANY;
        }

        let msg = Message::default();
        assert_eq!(
            dispatch_exit(ProcNr(0), &mut procs, &msg, &mut privs),
            KcallResult::NoReply
        );

        // State of the target (the exiting process) slot
        let target = procs.get(ProcNr(0)).unwrap();
        assert!(target.p_pending.contains(SIGABRT as u8));
        assert!(target.p_rts_flags.is_set(RtsFlagsBits::SIGNALED));
        assert!(target.p_rts_flags.is_set(RtsFlagsBits::SIG_PENDING));
        // The manager has received the SIGKSIG notification (system.c:445-446 +
        // 381)
        let manager = procs.get(ProcNr(1)).unwrap();
        assert!(manager.p_misc_flags.is_set(MiscFlagsBits::DELIVERMSG));
    }

    #[test]
    fn test_dispatch_runctl_stop() {
        // C: do_runctl.c — RTS_SET(rp, RTS_PROC_STOP) on the target
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Use a valid user-space process slot (nr=0, endpoint=0)
        let target_nr: ProcNr = ProcNr(0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let target_endpoint = proc_table.get(target_nr).unwrap().p_endpoint;

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_endpoint.0; // RC_ENDPT = target
        msg.m_u.m_m1.m1i2 = RC_STOP; // action = stop
        msg.m_u.m_m1.m1i3 = 0; // no RC_DELAY

        let result = dispatch_runctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(OK));
        assert!(
            proc_table
                .get(target_nr)
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::PROC_STOP)
        );
    }

    #[test]
    fn test_dispatch_runctl_resume() {
        // C: do_runctl.c — RTS_UNSET(rp, RTS_PROC_STOP) on the target
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr: ProcNr = ProcNr(0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            target.p_rts_flags.set(RtsFlagsBits::PROC_STOP);
        }
        let target_endpoint = proc_table.get(target_nr).unwrap().p_endpoint;

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_endpoint.0; // RC_ENDPT = target
        msg.m_u.m_m1.m1i2 = RC_RESUME;

        let result = dispatch_runctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(OK));
        assert!(
            !proc_table
                .get(target_nr)
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::PROC_STOP)
        );
    }

    #[test]
    fn test_dispatch_runctl_invalid_action() {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr: ProcNr = ProcNr(0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let target_endpoint = proc_table.get(target_nr).unwrap().p_endpoint;

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_endpoint.0;
        msg.m_u.m_m1.m1i2 = 99; // invalid action

        let result = dispatch_runctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_runctl_kernel_process_returns_eperm() {
        // C: do_runctl.c:31 — iskerneln(proc_nr) → EPERM
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Kernel processes have negative ProcNr. The IDLE process
        // (nr = -(NR_TASKS-4) on most configs) is a kernel task.
        // Find a kernel process by scanning for negative p_nr.
        let kernel_nr = proc_table
            .iter()
            .find(|p| p.p_nr < ProcNr(0))
            .map(|p| p.p_nr)
            .expect("crate::test_helpers::test_proc_table() should have kernel tasks");
        let kernel_endpoint = proc_table.get(kernel_nr).unwrap().p_endpoint;

        // IDLE is in SLOT_FREE by default, so endpoint_to_nr won't find it.
        // Clear SLOT_FREE so the endpoint lookup succeeds.
        proc_table
            .get_mut(kernel_nr)
            .unwrap()
            .p_rts_flags
            .clear(RtsFlagsBits::SLOT_FREE);

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = kernel_endpoint.0;
        msg.m_u.m_m1.m1i2 = RC_STOP;

        let result = dispatch_runctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EPERM));
    }

    #[test]
    fn test_dispatch_exec_operates_on_target() {
        // C: do_exec.c:27,30 — isokendpt(endpt, &proc_nr), then operate on rp
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Set up a user-space target process (nr >= 0)
        let target_nr: ProcNr = ProcNr(0);
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_rts_flags
            .clear(RtsFlagsBits::SLOT_FREE);
        let target_endpoint = proc_table.get(target_nr).unwrap().p_endpoint;

        // Set up the target with DELIVERMSG, RECEIVING, and EXT_REG_INITIALIZED
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_misc_flags
            .set(MiscFlagsBits::DELIVERMSG);
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::RECEIVING);
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_misc_flags
            .set(MiscFlagsBits::EXT_REG_INITIALIZED);

        let caller = KProcess::new(ProcNr(1), Endpoint(1));
        let mut msg = Message::default();
        msg.m_type = Syscall::Exec as i32;
        msg.m_u.m_lsys_krn_sys_exec.endpt = target_endpoint.0;
        // name = 0 means "no name supplied": C's `data_copy(NULL)` fails and
        // the name falls back to "<unset>"; the exec itself completes. A
        // faulting copy must NOT suspend here — the caller is VM itself
        // (exec_bootproc) in the boot leg, and a suspend would deadlock
        // (E5(d), riscv U-Boot chain).
        let result = dispatch_exec(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(0), "zero name pointer completes");

        let target = proc_table.get(target_nr).unwrap();
        // DELIVERMSG is cleared BEFORE the name copy (do_exec.c:32-34).
        assert!(!target.p_misc_flags.is_set(MiscFlagsBits::DELIVERMSG));
        // The completed path runs to the tail (do_exec.c:51,55-57).
        assert!(!target.p_rts_flags.is_set(RtsFlagsBits::RECEIVING));
        assert!(
            !target
                .p_misc_flags
                .is_set(MiscFlagsBits::EXT_REG_INITIALIZED)
        );
        assert_eq!(target.p_name.as_str(), "<unset>");

        // Caller should be unmodified
        assert!(!caller.p_misc_flags.is_set(MiscFlagsBits::DELIVERMSG));
    }

    /// A non-zero name pointer still goes through the copy: a fault there
    /// must suspend (VM resolves user pages), and the fields cleared after
    /// the copy stay untouched until the retry.
    #[test]
    fn test_dispatch_exec_nonzero_name_fault_suspends() {
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr: ProcNr = ProcNr(0);
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_rts_flags
            .clear(RtsFlagsBits::SLOT_FREE);
        let target_endpoint = proc_table.get(target_nr).unwrap().p_endpoint;
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_misc_flags
            .set(MiscFlagsBits::DELIVERMSG);
        proc_table
            .get_mut(target_nr)
            .unwrap()
            .p_rts_flags
            .set(RtsFlagsBits::RECEIVING);

        let mut msg = Message::default();
        msg.m_type = Syscall::Exec as i32;
        msg.m_u.m_lsys_krn_sys_exec.endpt = target_endpoint.0;
        // 0x1000 is unmapped in the mock page-table walk (all None).
        msg.m_u.m_lsys_krn_sys_exec.name = 0x1000;

        let result = dispatch_exec(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::VmSuspend);

        let target = proc_table.get(target_nr).unwrap();
        assert!(!target.p_misc_flags.is_set(MiscFlagsBits::DELIVERMSG));
        // Cleared only after a successful copy.
        assert!(target.p_rts_flags.is_set(RtsFlagsBits::RECEIVING));
    }

    #[test]
    fn test_dispatch_exec_invalid_endpoint() {
        // C: do_exec.c:27,30 — isokendpt fails → EINVAL
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut msg = Message::default();
        msg.m_type = Syscall::Exec as i32;
        msg.m_u.m_lsys_krn_sys_exec.endpt = 99999; // invalid endpoint

        let result = dispatch_exec(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_clear_invalid_endpoint_returns_einval() {
        // C: do_clear.c:29 — isokendpt fails → EINVAL
        let mut msg = Message::default();
        // Set an endpoint that won't be found in the process table
        msg.m_u.m_m1.m1i1 = 99999; // invalid endpoint
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();
        // A1: dispatch_clear's IRQ-hook cleanup takes a BKL witness —
        // real dispatch runs under the BKL; tests acquire it here.
        let bkl_section = crate::smp::bkl_lock_section();
        let result = dispatch_clear(
            ProcNr(0),
            &mut proc_table,
            &msg,
            &mut priv_table,
            &mut crate::clock::ClockState::new(),
        );
        crate::smp::bkl_unlock();
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_clear_sets_target_slot_free() {
        // C: do_clear.c:57 — RTS_SETFLAGS(rc, RTS_SLOT_FREE)
        // The target process (not the caller) should be marked SLOT_FREE.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();

        // Activate a user-process slot so endpoint_to_nr can find it.
        // Slot with p_nr = 0 (first user process after NR_TASKS).
        let target_nr = ProcNr(0);
        let target_ep = Endpoint::from_generation_slot(1, target_nr.0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        assert!(proc_table.endpoint_to_nr(target_ep).is_some());

        // Caller is a different process (e.g., PM)
        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_ep.get(); // target endpoint

        // dispatch_clear now calls the global irq_manager() during IRQ-hook
        // cleanup; install an empty IrqManager so the global is initialized.
        unsafe {
            crate::init_irq_manager_for_test();
        }
        // A1: dispatch_clear's IRQ-hook cleanup takes a BKL witness —
        // real dispatch runs under the BKL; tests acquire it here.
        let bkl_section = crate::smp::bkl_lock_section();
        let result = dispatch_clear(
            ProcNr(0),
            &mut proc_table,
            &msg,
            &mut priv_table,
            &mut crate::clock::ClockState::new(),
        );
        crate::smp::bkl_unlock();
        assert_eq!(result, KcallResult::Ok(OK));

        // TARGET should be SLOT_FREE, not caller
        assert!(
            proc_table
                .get(target_nr)
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::SLOT_FREE)
        );
        // §26 #8 regression: C `RTS_SETFLAGS(rc, RTS_SLOT_FREE)` overwrites the
        // flags wholesale, so the `RTS_NO_ENDPOINT` that `clear_endpoint` set
        // is wiped and `is_empty` (exact `== SLOT_FREE`, C `isemptyp`) holds —
        // fork can reuse the exited slot. A bit-set (`rts_set`) would leave
        // NO_ENDPOINT alongside SLOT_FREE and fail this.
        assert!(
            !proc_table
                .get(target_nr)
                .unwrap()
                .p_rts_flags
                .is_set(RtsFlagsBits::NO_ENDPOINT),
            "clear must wipe NO_ENDPOINT"
        );
        assert!(
            proc_table.is_empty(target_nr),
            "cleared slot must satisfy the exact is_empty (== SLOT_FREE) predicate"
        );
    }

    #[test]
    fn test_dispatch_clear_clears_ext_reg_on_target() {
        // C: do_clear.c:60-61 — release_fpu(rc), clear MF_FPU_INITIALIZED
        let mut proc_table = crate::test_helpers::test_proc_table();
        let mut priv_table = crate::test_helpers::test_priv_table();

        let target_nr = ProcNr(0);
        let target_ep = Endpoint::from_generation_slot(1, target_nr.0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            target.p_misc_flags.set(MiscFlagsBits::EXT_REG_INITIALIZED);
        }

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_ep.get();

        // dispatch_clear now calls the global irq_manager() during IRQ-hook
        // cleanup; install an empty IrqManager so the global is initialized.
        unsafe {
            crate::init_irq_manager_for_test();
        }
        // A1: dispatch_clear's IRQ-hook cleanup takes a BKL witness —
        // real dispatch runs under the BKL; tests acquire it here.
        let bkl_section = crate::smp::bkl_lock_section();
        let result = dispatch_clear(
            ProcNr(0),
            &mut proc_table,
            &msg,
            &mut priv_table,
            &mut crate::clock::ClockState::new(),
        );
        crate::smp::bkl_unlock();
        assert_eq!(result, KcallResult::Ok(OK));

        // TARGET should have EXT_REG_INITIALIZED cleared
        assert!(
            !proc_table
                .get(target_nr)
                .unwrap()
                .p_misc_flags
                .is_set(MiscFlagsBits::EXT_REG_INITIALIZED)
        );
    }

    /// Helper: build a schedctl Message targeting `endpoint` with the given
    /// scheduling parameters. SAFETY: caller must ensure no concurrent
    /// access to the union field.
    fn build_schedctl_msg(
        flags: u32,
        endpoint: i32,
        priority: i32,
        quantum: i32,
        cpu: i32,
    ) -> Message {
        let sc = MessLsysKrnSchedctl {
            flags,
            endpoint,
            priority,
            quantum,
            cpu,
            _padding: [0; 36],
        };
        let mut msg = Message::default();
        msg.m_type = Syscall::Schedctl as i32;
        // SAFETY: we just constructed `sc` and `msg`; no aliasing.
        msg.m_u.m_lsys_krn_schedctl = sc;
        msg
    }

    /// Helper: install a target process at `target_nr` with a live endpoint
    /// so `endpoint_to_nr` can resolve it. Returns the endpoint.
    fn install_target(proc_table: &mut ProcessTable, target_nr: ProcNr) -> Endpoint {
        let target_ep = Endpoint::from_generation_slot(1, target_nr.0);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_endpoint = target_ep;
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        target_ep
    }

    #[test]
    fn test_dispatch_schedctl_invalid_flags() {
        // C: do_schedctl.c:16-17 — flags & ~SCHEDCTL_FLAG_KERNEL → EINVAL
        let mut proc_table = crate::test_helpers::test_proc_table();
        let msg = build_schedctl_msg(0xFF, 0, 0, 0, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_schedctl_invalid_endpoint_returns_einval() {
        // C: do_schedctl.c:23-24 — isokendpt fails → EINVAL
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Endpoint 99999 won't resolve in an empty process table.
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, 99999, 0, 0, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_schedctl_kernel_flag_calls_sched_proc_and_clears_scheduler() {
        // C: do_schedctl.c:23-35 — kernel becomes scheduler:
        //   sched_proc(p, priority, quantum, cpu, FALSE) + p_scheduler = NULL
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // Pre-set a user-space scheduler to verify it gets cleared.
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_sched.scheduler = Some(ProcNr(5));
        }

        // Caller is a different process (e.g., the sched server).

        // Valid scheduling parameters: priority=5, quantum=10ms, cpu=0.
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, target_ep.get(), 5, 10, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(OK));

        // TARGET (not caller) should have scheduler cleared and priority applied.
        let target = proc_table.get(target_nr).unwrap();
        assert_eq!(target.p_sched.scheduler, None);
        assert_eq!(
            target
                .p_sched
                .priority
                .load(core::sync::atomic::Ordering::Acquire),
            5
        );
        assert_eq!(
            target
                .p_sched
                .quantum
                .size_ms
                .load(core::sync::atomic::Ordering::Acquire),
            10
        );
    }

    #[test]
    fn test_dispatch_schedctl_kernel_flag_propagates_sched_proc_error() {
        // C: do_schedctl.c:37 — if sched_proc returns error, propagate it.
        // Invalid priority (out of range) → EINVAL from sched_proc.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // priority = 999 exceeds NR_SCHED_QUEUES (16) → EINVAL.
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, target_ep.get(), 999, 10, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_schedctl_kernel_flag_priority_256_truncation_rejected() {
        // Regression test for priority truncation bug.
        // Before fix: `priority = 256` → `256 as u8 = 0` (TASK_Q) → passed
        // sched_proc validation → privilege escalation.
        // After fix: `priority = 256` → rejected at syscall layer because
        // 256 > NR_SCHED_QUEUES (16) → EINVAL.
        // C: system.c:645 — priority > NR_SCHED_QUEUES → EINVAL.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // priority = 256 truncates to 0 without the fix — must be rejected.
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, target_ep.get(), 256, 10, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_schedctl_kernel_flag_invalid_quantum_returns_einval() {
        // C: do_schedctl.c:37 → sched_proc validates quantum < 1 && != -1 → EINVAL.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // quantum = 0 is invalid (must be >= 1 or -1).
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, target_ep.get(), 5, 0, 0);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_dispatch_schedctl_no_flag_sets_caller_as_scheduler_on_target() {
        // C: do_schedctl.c:41-42 — caller becomes the scheduler.
        // The TARGET's p_scheduler should be set to caller.p_nr, NOT the
        // caller's own p_scheduler.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // Caller is process at slot 7 (e.g., the sched server); with
        // The caller is identified by number; its identity lives on that slot.
        let caller_nr = ProcNr(7);
        proc_table.get_mut(caller_nr).unwrap().p_endpoint =
            Endpoint::from_generation_slot(1, caller_nr.0);

        // flags = 0 (no SCHEDCTL_FLAG_KERNEL) — caller becomes scheduler.
        let msg = build_schedctl_msg(0, target_ep.get(), 0, 0, 0);

        let result = dispatch_schedctl(ProcNr(7), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(OK));

        // TARGET should have scheduler = Some(caller_nr).
        let target = proc_table.get(target_nr).unwrap();
        assert_eq!(target.p_sched.scheduler, Some(caller_nr));
        // Caller's own scheduler field should be unchanged.
        assert_eq!(proc_table.get(caller_nr).unwrap().p_sched.scheduler, None);
    }

    #[test]
    fn test_dispatch_schedctl_preserves_minus_one_sentinels() {
        // C: do_schedctl.c:37 → sched_proc(p, -1, -1, -1, FALSE) keeps
        // current priority/quantum/cpu unchanged.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(0);
        let target_ep = install_target(&mut proc_table, target_nr);

        // Pre-set known scheduling state on the target.
        if let Some(target) = proc_table.get_mut(target_nr) {
            target
                .p_sched
                .priority
                .store(7, core::sync::atomic::Ordering::Release);
            target
                .p_sched
                .quantum
                .size_ms
                .store(20, core::sync::atomic::Ordering::Release);
        }

        // All -1 sentinels → sched_proc should keep current values.
        let msg = build_schedctl_msg(SCHEDCTL_FLAG_KERNEL, target_ep.get(), -1, -1, -1);

        let result = dispatch_schedctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(OK));

        let target = proc_table.get(target_nr).unwrap();
        assert_eq!(
            target
                .p_sched
                .priority
                .load(core::sync::atomic::Ordering::Acquire),
            7
        );
        assert_eq!(
            target
                .p_sched
                .quantum
                .size_ms
                .load(core::sync::atomic::Ordering::Acquire),
            20
        );
        assert_eq!(target.p_sched.scheduler, None);
    }

    // ── doc 17 §5.2 five tests (fork ×3 / runctl RC_DELAY / clear idempotence) ──

    #[test]
    fn test_t12_fork_creates_child_with_new_endpoint() {
        // C do_fork.c:69-72 — the child endpoint generation is bumped by one:
        // gen0 slot3 → (1<<15)+3.
        // The reply shape matches C do_fork.c:111-112 + :135 — returns OK(0),
        // with endpt/msgaddr written in place into the m_krn_lsys_sys_fork
        // reply arm (msgaddr is the parent's p_delivermsg_vir; in this test the
        // caller is the parent, slot 0).
        let mut proc_table = crate::test_helpers::test_proc_table();
        // The caller is identified by number: its identity/state lives on slot 0.
        {
            let caller = proc_table.get_mut(ProcNr(0)).unwrap();
            caller.p_endpoint = Endpoint(100);
            caller.p_rts_flags.set(RtsFlagsBits::RECEIVING);
        }
        let priv_table = crate::test_helpers::test_priv_table();

        let mut msg = Message::default();
        msg.m_u.m_lsys_krn_sys_fork.endpt = 100; // parent endpoint
        msg.m_u.m_lsys_krn_sys_fork.slot = 3; // child slot
        msg.m_u.m_lsys_krn_sys_fork.flags = 0; // flags

        let result = dispatch_fork(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(result, KcallResult::Ok(0), "C do_fork 返回 OK");
        // SAFETY(test): m_type is unchanged (SYS_FORK), so reading the reply
        // arm is a constructed mirror.
        let reply_arm = unsafe { msg.m_u.m_krn_lsys_sys_fork };
        assert_eq!(
            reply_arm.endpt,
            (1 << 15) + 3,
            "应答臂 endpt = (gen+1)<<15 | slot"
        );
        assert_eq!(
            reply_arm.msgaddr,
            proc_table.get(ProcNr(0)).unwrap().p_delivermsg_vir.0,
            "应答臂 msgaddr = p_delivermsg_vir"
        );
        let child = proc_table.get(ProcNr(3)).unwrap();
        assert_eq!(child.p_endpoint.0, (1 << 15) + 3);
        assert_eq!(child.p_nr, ProcNr(3));
    }

    #[test]
    fn test_t12_fork_resolves_parent_from_endpt_not_caller() {
        // Regression: in minix-rs VM issues SYS_FORK *on the parent's
        // behalf*, so `caller_nr` (VM) is a different, non-receiving process
        // from the forking parent. C `do_fork` derives `rpp` from the request
        // endpt (do_fork.c:41,44) and keys the RECEIVING check, the struct
        // copy and the `msgaddr` reply off that parent — never the caller.
        // The prior Rust code used `caller_nr` throughout, which only worked
        // because the other tests set caller == parent.
        let mut proc_table = crate::test_helpers::test_proc_table();
        // Parent on slot 2: endpoint 500, occupied (SLOT_FREE cleared) and
        // RECEIVING, with a distinctive deliver buffer.
        {
            let parent = proc_table.get_mut(ProcNr(2)).unwrap();
            parent.p_endpoint = Endpoint(500);
            parent.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            parent.p_rts_flags.set(RtsFlagsBits::RECEIVING);
            parent.p_delivermsg_vir = minix_types::VirBytes::new(0xBEEF_0000);
        }
        // Caller on VM_PROC_NR (ProcNr(8)): NOT receiving, with a different
        // deliver buffer so a wrong caller-based msgaddr read is detectable.
        proc_table.get_mut(ProcNr(8)).unwrap().p_delivermsg_vir =
            minix_types::VirBytes::new(0xDEAD);

        let priv_table = crate::test_helpers::test_priv_table();

        let mut msg = Message::default();
        msg.m_u.m_lsys_krn_sys_fork.endpt = 500; // parent endpoint
        msg.m_u.m_lsys_krn_sys_fork.slot = 3; // child slot
        msg.m_u.m_lsys_krn_sys_fork.flags = 0;

        // caller_nr = VM (slot 8), which is not receiving — the old code
        // returned EINVAL here; the fix resolves the parent from the endpt.
        let result = dispatch_fork(ProcNr(8), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(
            result,
            KcallResult::Ok(0),
            "fork must key off parent, not caller"
        );

        // SAFETY(test): m_type is unchanged (SYS_FORK), so reading the reply
        // arm is a constructed mirror.
        let reply_arm = unsafe { msg.m_u.m_krn_lsys_sys_fork };
        assert_eq!(
            reply_arm.msgaddr, 0xBEEF_0000u64,
            "msgaddr must be the parent's deliver buffer, not the caller's"
        );
        assert_eq!(
            reply_arm.endpt,
            (1 << 15) + 3,
            "应答臂 endpt = (gen+1)<<15 | slot"
        );
        let child = proc_table.get(ProcNr(3)).unwrap();
        assert_eq!(child.p_endpoint.0, (1 << 15) + 3);
        assert_eq!(child.p_nr, ProcNr(3));
    }

    #[test]
    fn test_t12_fork_rejects_non_receiving_parent() {
        // C do_fork.c:51 — the parent is not RECEIVING (not a synchronous fork
        // point) → EINVAL. Make the parent slot resolvable (occupied, endpoint
        // matching) but do not set RECEIVING, so control flow reaches the
        // RECEIVING gate rather than the earlier endpoint-resolution EINVAL.
        let mut proc_table = crate::test_helpers::test_proc_table();
        {
            let parent = proc_table.get_mut(ProcNr(0)).unwrap();
            parent.p_endpoint = Endpoint(100);
            parent.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            // deliberately not RECEIVING
        }
        let priv_table = crate::test_helpers::test_priv_table();

        let mut msg = Message::default();
        msg.m_u.m_lsys_krn_sys_fork.endpt = 100;
        msg.m_u.m_lsys_krn_sys_fork.slot = 3;
        msg.m_u.m_lsys_krn_sys_fork.flags = 0;

        let result = dispatch_fork(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_t12_fork_rejects_unresolvable_parent_endpt() {
        // C do_fork.c:41 — isokendpt fails (the endpoint does not resolve to an
        // occupied slot) → EINVAL, earlier than the RECEIVING check. Endpoint
        // 999 has no corresponding occupied slot.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let priv_table = crate::test_helpers::test_priv_table();

        let mut msg = Message::default();
        msg.m_u.m_lsys_krn_sys_fork.endpt = 999;
        msg.m_u.m_lsys_krn_sys_fork.slot = 3;
        msg.m_u.m_lsys_krn_sys_fork.flags = 0;

        let result = dispatch_fork(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert_eq!(result, KcallResult::Ok(EINVAL));
    }

    #[test]
    fn test_t12_fork_downgrades_sys_proc_child() {
        // C do_fork.c:105-107 — a SYS_PROC parent → the child is attached to
        // USER_PRIV_ID and gets RTS_NO_PRIV (it needs re-authorization before
        // it can run).
        let mut proc_table = crate::test_helpers::test_proc_table();
        {
            let caller = proc_table.get_mut(ProcNr(0)).unwrap();
            caller.p_endpoint = Endpoint(100);
            caller.p_rts_flags.set(RtsFlagsBits::RECEIVING);
        }
        let mut priv_table = crate::test_helpers::test_priv_table();
        let pid = priv_table.assign_static(ProcNr(0)).expect("priv slot");
        priv_table.get_mut(pid).unwrap().flags.s_flags =
            crate::capability::ProcessCapability::SYS_PROC;
        proc_table.get_mut(ProcNr(0)).unwrap().priv_id = Some(pid);

        let mut msg = Message::default();
        msg.m_u.m_lsys_krn_sys_fork.endpt = 100;
        msg.m_u.m_lsys_krn_sys_fork.slot = 3;
        msg.m_u.m_lsys_krn_sys_fork.flags = 0;

        let result = dispatch_fork(ProcNr(0), &mut proc_table, &mut msg, &priv_table);
        assert!(matches!(result, KcallResult::Ok(_)));
        let child = proc_table.get(ProcNr(3)).unwrap();
        assert_eq!(
            child.priv_id,
            Some(crate::kpriv::USER_PRIV_ID),
            "子进程必须挂 USER_PRIV_ID"
        );
        assert!(
            child.p_rts_flags.is_set(RtsFlagsBits::NO_PRIV),
            "SYS_PROC 父的子进程必须置 RTS_NO_PRIV"
        );
    }

    #[test]
    fn test_t12_runctl_rc_delay_returns_ebusy() {
        // C do_runctl.c:44-50 — RC_DELAY + target SENDING → set MF_SIG_DELAY
        // and return EBUSY (delayed stop, waiting for the IPC to complete).
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(1);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
            target.p_rts_flags.set(RtsFlagsBits::SENDING);
        }
        let target_ep = proc_table.get(target_nr).unwrap().p_endpoint;

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_ep.0;
        msg.m_u.m_m1.m1i2 = RC_STOP;
        msg.m_u.m_m1.m1i3 = RC_DELAY;

        let result = dispatch_runctl(ProcNr(0), &mut proc_table, &msg);
        assert_eq!(result, KcallResult::Ok(EBUSY));
        assert!(
            proc_table
                .get(target_nr)
                .unwrap()
                .p_misc_flags
                .is_set(MiscFlagsBits::SIG_DELAY),
            "EBUSY 路径必须置 MF_SIG_DELAY"
        );
    }

    #[test]
    fn test_t12_clear_idempotent_on_empty_slot() {
        // C do_clear.c:38 — clearing an already-cleared slot → isemptyp → OK
        // (idempotent). C isokendpt does not exclude freed slots, so the second
        // call still resolves to that slot.
        let mut proc_table = crate::test_helpers::test_proc_table();
        let target_nr = ProcNr(1);
        if let Some(target) = proc_table.get_mut(target_nr) {
            target.p_rts_flags.clear(RtsFlagsBits::SLOT_FREE);
        }
        let target_ep = proc_table.get(target_nr).unwrap().p_endpoint;

        let mut priv_table = crate::test_helpers::test_priv_table();
        let mut clock_state = crate::clock::ClockState::new();
        // IRQ-hook cleanup reads the global IRQ_MANAGER (same initialization as
        // the existing clear tests).
        unsafe {
            crate::init_irq_manager_for_test();
        }
        // The IRQ-hook cleanup path of clear needs a BKL witness (the dispatch
        // entry convention, same as the existing tests).
        let bkl_section = crate::smp::bkl_lock_section();

        let mut msg = Message::default();
        msg.m_u.m_m1.m1i1 = target_ep.0;

        let first = dispatch_clear(
            ProcNr(0),
            &mut proc_table,
            &msg,
            &mut priv_table,
            &mut clock_state,
        );
        assert_eq!(first, KcallResult::Ok(OK), "第一次 clear 应成功");

        // C isokendpt does not exclude freed slots → the second call hits
        // isemptyp → OK (not EINVAL).
        let second = dispatch_clear(
            ProcNr(0),
            &mut proc_table,
            &msg,
            &mut priv_table,
            &mut clock_state,
        );
        assert_eq!(
            second,
            KcallResult::Ok(OK),
            "重复 clear 必须幂等返回 OK（C do_clear.c:38）"
        );
        crate::smp::bkl_unlock();
    }
}
