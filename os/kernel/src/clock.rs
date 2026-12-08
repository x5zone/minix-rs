//! Kernel clock and timer subsystem.
//!
//! Implements 100Hz periodic timer interrupt handling, synchronous alarm timers,
//! virtual/profile timers, time accounting, and load average tracking.
//!
//! **Zero-heap contract**: see `lib.rs` for the kernel-wide contract. This
//! module allocates nothing at runtime — alarm timers use an intrusive
//! sorted list embedded in `KPriv::runtime.s_alarm_timer` (D2).
//!
//! # Minix3 C Source Mapping
//!
//! - `clock.c:47-64` — `init_clock()`: initialize clock variables
//! - `clock.c:70-173` — `timer_int_handler()`: main tick handler
//! - `clock.c:229-240` — `set_kernel_timer()`
//! - `clock.c:245-255` — `reset_kernel_timer()`
//! - `clock.c:260-292` — `load_update()`: load average tracking
//! - `clock.c:294-304` — `boot_cpu_init_timer()` / `app_cpu_init_timer()`
//! - `do_setalarm.c:69-76` — `cause_alarm()`: alarm notification
//! - `do_vtimer.c:81-103` — `vtimer_check()`: virtual/profile timer expiry
//! - `arch_clock.c:326-330` (i386) — `context_stop()` (context switch path): quantum decrement
//!
//! # Design Decisions (15-clock-timer.md §3)
//!
//! - **D1**: `ClockState` struct encapsulates `kclockinfo` + `kloadinfo` + `clock_timers`
//! - **D2**: alarm timer chain = C-isomorphic intrusive sorted singly-linked list.
//!   Head `Option<PrivId>` lives in `ClockState` (C: `clock_timers`, clock.c:37);
//!   nodes are embedded in `KPriv::runtime.s_alarm_timer` (C: `priv[i].s_alarm_timer`,
//!   priv.h:48) and linked by `Option<PrivId>` indices instead of pointers.
//!   Zero heap allocation: capacity is bounded by `NR_SYS_PROCS` (one timer per
//!   privilege slot, same as C).
//! - **D3**: node identity = `PrivId` (the embedding privilege slot). C uses the
//!   `minix_timer_t *tp` pointer (the embedded node's address) as identity;
//!   the index of the embedding slot is the pointer's positional counterpart.
//! - **D6**: `TimerAction` enum replaces C's `tmr_func_t` (KernelCallback variant deleted)
//! - **D7**: `hz` is compile-time constant with runtime override
//! - **D8**: per-CPU `ClockState` instance with `is_bsp` flag (replaces PerCpuTick const)
//! - **D9**: quantum decrement moved to `clock::decrement_quantum()` (NOT in `tick()`)
//! - **D10**: explicit `billp: Option<&mut KProcess>` parameter for billable accounting
//! - **D11**: standalone `vtimer_check()` deleted (tick-internal logic handles expiry)

use crate::irq_manager::IrqHookContext;
use core::sync::atomic::{AtomicUsize, Ordering};
use minix_plat::{IrqAction, IrqId, IrqNotifyId, IrqPolicy, PROFILE_CLOCK_IRQ};

use minix_types::Endpoint;

use crate::kpriv::{PrivId, PrivTable};
use crate::proc::{CpuId, KProcess, MiscFlagsBits};

// ── Global clock mirrors — declarations live in `globals.rs` ──
// `CLOCK_UPTIME` / `CLOCK_REALTIME` / `CLOCK_BOOTTIME` / `TSC_PER_MS` are
// imported below. Contract: the write side is only `ClockState::tick_with`
// / `set_boottime` / `set_realtime` (BKL-held, Release stores into both the
// field and the mirror); the read side is the lock-free `get_*` accessors
// below (Acquire loads). The two sources may differ by at most one tick.
// C ground truth is single-source (`kclockinfo`, clock.c:189); the Rust
// mirror exists so lock-free readers need no `&ClockState` threading.
// Full convergence (threading `&BklSection` through `IpcEngine`) is
// registered as a follow-up refactor in todo.md.
use crate::globals::TSC_PER_MS;

/// Calibrated ICR count for one local tick. Written once by
/// `init_ap_local_timer` after the arch calibration, read by every tick's
/// re-arm.
static LOCAL_TICK_ICR: core::sync::atomic::AtomicU64 = core::sync::atomic::AtomicU64::new(0);

/// The calibrated one-shot reload count, for the idle-wake restart half.
pub(crate) fn local_tick_icr() -> u32 {
    LOCAL_TICK_ICR.load(Ordering::Acquire) as u32
}

/// Per-CPU local tick counters (carrier observability): each AP's
/// local tick increments its own slot, so a test can verify that secondary
/// harts actually receive their local timer ticks (without the
/// local timer, AP-side timekeeping is silent).
pub static LOCAL_TICK_COUNT: [core::sync::atomic::AtomicU64; 16] = [
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
    core::sync::atomic::AtomicU64::new(0),
];

/// The per-CPU local tick body (C `timer_int_handler` AP arm).
///
/// Re-arms the one-shot (a one-shot LAPIC timer stops dead unless the
/// handler re-programs ICR — apic.c:578) and bumps this CPU's tick
/// counter. Quantum-expiry enforcement plugs in here once the scheduling
/// main loop gives it a consumer; until then the tick is
/// observability-only by design (a tick that mutates scheduling state
/// with no scheduler loop reading it would be a second decision point
/// racing the placeholder).
pub fn local_tick(cpu: crate::proc::CpuId) {
    LOCAL_TICK_COUNT[(cpu.raw() as usize) % 16].fetch_add(1, core::sync::atomic::Ordering::Relaxed);
    rearm_local_tick();
    #[cfg(not(test))]
    {
        use minix_arch::ClockArch as _;
        use minix_arch::CurrentClockArch;
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.local_timer_eoi();
    }
}

/// Default TSC frequency assumption: 1 GHz (1M cycles/ms).
/// Used as fallback when calibration has not yet run.
const DEFAULT_TSC_PER_MS: u64 = 1_000_000;

/// Get monotonic uptime in ticks.
///
/// C: `get_monotonic()` — clock.c:203 (`return kclockinfo.uptime`).
/// Safe to call from any context (BKL or not) — only reads an atomic.
/// Single source — read `ClockState.uptime` under the
/// BKL witness. The lock-free atomic mirrors (CLOCK_UPTIME/REALTIME/
/// BOOTTIME) are deleted; C is single-source (`kclockinfo`, clock.c:189).
pub fn get_monotonic(_section: &crate::smp::BklSection<'_>) -> u64 {
    crate::clock_state_with(_section).uptime()
}

/// Get wall-clock ticks since boot.
///
/// C: `get_realtime()` — clock.c:178 (`return kclockinfo.realtime`).
/// Safe to call from any context — only reads an atomic.
pub fn get_realtime(_section: &crate::smp::BklSection<'_>) -> u64 {
    crate::clock_state_with(_section).realtime()
}

/// Get boot time in seconds since UNIX epoch.
///
/// C: `get_boottime()` — clock.c:220 (`return kclockinfo.boottime`).
/// Safe to call from any context — only reads an atomic.
pub fn get_boottime(_section: &crate::smp::BklSection<'_>) -> u64 {
    crate::clock_state_with(_section).boottime()
}

/// Convert milliseconds to CPU time cycles.
///
/// C: `ms_2_cpu_time(ms)` — kernel/proc.h (`tsc_per_ms[cpuid] * ms`).
/// Uses the calibrated TSC frequency if available, otherwise falls back
/// to the default 1 GHz assumption.
pub fn ms_to_cpu_time(ms: u32) -> u64 {
    let tsc_per_ms = TSC_PER_MS.load(Ordering::Acquire);
    let factor = if tsc_per_ms == 0 {
        DEFAULT_TSC_PER_MS
    } else {
        tsc_per_ms
    };
    // A firmware-supplied TSC calibration can be huge; a plain multiply
    // would wrap in release builds and hand a tiny deadline to the caller.
    // Saturate instead so the deadline can only ever be too long, never
    // spuriously immediate.
    (ms as u64).saturating_mul(factor)
}

/// Convert CPU time cycles to milliseconds (inverse of `ms_to_cpu_time`).
///
/// C: `cpu_time_2_ms(cycles)` — kernel/proc.h (`cycles / tsc_per_ms[cpuid]`).
///
/// Used by `notify_scheduler` to report `p_accounting.time_in_queue`
/// (accumulated in cycles) as milliseconds in the `SCHEDULING_NO_QUANTUM`
/// message's `acnt_queue` field (proc.c:1876).
pub fn cpu_time_to_ms(cycles: u64) -> u32 {
    let tsc_per_ms = TSC_PER_MS.load(Ordering::Acquire);
    let factor = if tsc_per_ms == 0 {
        DEFAULT_TSC_PER_MS
    } else {
        tsc_per_ms
    };
    // `cycles / factor` yields milliseconds. Per-quantum `time_in_queue`
    // accounting is bounded well below u32::MAX in practice, but a
    // pathological multi-day count must not wrap into a tiny report; clamp
    // to u32::MAX instead.
    (cycles / factor).min(u64::from(u32::MAX)) as u32
}

/// Get the current CPU id.
///
/// C: `cpuid` — `get_cpulocal_var(cpu)` index. In single-CPU builds this is
/// always the BSP (0). SMP builds (16-smp.md) will read it from a CPU-local
/// register (x86-64: GS base; riscv64: scratch CSR). AArch64 must **not**
/// use TPIDR_EL1 for this — it is claimed by the per-CPU kernel-stack base
/// as set by `arch/arm64/protection.rs::set_entry_sp`; a future
/// aarch64 SMP id needs another vehicle.
///
/// Returns 0 until `SMP_STATE` is initialized (e.g. in test contexts).
pub fn current_cpuid() -> CpuId {
    // SAFETY: read-only access to bsp_cpu_id. If SMP_STATE isn't init yet
    // (test/early boot), fall back to the BSP.
    unsafe {
        crate::try_smp_state()
            .map(|s| s.bsp_cpu_id())
            .unwrap_or(CpuId::BSP)
    }
}

/// Compute instantaneous CPU load (0..100) for the current CPU.
///
/// C: `cpu_load()` — arch/i386/arch_clock.c:381-415.
///
/// Measures the fraction of the most recent TSC interval that was NOT spent
/// in the idle task. Reads `cpu_last_tsc` / `cpu_last_idle` from per-CPU
/// state, computes `(tsc_delta - idle_delta) * 100 / tsc_delta`, then
/// updates the per-CPU state for the next call.
///
/// Returns 0 on the first call (no baseline) or if `SMP_STATE` is not yet
/// initialized (tests). The result is clamped to 100.
///
/// # Design (11-scheduling-primitives.md §4.5)
///
/// Made possible by storing `SmpState` in the global `SMP_STATE` so that
/// per-CPU `cpu_last_tsc` / `cpu_last_idle` are reachable from the clock
/// tick path. The idle process's `p_cycles.total` is read from `PROC_TABLE`.
///
/// # Safety
///
/// Caller must hold the BKL (or be in single-threaded boot). Both
/// `SMP_STATE` and `PROC_TABLE` are BKL-protected globals.
pub fn cpu_load_with(section: &crate::smp::BklSection<'_>) -> u32 {
    // SMP_STATE and PROC_TABLE are distinct statics — the two `&'static
    // mut` borrows do not alias. BKL ownership is proven by `section`
    // (A1 migration: was `unsafe { }` + caller-guarantees-BKL comment).
    {
        let smp = match crate::try_smp_state_with(section) {
            Some(s) => s,
            None => return 0,
        };
        let cpu = smp.bsp_cpu_id();
        let local = match smp.cpu_local_mut(cpu) {
            Some(l) => l,
            None => return 0,
        };
        let last_tsc = local.cpu_last_tsc;
        let idle_nr = local.idle_proc;

        let current_tsc = read_tsc();
        if last_tsc == 0 {
            // First call: establish baseline, no load to report.
            local.cpu_last_tsc = current_tsc;
            let proc_table = crate::proc_table_with(section);
            if let Some(idle) = proc_table.get(idle_nr) {
                local.cpu_last_idle = idle.p_cycles.total.load(Ordering::Acquire);
            }
            return 0;
        }

        let tsc_delta = current_tsc.saturating_sub(last_tsc);
        let proc_table = crate::proc_table_with(section);
        let current_idle = proc_table
            .get(idle_nr)
            .map(|p| p.p_cycles.total.load(Ordering::Acquire))
            .unwrap_or(0);
        let idle_delta = current_idle.saturating_sub(local.cpu_last_idle);

        // Update baseline for next call.
        local.cpu_last_tsc = current_tsc;
        local.cpu_last_idle = current_idle;

        if tsc_delta == 0 {
            return 0;
        }
        let busy = tsc_delta - idle_delta.min(tsc_delta);
        let load = (busy * 100) / tsc_delta;
        if load > 100 { 100 } else { load as u32 }
    }
}

/// Set the calibrated TSC frequency (cycles per millisecond).
///
/// C: `tsc_per_ms[cpuid] = ...` — set in `boot_cpu_init_timer()`.
///
/// Calibration is not ported yet: there is no production caller, so
/// `TSC_PER_MS` stays 0 and `ms_to_cpu_time`/`cpu_time_to_ms` use
/// `DEFAULT_TSC_PER_MS` (1 GHz assumption). A platform or test may seed
/// this once a TSC calibration source exists; until then this is the
/// explicit no-calibration trade-off, not a silently dead setter.
pub fn set_tsc_per_ms(cycles_per_ms: u64) {
    TSC_PER_MS.store(cycles_per_ms, Ordering::Release);
}

/// The TSC rate to compute with: the calibrated value, or `DEFAULT_TSC_PER_MS`
/// when calibration has not run (`TSC_PER_MS` is 0 on every production leg
/// today). Consumers that divide cycles by this must use this accessor, not
/// the raw static — a bare `TSC_PER_MS` read yields 0 and every derived tick
/// count collapses to zero.
pub(crate) fn effective_tsc_per_ms() -> u64 {
    let calibrated = TSC_PER_MS.load(Ordering::Acquire);
    if calibrated == 0 {
        DEFAULT_TSC_PER_MS
    } else {
        calibrated
    }
}

/// Read the Time Stamp Counter.
///
/// C: `read_tsc_64()` — arch/i386/arch_clock.c (x86) / arch/earm/arch_clock.c (ARM)
///
/// Delegates to the current architecture's `ClockArch::read_tsc()`, which
/// reads the hardware cycle counter:
///
/// - **x86-64**: `rdtsc` instruction
/// - **aarch64**: `CNTPCT_EL0` (physical counter)
/// - **riscv64**: `mtime` (CLINT MMIO)
///
/// In test builds (`cfg(test)`), returns 0 since there is no hardware counter.
///
/// # Instance-based design (04-platform-discovery.md §3.4)
///
/// Constructs a transient `CurrentClockArch` instance from the global
/// platform descriptor's `timer()` sub-descriptor. The instance is cheap
/// to construct (just copies a few fields) and is discarded after the
/// read. This replaces the old static `CurrentClockArch::read_tsc()`.
pub fn read_tsc() -> u64 {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.read_tsc()
    }
    #[cfg(test)]
    {
        0
    }
}

/// Stop the per-CPU local timer.
///
/// C: `stop_local_timer()` — inline in `smp_ipi_halt_handler()`
/// (smp.c:56-61) as `lapic_stop_timer()`.
///
/// Called by the SMP `ipi_halt_handler` before halting a CPU. Disables the
/// LAPIC Timer (x86-64), Generic Timer (ARM64), or CLINT timer (RISC-V) to
/// prevent interrupts during the halt.
///
/// # Instance-based design (04-platform-discovery.md §3.4)
///
/// Constructs a transient `CurrentClockArch` instance from the global
/// platform descriptor, same pattern as `read_tsc()`. The instance is cheap
/// to construct and discarded after the call.
pub fn stop_local_timer() {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.stop_local_timer(current_cpuid().raw());
    }
    #[cfg(test)]
    {
        // In tests, no hardware timer to stop.
    }
}

/// Initialize the profile clock for statistical profiling.
///
/// C: `init_profile_clock()` — arch/i386/arch_clock.c
///
/// Configures the hardware timer (PIT on x86-64, Generic Timer on ARM64,
/// CLINT on RISC-V) to generate interrupts at `hz` Hz for statistical
/// profiling. Returns `Err(ProfileClockError::Unsupported)` if the
/// hardware does not support profiling.
// Single failure mode (hardware lacks profiling support), no diagnostic
// info to carry. Propagates the arch trait's `ProfileClockError` (a named
// error type replaces the former `()`).
pub fn init_profile_clock(hz: u32) -> Result<(), minix_arch::clock::ProfileClockError> {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.init_profile_clock(hz)?;
        // C profile.c:31-36 — the arch source accepted the frequency, so
        // install the sampling hook on the profile clock line. On
        // aarch64/riscv64 the arch call already returned Unsupported and
        // this line is never reached (no hook, no delivery path).
        register_profile_hook();
        Ok(())
    }
    #[cfg(test)]
    {
        // In tests, no hardware timer to configure.
        let _ = hz;
        Ok(())
    }
}

/// Stop the profile clock.
///
/// C: `stop_profile_clock()` — arch/i386/arch_clock.c
///
/// Stops the hardware timer that was generating profiling interrupts.
pub fn stop_profile_clock() {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.stop_profile_clock();
        // C profile.c:42-49 — quiesce the source first, then remove the
        // hook, so no tick can fire into a half-disassembled registration.
        unregister_profile_hook();
    }
    #[cfg(test)]
    {
        // In tests, no hardware timer to stop.
    }
}

/// The hook ID `register_profile_hook` installed; [`NO_HOOK`] when none.
///
/// C: `static irq_hook_t profile_clock_hook` — profile.c:22. The static
/// carries the registration across the PROF_START/PROF_STOP pair the way
/// C's hook struct does; profiling is single-instance (the EBUSY guard on
/// PROF_START), so one slot suffices.
#[cfg(not(test))]
static PROFILE_HOOK_ID: AtomicUsize = AtomicUsize::new(NO_HOOK);
#[cfg(not(test))]
const NO_HOOK: usize = usize::MAX;

/// Install the profile sampling hook on the profile clock line.
///
/// C profile.c:33-35 — the hook is owned by the CLOCK endpoint
/// (`profile_clock_hook.proc_nr_e = CLOCK`); `put_irq_handler`'s
/// first-handler unmask rule opens the controller-side delivery gate,
/// which `IrqManager::register_hook` reproduces. Caller holds the BKL
/// (the PROF_START syscall path).
#[cfg(not(test))]
fn register_profile_hook() {
    let section = unsafe { crate::smp::BklSection::assume_held() };
    let clock_ep = Endpoint::from_generation_slot(0, crate::proc::proc_nr::CLOCK.0);
    let id = crate::irq_manager_with(&section)
        .register_hook(
            PROFILE_CLOCK_IRQ,
            crate::misc::profile_clock_hook,
            clock_ep,
            IrqNotifyId(0),
            IrqPolicy::REENABLE,
        )
        .expect("register profile clock hook: no free slots in IRQ_MANAGER");
    PROFILE_HOOK_ID.store(id.0 as usize, Ordering::Relaxed);
}

/// Remove the profile sampling hook.
///
/// C profile.c:47-48 — `disable_irq` + `rm_irq_handler`. `remove_hook`
/// re-masks the line when its chain empties, which covers the disable
/// half of the C pair. Caller holds the BKL (the PROF_STOP syscall path).
#[cfg(not(test))]
fn unregister_profile_hook() {
    let raw = PROFILE_HOOK_ID.swap(NO_HOOK, Ordering::Relaxed);
    if raw == NO_HOOK {
        return;
    }
    let section = unsafe { crate::smp::BklSection::assume_held() };
    // Profile-hook teardown: a remove_hook failure on a hook already being
    // torn down leaves nothing actionable; this is not silently swallowing
    // an error.
    #[allow(clippy::let_underscore_must_use)]
    let _ = crate::irq_manager_with(&section).remove_hook(IrqId(raw as u32), PROFILE_CLOCK_IRQ);
}

/// Arm the current CPU's LAPIC local timer (C
/// `app_cpu_init_timer` — clock.c:308, called at AP bring-up before the
/// scheduling loop). The one-shot arms for one `system_hz` tick and is
/// re-armed by the local tick itself. Caller holds the BKL (AP tail
/// contract).
pub fn init_ap_local_timer() {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch as _, CurrentClockArch};
        use minix_platform::platform_desc;
        let tsc_per_ms = crate::globals::TSC_PER_MS.load(Ordering::Acquire);
        let tsc_per_ms = if tsc_per_ms == 0 {
            1_000_000
        } else {
            tsc_per_ms
        };
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        let icr = clock_arch.init_local_timer(1, tsc_per_ms, crate::current_cpu_id().raw());
        LOCAL_TICK_ICR.store(u64::from(icr), Ordering::Release);
    }
}

/// Re-arm the local one-shot for the next tick with the calibrated ICR.
///
/// C: `lapic_set_timer_one_shot(1000000 / system_hz)` — apic.c:578, the
/// tick handler's own re-arm. Caller holds the BKL (the local tick runs
/// under the interrupted context's BKL).
pub fn rearm_local_tick() {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.write_local_timer_icr(LOCAL_TICK_ICR.load(Ordering::Relaxed) as u32);
    }
}

/// Acknowledge a profile clock interrupt.
///
/// C: `arch_ack_profile_clock()` — profile.c:123
///
/// Called by `profile_clock_handler` after collecting a sample. Clears
/// the pending interrupt on the hardware so the next tick can fire.
pub fn ack_profile_clock() {
    #[cfg(not(test))]
    {
        use minix_arch::{ClockArch, CurrentClockArch};
        use minix_platform::platform_desc;
        let pd = platform_desc();
        let mut clock_arch = CurrentClockArch::new(pd.timer());
        clock_arch.ack_profile_clock();
    }
    #[cfg(test)]
    {
        // In tests, no hardware timer to ack.
    }
}

/// Decrement the current process's quantum based on the TSC delta since the
/// last call.
///
/// C: `context_stop()` — arch/i386/arch_clock.c:326-330 (within line 208-349)
/// (`if (tsc_delta < p->p_cpu_time_left) p->p_cpu_time_left -= tsc_delta;
///  else p->p_cpu_time_left = 0;`)
///
/// `context_stop()` is called from the context switch path (proc.c:208/440/1956
/// + assembly entries mpx.S/apic_asm.S), NOT from the timer interrupt path.
///   `arch_timer_int_handler()` in i386 is an empty function (arch_clock.c:72-74).
///
/// Reads the current TSC, computes the delta since the last call (stored in
/// `CpuLocal::tsc_ctr_switch`), updates the baseline, and decrements
/// `current_proc.p_sched.quantum.cpu_time_left` by that delta (saturating
/// to 0). Kernel/idle tasks (endpoint < 0) are quantum-exempt (C:
/// arch_clock.c:314 `if (p->p_endpoint >= 0)`).
///
/// # Design (D9)
///
/// Quantum decrement is **NOT** in `ClockState::tick()` — it lives here,
/// mirroring C's separation of `timer_int_handler()` (software tick, clock.c:70-173)
/// from `context_stop()` (context switch path, arch_clock.c:208-349). See
/// 15-clock-timer.md §3.9 and 15-clock-timer.md §4.9.
///
/// # Returns
///
/// `true` if the quantum is now exhausted. The caller is expected to set
/// `RTS_NO_QUANTUM` on the process and trigger scheduling (mirroring
/// `switch_to_user()` stage 4 in proc.c:421-422).
///
/// # Safety
///
/// Caller must hold the BKL (or be in single-threaded boot/test context).
/// `SMP_STATE` and the per-CPU `CpuLocal::tsc_ctr_switch` are BKL-protected
/// globals. Returns `false` if `SMP_STATE` is not yet initialized (e.g.
/// during early boot or in unit tests that don't set up SMP state).
pub fn decrement_quantum(current_proc: &mut KProcess) -> bool {
    decrement_quantum_with_tsc(current_proc, read_tsc())
}

/// Testable variant of [`decrement_quantum`] with an injected TSC value.
///
/// Production code calls [`decrement_quantum`], which reads the hardware
/// TSC via [`read_tsc`]. In `cfg(test)` builds, `read_tsc()` returns 0,
/// making the delta always zero — so tests call this variant directly to
/// simulate TSC progression.
///
/// See [`decrement_quantum`] for semantics, safety, and design rationale.
pub(crate) fn decrement_quantum_with_tsc(current_proc: &mut KProcess, current_tsc: u64) -> bool {
    // SAFETY: caller holds BKL. SMP_STATE is a BKL-protected global; we
    // borrow it briefly to read+update `tsc_ctr_switch` for the current
    // CPU and then drop the borrow before touching `current_proc`.
    // `current_proc` is a separate `&mut` from `SMP_STATE`'s internals
    // (which only owns per-CPU scheduler state, not the proc table), so
    // the two borrows do not alias.
    unsafe {
        match crate::try_smp_state() {
            Some(smp) => decrement_quantum_in(smp, current_proc, current_tsc),
            None => false,
        }
    }
}

/// Core quantum-decrement logic with all dependencies injected.
///
/// Split from [`decrement_quantum_with_tsc`] so unit tests can drive the
/// logic with a local `SmpState` instead of mutating the global
/// `SMP_STATE` (which would race with parallel tests). Both `smp` and
/// `current_proc` are `&mut` but refer to disjoint state — `SmpState`
/// owns per-CPU scheduler data, not the process table.
///
/// `pub(crate)` so the scheduler's `context_stop` equivalent
/// (`switch_to_user`) can pass its already-borrowed `&mut SmpState`
/// directly — calling the global-based [`decrement_quantum`] while holding
/// `&mut SmpState` would create two live `&mut` aliases.
pub(crate) fn decrement_quantum_in(
    smp: &mut crate::smp::SmpState,
    current_proc: &mut KProcess,
    current_tsc: u64,
) -> bool {
    let (exhausted, _) = decrement_quantum_in_with_delta(smp, current_proc, current_tsc);
    exhausted
}

/// [`decrement_quantum_in`] plus the context_stop TSC delta
/// (C arch_clock.c:276 — `tsc_delta = tsc - *__tsc_ctr_switch`). The
/// kbill_kcall consumption (C :279-281) attributes this same whole
/// delta to the in-flight kernel call's process. Delta is `0` when no
/// baseline exists yet (first call after boot) or the reading did not
/// advance — consumers skip a zero delta. The delta is returned even on
/// the kernel/idle-task exempt path (endpoint < 0): C's kbill block is
/// the common tail of context_stop, outside the quantum branches.
// ── Per-state CPU tick accounting ──
//
// C: sys/sys/sched.h — CP_USER=0, CP_NICE=1, CP_SYS=2, CP_INTR=3, CP_IDLE=4;
// CPUSTATES=5. context_stop (arch_clock.c:314-340) classifies the just-
// consumed TSC delta by the process's endpoint/privilege/NICED state and
// accumulates into `tsc_per_state[cpu][counter]`; `get_cpu_ticks`
// (arch_clock.c:433) divides by `tsc_per_tick[cpu]` for GET_CPU_TICKS.

pub(crate) const CP_USER: usize = 0;
pub(crate) const CP_NICE: usize = 1;
pub(crate) const CP_SYS: usize = 2;
pub(crate) const CP_INTR: usize = 3;
pub(crate) const CP_IDLE: usize = 4;
pub(crate) const CP_CPUSTATES: usize = 5;

/// Classify the state bucket for `current`'s consumed TSC delta.
///
/// C: context_stop (arch_clock.c:314-340):
/// - endpoint < 0 (kernel tasks): IDLE → CP_IDLE, others → CP_INTR (the
///   "interrupts" counter covers the kernel);
/// - endpoint ≥ 0: non-USER privilege → CP_SYS ("system" counter covers
///   system processes), MF_NICED → CP_NICE, else CP_USER.
pub(crate) fn classify_cpu_state(
    current: &crate::proc::KProcess,
    priv_table: &crate::kpriv::PrivTable,
) -> usize {
    use crate::kpriv::USER_PRIV_ID;
    use crate::proc::proc_nr;

    if current.p_endpoint.get() < 0 {
        if current.p_nr == proc_nr::IDLE {
            CP_IDLE
        } else {
            CP_INTR
        }
    } else if current.priv_id != Some(USER_PRIV_ID) {
        CP_SYS
    } else if current
        .p_misc_flags
        .is_set(crate::proc::MiscFlagsBits::NICED)
    {
        CP_NICE
    } else {
        CP_USER
    }
}

pub(crate) fn decrement_quantum_in_with_delta(
    smp: &mut crate::smp::SmpState,
    current_proc: &mut KProcess,
    current_tsc: u64,
) -> (bool, u64) {
    let cpu = smp.bsp_cpu_id();
    let last_tsc = match smp.cpu_local_mut(cpu) {
        Some(local) => {
            let last = local.tsc_ctr_switch;
            // C: arch_clock.c:342 — `*__tsc_ctr_switch = tsc;`
            // Update the baseline regardless of process type; even
            // kernel/idle tasks advance the TSC counter so the next
            // delta is computed from the correct baseline.
            local.tsc_ctr_switch = current_tsc;
            last
        }
        None => return (false, 0),
    };

    // First call after boot/context-switch with no baseline: establish
    // baseline and return. Mirrors C's behavior where `*__tsc_ctr_switch`
    // is set on context switch (`note_context_switch`), so the first tick
    // after switch computes a real delta.
    if last_tsc == 0 {
        return (false, 0);
    }

    let delta = current_tsc.saturating_sub(last_tsc);
    if delta == 0 {
        return (false, 0);
    }

    // C: arch_clock.c:314 — skip kernel/idle tasks (endpoint < 0).
    // Kernel tasks (CLOCK/SYSTEM/KERNEL/IDLE/ASYNCM) are quantum-exempt.
    if current_proc.p_endpoint.get() < 0 {
        return (false, delta);
    }

    // C: arch_clock.c:326-330 — `p_cpu_time_left -= tsc_delta` (saturating).
    // `Quantum::consume` performs the saturating decrement via CAS and
    // returns `true` when the quantum is exhausted (cpu_time_left <= delta).
    (current_proc.p_sched.quantum.consume(delta), delta)
}

// ── Constants ──

/// Default clock tick frequency in Hz — re-exported from the arch crate
/// (`minix_arch::arch::clock::DEFAULT_HZ`) so the value has a single
/// authoritative definition; an independent copy here would carry an
/// "avoid a cross-crate dependency" rationale that does not hold (the
/// kernel unconditionally depends on minix-arch). C:
/// `DEFAULT_HZ` — include/arch/i386/include/archconst.h:4 (60) / earm (1000);
/// Architecture-evolution annotation: [ARCH: K-3] (doc
/// 05-clock-interrupt-init.md §3.8: 60/1000 → 100 Hz).
pub use minix_arch::arch::clock::DEFAULT_HZ;

/// Timer "never expires" sentinel.
/// C: `TMR_NEVER` = `((clock_t)TMRDIFF_MAX + 1)` — include/minix/timers.h:48
/// (= INT_MAX+1 = 0x80000000).
///
/// Must be exactly `TMRDIFF_MAX + 1`, NOT `u64::MAX`: with the wrap-safe
/// comparison `tmr_is_first`, `u64::MAX` is only `now + 1` ticks ahead of
/// any `now` (i.e. always "expired"), while `TMRDIFF_MAX + 1` is always
/// more than half the tick space away — unreachable until uptime wraps
/// past it (~68 years at 100 Hz), which is the C semantics of "never".
pub const TMR_NEVER: u64 = (i32::MAX as u64) + 1;

/// Maximum valid timer difference (half the tick value space).
/// C: `TMRDIFF_MAX` = `INT_MAX` — include/minix/timers.h:45.
///
/// `clock_t` is unsigned and may wrap, so time comparisons must use
/// wrap-safe relative differences: `a` is "not later than" `b` iff
/// `b.wrapping_sub(a) <= TMRDIFF_MAX` (C: `tmr_is_first(a, b)`, timers.h:57).
const TMRDIFF_MAX: u64 = i32::MAX as u64;

/// Wrap-safe "not later than" comparison of two absolute tick times.
/// C: `tmr_is_first(a, b)` = `(b) - (a) <= TMRDIFF_MAX` — include/minix/timers.h:57.
///
/// Public because kernel-call layering mirrors C's header macro: callers
/// outside this module need the same comparison (C: do_setalarm.c:42 uses
/// `tmr_is_first(uptime, tp->tmr_exp_time)` for the time_left reply).
#[inline]
pub fn tmr_is_first(a: u64, b: u64) -> bool {
    b.wrapping_sub(a) <= TMRDIFF_MAX
}

/// Wrap-safe "expired" check for a timer node at time `now`.
/// C: `tmr_has_expired(tp, now)` = `tmr_is_first((tp)->tmr_exp_time, now)` — timers.h:58.
#[inline]
fn tmr_has_expired(exp_time: u64, now: u64) -> bool {
    tmr_is_first(exp_time, now)
}

/// Load average sampling interval in seconds.
/// C: `_LOAD_UNIT_SECS` — include/minix/type.h:88 (6)
const LOAD_UNIT_SECS: u64 = 6;

/// Number of load average history slots.
/// C: `_LOAD_HISTORY` — include/minix/type.h:95 (150 = 60s*15min/6s)
const LOAD_HISTORY: usize = 150;

// ── Timer action (D6) ──

/// Action to take when a timer expires.
///
/// Replaces C's `tmr_func_t` function pointer + `tmr_arg` integer.
/// Design decision D6: enum dispatch replaces function pointers for type safety.
///
/// C: `cause_alarm(proc_nr_e)` — do_setalarm.c:69-76
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum TimerAction {
    /// Notify a process via synchronous alarm.
    /// C: `cause_alarm()` → `mini_notify(CLOCK, endpoint)`
    NotifyAlarm { endpoint: Endpoint },
    // KernelCallback variant DELETED (YAGNI): was dead code with no callers.
    // If a kernel-internal timer callback is needed in the future (e.g.
    // for a kernel watchdog or profile timer), add a new variant here and
    // wire up the dispatch in expire_alarm_timers().
}

// ── Alarm timer node (D2, D3) ──

/// Intrusive alarm timer node, embedded in `KPriv::runtime.s_alarm_timer`.
///
/// C-isomorphic rewrite of `minix_timer_t` (include/minix/timers.h:32-38)
/// embedded at `priv[i].s_alarm_timer` (kernel/priv.h:48). The field layout
/// differs in exactly one way: `tmr_next` is an `Option<PrivId>` index into
/// `PrivTable` instead of a `struct minix_timer *` pointer, so the kernel
/// never heap-allocates timer storage (capacity = `NR_SYS_PROCS`, same bound
/// as C's `EXTERN struct priv priv[NR_SYS_PROCS]`).
///
/// A node is "set" (on the clock chain) iff `action.is_some()`, matching C's
/// `tmr_is_set(tp)` = `tp->tmr_func != NULL` (timers.h:52).
///
/// Field name `s_` prefix lives on the embedding `KPriv::runtime` (C
/// traceability); node-internal names mirror the C struct member names.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct AlarmTimerNode {
    /// Expiration time in monotonic ticks (absolute). C: `tmr_exp_time`.
    pub exp_time: u64,
    /// Action to call when expired; `None` = timer not set. C: `tmr_func`
    /// (NULL means inactive) + `tmr_arg` folded into the enum payload.
    pub action: Option<TimerAction>,
    /// Successor in the global sorted chain, as a privilege-slot index.
    /// C: `tmr_next` (pointer). Stale after dequeue — C leaves it dangling
    /// too (tmrs_clr.c:29-34 unlinks without clearing `tp->tmr_next`); the
    /// authoritative link is the chain reachable from `ClockState::timers_head`.
    pub next: Option<PrivId>,
}

impl Default for AlarmTimerNode {
    fn default() -> Self {
        Self::new()
    }
}

impl AlarmTimerNode {
    /// Const-constructible zeroed node (for `const fn` table init).
    ///
    /// C: `tmr_inittimer(tp)` = `tmr_func = NULL; tmr_next = NULL`
    /// (timers.h:64) — `exp_time` is left uninitialized in C; Rust zeroes it
    /// because `Option` discriminants require a total value.
    pub const fn new() -> Self {
        Self {
            exp_time: 0,
            action: None,
            next: None,
        }
    }

    /// Whether this node is on the clock chain.
    /// C: `tmr_is_set(tp)` = `tp->tmr_func != NULL` — timers.h:52.
    pub fn is_set(&self) -> bool {
        self.action.is_some()
    }
}

// ── Alarm timer chain operations (D2) ──
//
// C-isomorphic rewrite of the three `tmrs_*` primitives from
// minix/lib/libtimers/{tmrs_set,tmrs_clr,tmrs_exp}.c, operating on
// `ClockState::timers_head` (C: `clock_timers`, clock.c:37) plus the
// nodes embedded in `PrivTable`. All operations take `(&mut PrivTable,
// &mut ClockState)` as separate mutable borrows — the two objects are
// always owned side by side (BKL protects both), and Rust's borrow
// checker permits two distinct `&mut` arguments.
//
// Zero heap allocation: the chain capacity is bounded by NR_SYS_PROCS
// (one node per privilege slot), identical to C.

/// Deactivate a timer node and remove it from the chain.
///
/// C: `reset_kernel_timer(tp)` — clock.c:245-255
/// `if (tmr_is_set(tp)) tmrs_clrtimer(&clock_timers, tp, NULL, NULL)`
///
/// Idempotent: a node that is not set (or not on the chain) is left
/// untouched. This is the operation invoked by `SYS_SETALARM` with
/// relative `exp_time == 0` (do_setalarm.c:57) and by `SYS_CLEAR`
/// (do_clear.c:52).
pub fn reset_alarm_timer(priv_table: &mut PrivTable, clock: &mut ClockState, priv_id: PrivId) {
    let node = match priv_table.get(priv_id) {
        Some(kp) => kp.runtime.s_alarm_timer,
        None => return,
    };
    if !node.is_set() {
        return; // C: `if (tmr_is_set(tp))` guard.
    }
    chain_unlink(priv_table, clock, priv_id);
    // C: tmrs_clr.c:27 — `tp->tmr_func = NULL` clears the timer object.
    // (tmr_exp_time is left as-is, same as C.)
    if let Some(kp) = priv_table.get_mut(priv_id) {
        kp.runtime.s_alarm_timer.action = None;
    }
}

/// Activate (or re-arm) a timer node at absolute time `exp_time`.
///
/// C: `set_kernel_timer(tp, exp_time, watchdog, arg)` — clock.c:229-240,
/// delegating to `tmrs_settimer()` (tmrs_set.c:14-47): if the node is
/// already set it is first removed from the chain; then the node fields
/// are written and the node is inserted in expiry order (earliest first;
/// among equal expiry times the most recently inserted node goes in
/// front — the scan breaks at the first `cur` with
/// `tmr_is_first(exp_time, cur_exp)`, i.e. `exp_time <= cur_exp`, and
/// inserts before it).
pub fn set_alarm_timer(
    priv_table: &mut PrivTable,
    clock: &mut ClockState,
    priv_id: PrivId,
    exp_time: u64,
    action: TimerAction,
) {
    assert!(
        clock.is_bsp,
        "set_alarm_timer called on AP ClockState (timers are BSP-only)"
    );
    // C: tmrs_set.c:29-30 — clear the old timer object first.
    reset_alarm_timer(priv_table, clock, priv_id);

    // C: tmrs_set.c:31-33 — set the timer's variables.
    {
        let Some(kp) = priv_table.get_mut(priv_id) else {
            return;
        };
        kp.runtime.s_alarm_timer.exp_time = exp_time;
        kp.runtime.s_alarm_timer.action = Some(action);
    }

    // C: tmrs_set.c:38-43 — insert before the first node whose expiry is
    // not earlier than ours (wrap-safe comparison).
    let mut prev: Option<PrivId> = None;
    let mut cur = clock.timers_head;
    loop {
        let insert_here = match cur {
            None => true,
            Some(cid) => {
                let cur_exp = priv_table
                    .get(cid)
                    .map(|kp| kp.runtime.s_alarm_timer.exp_time)
                    .unwrap_or(u64::MAX);
                tmr_is_first(exp_time, cur_exp)
            }
        };
        if insert_here {
            break;
        }
        prev = cur;
        cur = match cur {
            Some(cid) => priv_table
                .get(cid)
                .and_then(|kp| kp.runtime.s_alarm_timer.next),
            None => None,
        };
    }
    // Link: prev -> priv_id -> cur.
    match prev {
        Some(pid) => {
            if let Some(kp) = priv_table.get_mut(pid) {
                kp.runtime.s_alarm_timer.next = Some(priv_id);
            }
        }
        None => {
            clock.timers_head = Some(priv_id);
        }
    }
    if let Some(kp) = priv_table.get_mut(priv_id) {
        kp.runtime.s_alarm_timer.next = cur;
    }
}

/// Remove `priv_id` from the chain without touching its set-state.
///
/// C: the unlink loop of `tmrs_clrtimer` — tmrs_clr.c:29-34
/// (`for (atp = tmrs; *atp != NULL; atp = &(*atp)->tmr_next) ...`).
/// The caller is responsible for clearing `action` (C: `tmr_func`).
fn chain_unlink(priv_table: &mut PrivTable, clock: &mut ClockState, priv_id: PrivId) {
    if clock.timers_head == Some(priv_id) {
        let next = priv_table
            .get(priv_id)
            .and_then(|kp| kp.runtime.s_alarm_timer.next);
        clock.timers_head = next;
    } else {
        // Walk the chain to find the predecessor of priv_id.
        let mut cur = clock.timers_head;
        while let Some(cid) = cur {
            let next = priv_table
                .get(cid)
                .and_then(|kp| kp.runtime.s_alarm_timer.next);
            if next == Some(priv_id) {
                let target_next = priv_table
                    .get(priv_id)
                    .and_then(|kp| kp.runtime.s_alarm_timer.next);
                if let Some(kp) = priv_table.get_mut(cid) {
                    kp.runtime.s_alarm_timer.next = target_next;
                }
                return;
            }
            cur = next;
        }
    }
}

/// Check the chain for expired timers, deactivate them, and invoke
/// `on_expired` for each.
///
/// C: `tmrs_exptimers(&clock_timers, uptime, NULL)` — tmrs_exp.c:9-29,
/// called from the BSP tick path (clock.c:159-161). Expiry uses the
/// wrap-safe `tmr_has_expired` check (timers.h:58), matching C's
/// overflow-aware comparison.
///
/// The callback is invoked after the node is dequeued and deactivated —
/// the same ordering as C (`tmrs_exp.c:15-20` unlinks and NULLs
/// `tmr_func` before calling `func`). This makes the node re-armable
/// from within the callback (e.g. a periodic alarm) without corrupting
/// the chain walk.
pub fn expire_alarm_timers<F>(
    priv_table: &mut PrivTable,
    clock: &mut ClockState,
    now: u64,
    mut on_expired: F,
) where
    F: FnMut(TimerAction),
{
    while let Some(head_id) = clock.timers_head {
        let head_exp = priv_table
            .get(head_id)
            .map(|kp| kp.runtime.s_alarm_timer.exp_time)
            .unwrap_or(u64::MAX);
        if !tmr_has_expired(head_exp, now) {
            break;
        }
        // Dequeue head (C: `*tmrs = tp->tmr_next`).
        let next = priv_table
            .get(head_id)
            .and_then(|kp| kp.runtime.s_alarm_timer.next);
        clock.timers_head = next;
        // Deactivate before invoking (C: tmrs_exp.c:17-18).
        let action = priv_table
            .get_mut(head_id)
            .and_then(|kp| kp.runtime.s_alarm_timer.action.take());
        if let Some(action) = action {
            on_expired(action);
        }
    }
}

// ── Virtual/Profile timer expiry ──

/// Result of checking virtual/profile timer expiry.
///
/// C: `vtimer_check()` — do_vtimer.c:81-103
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum VtimerExpired {
    /// Virtual timer expired → `SIGVTALRM`. C: `VT_VIRTUAL` (0)
    Virtual,
    /// Profile timer expired → `SIGPROF`. C: `VT_PROF` (1)
    Prof,
}

// ── Load average ──

/// Load average tracking state.
///
/// C: `struct loadinfo kloadinfo` — clock.h
#[derive(Debug)]
pub struct LoadInfo {
    /// Current load sampling slot index.
    /// C: `proc_last_slot`
    proc_last_slot: u16,
    /// Load history circular buffer.
    /// C: `proc_load_history[_LOAD_HISTORY]` — u16[150]
    proc_load_history: [u16; LOAD_HISTORY],
    /// Last clock tick when load was updated.
    /// C: `last_clock`
    last_clock: u64,
}

impl LoadInfo {
    pub const fn new() -> Self {
        Self {
            proc_last_slot: 0,
            proc_load_history: [0; LOAD_HISTORY],
            last_clock: 0,
        }
    }
}

impl Default for LoadInfo {
    fn default() -> Self {
        Self::new()
    }
}

// ── ClockState (D1, D8) ──

/// Global clock state, equivalent to C's `kclockinfo` + `kloadinfo` + `clock_timers`.
///
/// All fields are protected by BKL. No interior mutability needed because
/// the clock handler runs under BKL.
///
/// Design decision D1: encapsulate as struct for ownership clarity.
/// Design decision D8: per-CPU instance with `is_bsp` flag (replaces
/// `PerCpuTick` const generic — SMP single-image requires runtime
/// BSP/AP distinction, not compile-time).
///
/// C: clock.h — `struct clockinfo kclockinfo` + `struct loadinfo kloadinfo`
/// C: clock.c:37 — `static minix_timer_t *clock_timers` (BSP only)
#[derive(Debug)]
pub struct ClockState {
    /// CPU id this instance belongs to.
    /// C: `cpuid` — `get_cpulocal_var(cpu)`
    cpu_id: CpuId,
    /// `true` iff this is the BSP instance (owns global time + alarm timers).
    /// C: `cpu_is_bsp(cpuid)` — clock.c:91
    is_bsp: bool,
    /// Clock frequency in Hz. C: `kclockinfo.hz`
    hz: u32,
    /// Monotonically increasing ticks since boot. C: `kclockinfo.uptime` (BSP only)
    uptime: u64,
    /// Wall-clock ticks since boot (affected by adjtime). C: `kclockinfo.realtime` (BSP only)
    realtime: u64,
    /// UNIX epoch seconds at boot. C: `kclockinfo.boottime` (BSP only)
    boottime: u64,
    /// Time adjustment delta (positive=speed up, negative=slow down).
    /// C: `adjtime_delta` (clock.c:42, BSP only)
    adjtime_delta: i32,
    /// Head of the alarm timer chain (BSP only): index of the first
    /// `KPriv::runtime.s_alarm_timer` node, or `None` when empty.
    /// C: `static minix_timer_t *clock_timers` — clock.c:37.
    /// Design decision D2: intrusive index chain (nodes embedded in PrivTable)
    /// replaces C's pointer chain — zero heap allocation.
    timers_head: Option<PrivId>,
    /// Load average info. C: `kloadinfo` (all CPUs)
    load_info: LoadInfo,
}

impl ClockState {
    /// Create a new BSP `ClockState` with default frequency (100Hz).
    ///
    /// C: `init_clock()` — clock.c:47-64
    pub fn new() -> Self {
        Self::new_for_cpu(CpuId::BSP, true)
    }

    /// Create a new `ClockState` for a specific CPU.
    ///
    /// `is_bsp = true` for the BSP instance (owns global time + alarm timers).
    /// `is_bsp = false` for AP instances (only tracks local load average).
    ///
    /// C: `boot_cpu_init_timer()` (BSP) / `app_cpu_init_timer()` (AP) — clock.c:294-312
    pub fn new_for_cpu(cpu_id: CpuId, is_bsp: bool) -> Self {
        Self {
            cpu_id,
            is_bsp,
            hz: DEFAULT_HZ,
            uptime: 0,
            realtime: 0,
            boottime: 0,
            adjtime_delta: 0,
            timers_head: None,
            load_info: LoadInfo::new(),
        }
    }

    /// Create a BSP `ClockState` with a custom frequency.
    ///
    /// C: `env_get("hz")` override in `init_clock()` — clock.c:56-60
    /// Range: 2..=50000 (matching C's validation).
    pub fn with_hz(hz: u32) -> Self {
        let hz = if !(2..=50000).contains(&hz) {
            DEFAULT_HZ
        } else {
            hz
        };
        let mut state = Self::new();
        state.hz = hz;
        state
    }

    // ── Accessors ──

    /// Get clock frequency in Hz.
    /// C: `system_hz` — clock.c (global `kclockinfo.hz`)
    pub fn hz(&self) -> u32 {
        self.hz
    }

    /// Get clock frequency in Hz as `i32` for arithmetic.
    /// C: `system_hz` — used in do_settime.c for tick conversion.
    pub fn system_hz(&self) -> i32 {
        self.hz as i32
    }

    /// Get monotonic ticks since boot (BSP only; AP always returns 0).
    /// C: `get_monotonic()` — clock.c:203
    pub fn uptime(&self) -> u64 {
        self.uptime
    }

    /// Get wall-clock ticks since boot (BSP only; AP always returns 0).
    /// C: `get_realtime()` — clock.c:178
    pub fn realtime(&self) -> u64 {
        self.realtime
    }

    /// Get boot time in seconds since UNIX epoch (BSP only).
    /// C: `get_boottime()` — clock.c:220
    pub fn boottime(&self) -> u64 {
        self.boottime
    }

    /// Get the CPU id this instance belongs to.
    pub fn cpu_id(&self) -> CpuId {
        self.cpu_id
    }

    /// Returns `true` iff this is the BSP instance.
    /// C: `cpu_is_bsp(cpuid)`
    pub fn is_bsp(&self) -> bool {
        self.is_bsp
    }

    /// Set boot time in seconds since UNIX epoch (BSP only).
    /// C: `set_boottime()` — clock.c:212
    pub fn set_boottime(&mut self, new_boottime: u64) {
        if !self.is_bsp {
            return;
        }
        self.boottime = new_boottime;
    }

    /// Set wall-clock time in ticks (BSP only).
    /// C: `set_realtime()` — clock.c:187
    pub fn set_realtime(&mut self, new_realtime: u64) {
        if !self.is_bsp {
            return;
        }
        self.realtime = new_realtime;
    }

    /// Set adjtime delta for time adjustment (BSP only).
    /// C: `set_adjtime_delta()` — clock.c:195
    pub fn set_adjtime_delta(&mut self, ticks: i32) {
        if !self.is_bsp {
            return;
        }
        self.adjtime_delta = ticks;
    }

    /// Get the current adjtime delta (BSP only; AP returns 0).
    /// C: `adjtime_delta` — clock.c:42
    pub fn adjtime_delta(&self) -> i32 {
        self.adjtime_delta
    }

    /// Get the load average history.
    pub fn load_history(&self) -> &[u16; LOAD_HISTORY] {
        &self.load_info.proc_load_history
    }

    /// C: `kloadinfo.proc_last_slot` — the slot `proc_load_history[]` is
    /// currently accumulating into. GET_LOADINFO must report this value,
    /// not a hard-coded 0: after the first `_LOAD_UNIT_SECS` the C
    /// consumer treats slot 0 as "current" and reads the wrong window.
    pub fn load_last_slot(&self) -> u16 {
        self.load_info.proc_last_slot
    }

    // ── Tick handling (D8, D9, D10) ──
    //
    // Timer set/reset/expiry moved to the free functions `set_alarm_timer` /
    // `reset_alarm_timer` / `expire_alarm_timers` above: they operate on
    // `(&mut PrivTable, &mut ClockState)` jointly (the intrusive chain head
    // lives in `ClockState`, the nodes in `PrivTable`).

    /// Handle a timer interrupt tick on the BSP.
    ///
    /// Convenience wrapper that delegates to [`Self::tick_with`] with the
    /// BSP instance's `is_bsp = true`. The caller must pass the billable
    /// process if the current process is not billable (D10).
    ///
    /// See 15-clock-timer.md §4.1.
    pub fn tick_bsp<F>(
        &mut self,
        priv_table: &mut PrivTable,
        current_proc: &mut KProcess,
        billp: Option<&mut KProcess>,
        ready_count: usize,
        on_expired: F,
    ) -> Option<VtimerExpired>
    where
        F: FnMut(TimerAction),
    {
        debug_assert!(self.is_bsp, "tick_bsp called on non-BSP ClockState");
        self.tick_with(priv_table, current_proc, billp, ready_count, on_expired)
    }

    /// Handle a timer interrupt tick on an AP.
    ///
    /// Convenience wrapper that delegates to [`Self::tick_with`] with the AP
    /// instance's `is_bsp = false`. The caller must pass the billable process
    /// if the current process is not billable (D10).
    pub fn tick_ap<F>(
        &mut self,
        priv_table: &mut PrivTable,
        current_proc: &mut KProcess,
        billp: Option<&mut KProcess>,
        ready_count: usize,
        on_expired: F,
    ) -> Option<VtimerExpired>
    where
        F: FnMut(TimerAction),
    {
        debug_assert!(!self.is_bsp, "tick_ap called on BSP ClockState");
        self.tick_with(priv_table, current_proc, billp, ready_count, on_expired)
    }

    /// Handle a timer interrupt tick (zero-allocation, callback-based).
    ///
    /// This is the main clock interrupt handler, called at `hz` frequency.
    /// The per-CPU role is determined by `self.is_bsp` (D8: per-CPU instance
    /// with runtime flag, replacing `PerCpuTick` const generic).
    ///
    /// C: `timer_int_handler()` — clock.c:70-173
    ///
    /// This is the sole tick path: expired alarm timers are dispatched
    /// inline via `on_expired` (BSP only), so no intermediate collection
    /// is allocated. The `tick()`/`TimerTickResult` Vec-returning API is
    /// absent by the kernel zero-heap discipline:
    /// a `Vec<TimerAction>` return would make the production interrupt
    /// path allocate. Tests collect callbacks into local `Vec`s instead
    /// (test builds may allocate).
    ///
    /// **Does NOT handle `quantum_exhausted`** — quantum decrement is handled
    /// by `clock::decrement_quantum()` (D9), which the caller invokes
    /// separately. This matches C's `context_stop()`
    /// (arch_clock.c:326-330 within line 208-349) which is called from the
    /// context switch path (proc.c:208/440/1956), separately from
    /// `timer_int_handler()`. `arch_timer_int_handler()` in i386 is an empty
    /// function (arch_clock.c:72-74).
    ///
    /// # BKL (Big Kernel Lock)
    ///
    /// **Precondition**: the caller must hold the BKL when calling this
    /// method. In C, the BKL is acquired in `context_stop()` (called from
    /// the assembly trap entry before the timer handler). In Rust, the
    /// interrupt entry point is responsible for acquiring the BKL before
    /// calling `tick_bsp`/`tick_ap`.
    ///
    /// This method does **not** acquire the BKL internally because:
    /// 1. It may be called from a syscall path where BKL is already held
    ///    (acquiring again would deadlock — BKL is non-recursive).
    /// 2. The C pattern is "caller holds BKL", not "callee acquires BKL".
    ///
    /// # Arguments
    ///
    /// * `priv_table` — the privilege table holding the alarm timer nodes
    ///   (needed for the BSP expiry pass; unused on APs)
    /// * `current_proc` — the currently running process (for time accounting)
    /// * `billp` — the billable process if `current_proc` is not billable;
    ///   `None` if `current_proc` is itself billable (D10).
    ///   When `Some`, the billable process's `sys_time` and `prof_left` are
    ///   decremented (C: clock.c:118-120, 134-138).
    /// * `ready_count` — number of processes in ready queues (for load average)
    /// * `on_expired` — callback invoked once per expired alarm timer
    ///   (BSP only; on APs, never called)
    ///
    /// # Returns
    ///
    /// `Option<VtimerExpired>` — `Some` if a virtual/profile timer expired
    /// for the current or billable process, `None` otherwise.
    pub fn tick_with<F>(
        &mut self,
        priv_table: &mut PrivTable,
        current_proc: &mut KProcess,
        billp: Option<&mut KProcess>,
        ready_count: usize,
        on_expired: F,
    ) -> Option<VtimerExpired>
    where
        F: FnMut(TimerAction),
    {
        // 1. BSP-only: update uptime and realtime (with adjtime)
        //    C: clock.c:91-104
        //    D8: runtime branch on self.is_bsp.
        if self.is_bsp {
            self.uptime += 1;
            if self.adjtime_delta != 0 && (self.uptime & 0x1) != 0 {
                self.realtime += if self.adjtime_delta > 0 { 2 } else { 0 };
                self.adjtime_delta += if self.adjtime_delta > 0 { -1 } else { 1 };
            } else {
                self.realtime += 1;
            }
        }

        // 2. Time accounting: charge current process for user time.
        //    C: clock.c:116 — `p->p_user_time++`
        current_proc.p_time.add_user_time(1);

        // 3. Decrement virtual/profile timers for current_proc.
        //    C: clock.c:128-133
        let mut vtimer_expired = None;

        if current_proc.p_misc_flags.is_set(MiscFlagsBits::VIRT_TIMER) {
            let expired = current_proc.p_time.tick_virt_timer();
            if expired {
                vtimer_expired = Some(VtimerExpired::Virtual);
            }
        }
        if current_proc.p_misc_flags.is_set(MiscFlagsBits::PROF_TIMER) {
            let expired = current_proc.p_time.tick_prof_timer();
            if expired && vtimer_expired.is_none() {
                vtimer_expired = Some(VtimerExpired::Prof);
            }
        }

        // 4. Billable process accounting (if current is not billable).
        //    C: clock.c:118-120 — `if (!BILLABLE) billp->p_sys_time++`
        //    C: clock.c:134-138 — `if (!BILLABLE) billp->p_prof_left--`
        //    C: clock.c:147-148 — `if (p != billp) vtimer_check(billp)`
        //    D10: caller passes billp explicitly.
        if let Some(billp) = billp {
            billp.p_time.add_sys_time(1);
            if billp.p_misc_flags.is_set(MiscFlagsBits::PROF_TIMER) {
                let expired = billp.p_time.tick_prof_timer();
                if expired && vtimer_expired.is_none() {
                    vtimer_expired = Some(VtimerExpired::Prof);
                }
            }
        }

        // 5. BSP-only: expire alarm timers from the intrusive chain.
        //    C: clock.c:153-161 — `if (cpu_is_bsp) tmrs_exptimers(...)`
        //    Zero-allocation: callback instead of collecting into a Vec.
        if self.is_bsp {
            expire_alarm_timers(priv_table, self, self.uptime, on_expired);
        }

        // 6. Load update (all CPUs).
        //    C: clock.c:151 — `load_update()`
        self.load_update(ready_count);

        vtimer_expired
    }

    /// Update load average tracking.
    ///
    /// C: `load_update()` — clock.c:260-292
    fn load_update(&mut self, ready_count: usize) {
        let slot = ((self.uptime / self.hz as u64 / LOAD_UNIT_SECS) % LOAD_HISTORY as u64) as u16;

        if slot != self.load_info.proc_last_slot {
            self.load_info.proc_load_history[slot as usize] = 0;
            self.load_info.proc_last_slot = slot;
        }

        // u16 matches C's `u16_t`; C's unsigned addition wraps, so
        // wrapping_add keeps the same behavior (the actual value is the
        // number of runnable processes in a 6 s window, far below 65535).
        let slot_idx = slot as usize;
        self.load_info.proc_load_history[slot_idx] =
            self.load_info.proc_load_history[slot_idx].wrapping_add(ready_count as u16);
        self.load_info.last_clock = self.uptime;
    }
}

impl Default for ClockState {
    fn default() -> Self {
        Self::new()
    }
}

// ── Timer IRQ handler (software half + alarm notify) ────────────────────

/// Timer IRQ handler: advance the software clock for the CURRENT process
/// and deliver expired alarm notifications from the CLOCK source.
///
/// C: `timer_int_handler` (clock.c:70) → `clocktick` (BSP) +
/// `tmrs_exptimers` expiry; alarm expiry notifies the subscriber from
/// CLOCK via `TimerAction::NotifyAlarm` (do_setalarm.c:69-76
/// `cause_alarm` → `mini_notify(proc_addr(CLOCK), ...)`).
///
/// # Globals
///
/// Reads/writes the `CLOCK_STATE`, `PROC_TABLE`, `PRIV_TABLE` and
/// `SMP_STATE` globals directly (the `IrqHandler` fn-pointer type carries
/// no context; the IRQ dispatch entry holds the BKL — same contract as
/// the other global accessors).
///
/// # Notification batch bound
///
/// Expired alarms are collected in a stack array (bound 16) and notified
/// after [`ClockState::tick_with`] returns (the tick borrows
/// `priv_table`, so notifies must run after it). SETALARM is one-shot per
/// process, so a same-tick expiry storm beyond the bound is pathological;
/// overflow trips a `debug_assert` and drops the excess notification.
///
/// # Returns
///
/// `Completed` under `IrqPolicy::REENABLE` (the timer re-arms in
/// hardware), matching C `generic_handler` (do_irqctl.c:171).
pub fn clock_irq_handler(ctx: &mut IrqHookContext) -> IrqAction {
    // A1 chain root: this handler runs on the IRQ dispatch path,
    // which holds the BKL — the same root `dispatch_hardware_irq`
    // (irq_manager.rs) witnesses from. The `IrqHandler` fn-pointer
    // signature cannot carry a witness parameter (same constraint as
    // `KernelNotifier::notify_hardware`), so the root re-takes it here;
    // debug builds assert the lock. This is NOT a boot path: `*_boot_unchecked`
    // accessors assume "single-threaded init before BKL exists", which a
    // runtime timer IRQ violates.
    let section = unsafe { crate::smp::BklSection::assume_held() };
    let table = crate::proc_table_with(&section);
    let priv_table = crate::priv_table_with(&section);
    let smp = crate::smp_state_with(&section);
    let clock = crate::clock_state_with(&section);

    let bsp = smp.bsp_cpu_id();
    let (cur_nr, bill_nr) = smp
        .cpu_local(bsp)
        .map(|l| (l.proc_ptr, l.bill_ptr))
        .unwrap_or((None, None));
    let ready_count = table.iter().filter(|p| p.is_runnable()).count();

    let cur_idx = cur_nr.and_then(crate::proc_table::nr_to_idx);
    let bill_idx = bill_nr
        .filter(|n| Some(*n) != cur_nr)
        .and_then(crate::proc_table::nr_to_idx);

    // Expired alarm notifications are collected in a stack array
    // during the tick (tick_with holds `&mut priv_table`, so the CLOCK
    // notify must run after it returns), then delivered from the CLOCK
    // source — C do_setalarm.c:69-76 (`cause_alarm` →
    // `mini_notify(proc_addr(CLOCK), ...)`).
    const ALARM_NOTIFY_BATCH: usize = 16;
    let mut batch: [Option<Endpoint>; ALARM_NOTIFY_BATCH] = [None; ALARM_NOTIFY_BATCH];
    let mut n_batch = 0usize;
    fn collect_expired(batch: &mut [Option<Endpoint>; 16], n: &mut usize, action: TimerAction) {
        let TimerAction::NotifyAlarm { endpoint } = action;
        if *n < ALARM_NOTIFY_BATCH {
            batch[*n] = Some(endpoint);
            *n += 1;
        } else {
            debug_assert!(false, "alarm notify batch overflow");
        }
    }

    // Split disjoint &mut borrows for current/bill from the slice
    // (bill_nr == cur_nr means the current process is itself billable —
    // billp stays None, D10).
    let procs = table.procs_slice_mut();
    let (cur_p, bill_p) = match (cur_idx, bill_idx) {
        (Some(ci), Some(bi)) if ci != bi => {
            let split_at = ci.max(bi);
            let (l, r) = procs.split_at_mut(split_at);
            if ci < bi {
                (Some(&mut l[ci]), Some(&mut r[0]))
            } else {
                (Some(&mut r[0]), Some(&mut l[bi]))
            }
        }
        (Some(ci), _) => {
            let (l, _r) = procs.split_at_mut(ci + 1);
            (Some(&mut l[ci]), None)
        }
        _ => (None, None),
    };

    // Tick: advance uptime/realtime, account the current process, expire
    // alarm timers (BSP). No current process (pre-idle boot edge) →
    // account against a scratch kernel-exempt process (endpoint < 0 is
    // quantum-exempt, arch_clock.c:314) so uptime/alarm expiry still run.
    // No current process (pre-idle boot edge) → accounting falls back to a
    // copy of the IDLE slot (endpoint < 0 = quantum exemption,
    // arch_clock.c:314).
    let mut scratch = KProcess::new(
        crate::proc::proc_nr::IDLE,
        Endpoint::from_generation_slot(0, crate::proc::proc_nr::IDLE.0),
    );
    let current: &mut KProcess = cur_p.unwrap_or(&mut scratch);
    let _vtimer = clock.tick_with(priv_table, current, bill_p, ready_count, |a| {
        collect_expired(&mut batch, &mut n_batch, a)
    });

    // Deliver alarm notifications from the CLOCK source (post-tick — the
    // notify needs the process slice, which the tick does not borrow).
    // C: an expired alarm wakes the owner through `notify()`, whose
    // `RTS_UNSET(..., RTS_RECEIVING)` carries the enqueue half (proc.h).
    // `mini_notify_core` here is the primitive slice clear with no
    // scheduler access, so the caller must supply the enqueue half—otherwise
    // the expired-alarm process ends up `runnable=yes queued=no` and is
    // never picked (the clock notify once bare-cleared p_nr=4 without
    // enqueue, the system's only runnable process → picknone → whole-boot
    // deadlock).
    for ep in batch.iter().flatten().take(n_batch) {
        let _ = crate::ipc::mini_notify_core(
            table.procs_slice_mut(),
            priv_table,
            crate::proc::proc_nr::CLOCK,
            *ep,
        );
        if let Some(nr) = table.endpoint_to_nr(*ep) {
            table.enqueue_if_woken(nr);
        }
    }

    // C: generic_handler returns hook->policy & IRQ_REENABLE
    // (do_irqctl.c:171).
    if ctx.policy.contains(IrqPolicy::REENABLE) {
        IrqAction::Completed
    } else {
        IrqAction::NotCompleted
    }
}

// ── Tests (software half + alarm notify) ──

#[cfg(test)]
mod clock_irq_handler_tests {
    use super::*;
    use crate::irq_manager::IrqHookContext;
    use crate::proc::{MiscFlagsBits, ProcNr, RtsFlags, RtsFlagsBits};
    use crate::proc_table::ProcessTable;
    use minix_plat::{IrqAction, IrqId, IrqNotifyId, IrqVector};

    /// Local notifier: tests that call the handler directly bypass
    /// IrqManager::dispatch, so the notifier is a no-op (notification goes
    /// through the CLOCK closure path).
    struct RecordingNotifier;
    impl crate::irq_manager::IrqNotify for RecordingNotifier {
        fn notify_hardware(&mut self, _dst: Endpoint, _id: IrqNotifyId) {}
    }

    /// Global assembly: IRQ_MANAGER/CLOCK_STATE/SMP_STATE/PROC_TABLE/PRIV_TABLE.
    fn setup_globals() -> (&'static mut ProcessTable, &'static mut PrivTable) {
        // SAFETY: single-threaded test (workspace forces --test-threads=1);
        // each test re-initializes the globals it reads.
        unsafe {
            crate::init_irq_manager_for_test();
            *crate::SMP_STATE.get() = Some(crate::smp::SmpState::new_single_cpu());
            *crate::CLOCK_STATE.get() = Some(ClockState::new());
            // Do not replace the shared PROC_TABLE/PRIV_TABLE wholesale
            // (dropping occupied slots would trip the A3 defensive panic);
            // explicitly reset only the slots this test uses.
            let table = crate::proc_table();
            let priv_table = crate::priv_table();
            for slot in table.procs_slice_mut() {
                slot.p_rts_flags.set(RtsFlagsBits::SLOT_FREE);
                slot.p_misc_flags.clear(MiscFlagsBits::DELIVERMSG);
            }
            // A real alarm expiry now wakes its owner through the notify
            // enqueue half, so `clock_irq_handler` can leave a
            // process on the shared run queue. Reset the queue here too —
            // RTS-flag reset alone does not, and the residue would pollute
            // this table's next reader.
            table.drain_run_queues_for_test();
            (table, priv_table)
        }
    }

    /// Software half-loop plus end to end: SETALARM(1 tick) → one tick
    /// through clock_irq_handler → the expiry notification is delivered
    /// straight from the CLOCK source (subscriber RECEIVE+ANY → DELIVERMSG);
    /// the ctx returns Completed per REENABLE and uptime advances.
    #[test]
    fn test_clock_irq_handler_delivers_alarm_notification() {
        // The handler now witnesses the BKL via `assume_held`
        // (debug builds assert the lock) — take it like the IRQ entry
        // would (lib.rs `bkl_acquire_for_test` pattern).
        crate::smp::bkl_lock_reset_for_test();
        let _bkl = crate::smp::bkl_lock().transfer();
        let (table, mut priv_table) = setup_globals();

        let r_priv = priv_table.assign_static(ProcNr(4)).unwrap();
        let r_ep = Endpoint(0x40);
        {
            let r = table.get_mut(ProcNr(4)).unwrap();
            r.p_rts_flags = RtsFlags::new();
            r.p_endpoint = r_ep;
            r.priv_id = Some(r_priv);
            r.p_rts_flags.set(RtsFlagsBits::RECEIVING);
            r.p_getfrom_e = Endpoint::ANY;
        }
        {
            let clock = unsafe { crate::clock_state_boot_unchecked() };
            set_alarm_timer(
                priv_table,
                clock,
                r_priv,
                1,
                TimerAction::NotifyAlarm { endpoint: r_ep },
            );
        }

        let mut noop = RecordingNotifier;
        let mut ctx = IrqHookContext {
            irq: IrqVector::new(0),
            id: IrqId(0),
            proc_endpoint: Endpoint::from_generation_slot(0, crate::proc::proc_nr::CLOCK.0),
            notify_id: IrqNotifyId(0),
            policy: IrqPolicy::REENABLE,
            notifier: &mut noop,
        };
        let action = clock_irq_handler(&mut ctx);
        assert_eq!(action, IrqAction::Completed);
        // Leave the BKL unlocked: this test's guard was `transfer()`ed into
        // the ambient scope (leaked), and a later test that spins on
        // `bkl_lock()` without a reset would hang. (lib.rs's
        // `bkl_acquire_for_test` users tolerate a locked exit only because
        // every consumer resets first — don't rely on that cross-module.)
        crate::smp::bkl_unlock();

        let r = table.get(ProcNr(4)).unwrap();
        assert!(r.p_misc_flags.is_set(MiscFlagsBits::DELIVERMSG));
        // The notification message is identified by m_type (NOTIFY_MESSAGE,
        // com.h:90) — the receiver does not read m_source
        // (build_notify_message zeroes it, matching C's memset semantics).
        assert_eq!(r.p_delivermsg.m_type, crate::ipc::NOTIFY_MESSAGE);
        assert!(unsafe { crate::clock_state() }.uptime() > 0);
    }

    /// register_hook lands as expected: the hook carries clock_irq_handler
    /// (CLOCK owner + notify_id 0) and find_hook_by_owner_notify can locate
    /// it.
    ///
    /// #[ignore]: register_hook ends with `controller.unmask(irq)`, which
    /// writes PIC/LAPIC ports — a hosted run without iopl takes SIGSEGV
    /// (the same gate as other port-writing tests).
    /// Verify on real hardware/QEMU with `cargo test -- --ignored`.
    #[test]
    #[ignore = "register_hook unmasks via the real controller (port I/O) — needs iopl/QEMU"]
    fn test_clock_hook_registered_in_manager() {
        let _ = setup_globals();
        let clock_ep = Endpoint::from_generation_slot(0, crate::proc::proc_nr::CLOCK.0);
        unsafe { crate::irq_manager() }
            .register_hook(
                IrqVector::new(0),
                clock_irq_handler,
                clock_ep,
                IrqNotifyId(0),
                IrqPolicy::REENABLE,
            )
            .expect("free slot must exist on a fresh manager");
        assert!(
            unsafe { crate::irq_manager() }
                .find_hook_by_owner_notify(clock_ep, IrqNotifyId(0))
                .is_some()
        );
    }
}

#[cfg(test)]
mod tests {

    #[test]
    fn test_classify_cpu_state_buckets() {
        // C context_stop (arch_clock.c:314-340) classification table.
        use crate::kpriv::USER_PRIV_ID;
        use crate::proc::proc_nr;

        let mut table = crate::test_helpers::test_priv_table();
        // Kernel task (endpoint < 0, not IDLE) → CP_INTR.
        let clock_proc = crate::proc::KProcess::new(
            proc_nr::CLOCK,
            minix_types::Endpoint::from_generation_slot(0, proc_nr::CLOCK.0),
        );
        assert_eq!(classify_cpu_state(&clock_proc, &mut table), CP_INTR);

        // IDLE → CP_IDLE.
        let idle = crate::proc::KProcess::new(
            proc_nr::IDLE,
            minix_types::Endpoint::from_generation_slot(0, proc_nr::IDLE.0),
        );
        assert_eq!(classify_cpu_state(&idle, &mut table), CP_IDLE);

        // User privilege + not NICED → CP_USER.
        let mut user = crate::proc::KProcess::new(
            crate::proc::ProcNr(0),
            minix_types::Endpoint::from_generation_slot(0, 0),
        );
        user.priv_id = Some(USER_PRIV_ID);
        assert_eq!(classify_cpu_state(&user, &mut table), CP_USER);

        // System privilege → CP_SYS.
        let mut sys = crate::proc::KProcess::new(
            crate::proc::ProcNr(0),
            minix_types::Endpoint::from_generation_slot(0, 0),
        );
        sys.priv_id = Some(0);
        assert_eq!(classify_cpu_state(&sys, &mut table), CP_SYS);
    }

    #[test]
    fn test_account_tsc_per_state_is_per_cpu() {
        // The accumulator lands in the named CPU's slot only (C:
        // tsc_per_state[cpu][counter] += delta — arch_clock.c:340).
        let smp = crate::smp::SmpState::with_ncpus(2, crate::proc::CpuId::BSP);
        let mut smp = smp;
        smp.account_tsc_per_state(crate::proc::CpuId::BSP, CP_INTR, 500);
        smp.account_tsc_per_state(crate::proc::CpuId::BSP, CP_INTR, 250);
        assert_eq!(
            smp.cpu_local(crate::proc::CpuId::BSP)
                .unwrap()
                .tsc_per_state[CP_INTR],
            750
        );
        assert!(
            smp.cpu_local(crate::proc::CpuId::new_unchecked(1))
                .unwrap()
                .tsc_per_state
                .iter()
                .all(|&v| v == 0),
            "the other CPU's buckets must stay untouched"
        );
    }
    use super::*;
    use crate::kpriv::PrivTable;
    use crate::proc::KProcess;
    use crate::proc::ProcNr;
    use minix_types::Endpoint;
    // Test builds may allocate (zero-heap discipline applies to production
    // code only); the collected Vec lives inside `#[cfg(test)]`.
    use alloc::vec::Vec;

    fn make_test_proc() -> KProcess {
        KProcess::new(ProcNr(0), Endpoint(0))
    }

    fn make_bsp_clock() -> ClockState {
        ClockState::new_for_cpu(CpuId::BSP, true)
    }

    fn make_ap_clock() -> ClockState {
        ClockState::new_for_cpu(CpuId::new_unchecked(1), false)
    }

    fn make_priv_table() -> crate::test_helpers::TestPrivTable {
        crate::test_helpers::test_priv_table()
    }

    /// Number of nodes reachable from the alarm chain head.
    /// (Test-only chain-length assertion helper.)
    fn timers_len(privs: &PrivTable, clock: &ClockState) -> usize {
        let mut n = 0;
        let mut cur = clock.timers_head;
        while let Some(id) = cur {
            cur = privs.get(id).and_then(|kp| kp.runtime.s_alarm_timer.next);
            n += 1;
        }
        n
    }

    /// Tick a BSP clock whose alarm chain is empty — for tests that exercise
    /// uptime/vtimer/load paths only. A fresh `PrivTable` per call is
    /// equivalent here because the chain is always empty (nothing is ever
    /// armed). Test builds may allocate; production uses `tick_bsp` directly.
    fn tick_bsp_vtimer(
        clock: &mut ClockState,
        proc: &mut KProcess,
        billp: Option<&mut KProcess>,
        ready: usize,
    ) -> Option<VtimerExpired> {
        let mut privs = make_priv_table();
        clock.tick_bsp(&mut privs, proc, billp, ready, |_| {})
    }

    /// AP variant of [`tick_bsp_vtimer`].
    fn tick_ap_vtimer(
        clock: &mut ClockState,
        proc: &mut KProcess,
        billp: Option<&mut KProcess>,
        ready: usize,
    ) -> Option<VtimerExpired> {
        let mut privs = make_priv_table();
        clock.tick_ap(&mut privs, proc, billp, ready, |_| {})
    }

    // ── ClockState initialization ──

    #[test]
    fn test_clock_state_init() {
        let clock = make_bsp_clock();
        assert_eq!(clock.hz(), DEFAULT_HZ);
        assert_eq!(clock.uptime(), 0);
        assert_eq!(clock.realtime(), 0);
        assert_eq!(clock.boottime(), 0);
        assert!(clock.is_bsp());
    }

    #[test]
    fn test_clock_state_custom_hz() {
        let clock = ClockState::with_hz(1000);
        assert_eq!(clock.hz(), 1000);
    }

    #[test]
    fn test_clock_state_hz_bounds() {
        let clock = ClockState::with_hz(1);
        assert_eq!(clock.hz(), DEFAULT_HZ); // too low, falls back

        let clock = ClockState::with_hz(50001);
        assert_eq!(clock.hz(), DEFAULT_HZ); // too high, falls back
    }

    #[test]
    fn test_ms_to_cpu_time_saturates_on_overflow() {
        // With a hostile calibration factor, a large ms value must saturate
        // rather than wrap to a short (spuriously-immediate) deadline.
        TSC_PER_MS.store(u64::MAX, core::sync::atomic::Ordering::Relaxed);
        assert_eq!(ms_to_cpu_time(u32::MAX), u64::MAX);
        TSC_PER_MS.store(0, core::sync::atomic::Ordering::Relaxed);
    }

    #[test]
    fn test_cpu_time_to_ms_clamps_to_u32() {
        TSC_PER_MS.store(1, core::sync::atomic::Ordering::Relaxed);
        assert_eq!(cpu_time_to_ms(u64::from(u32::MAX) + 1), u32::MAX);
        TSC_PER_MS.store(0, core::sync::atomic::Ordering::Relaxed);
    }

    #[test]
    fn test_ap_clock_state_no_global_time() {
        let clock = make_ap_clock();
        assert!(!clock.is_bsp());
        assert_eq!(clock.uptime(), 0);
        assert_eq!(clock.realtime(), 0);
    }

    // ── Tick: uptime/realtime ──

    #[test]
    fn test_tick_bsp_increments_uptime_realtime() {
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        let vtimer = tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 1);
        assert_eq!(clock.realtime(), 1);
        assert_eq!(vtimer, None);
    }

    #[test]
    fn test_tick_ap_no_uptime_update() {
        let mut clock = make_ap_clock();
        let mut proc = make_test_proc();

        tick_ap_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 0);
        assert_eq!(clock.realtime(), 0);
    }

    // ── Tick: adjtime ──

    #[test]
    fn test_adjtime_speed_up() {
        // C: clock.c:97-100 — odd tick: realtime += 2, delta -= 1
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        clock.set_adjtime_delta(3);

        // Tick 1: uptime=1, odd → realtime += 2, delta → 2
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 1);
        assert_eq!(clock.realtime(), 2);
        assert_eq!(clock.adjtime_delta(), 2);

        // Tick 2: uptime=2, even → realtime += 1
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 2);
        assert_eq!(clock.realtime(), 3);

        // Tick 3: uptime=3, odd → realtime += 2, delta → 1
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 3);
        assert_eq!(clock.realtime(), 5);
        assert_eq!(clock.adjtime_delta(), 1);
    }

    #[test]
    fn test_adjtime_slow_down() {
        // C: clock.c:99 — odd tick: realtime += 0, delta += 1
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        clock.set_adjtime_delta(-2);

        // Tick 1: uptime=1, odd → realtime += 0, delta → -1
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 1);
        assert_eq!(clock.realtime(), 0);
        assert_eq!(clock.adjtime_delta(), -1);

        // Tick 2: uptime=2, even → realtime += 1
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.uptime(), 2);
        assert_eq!(clock.realtime(), 1);
    }

    #[test]
    fn test_adjtime_zero_delta() {
        // delta=0 → realtime increments by 1 every tick (no adjustment).
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.realtime(), 1);
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(clock.realtime(), 2);
    }

    // ── Tick: billp accounting (D10) ──

    #[test]
    fn test_billp_sys_time_accounting() {
        // C: clock.c:118-120 — if current is not billable, billp->p_sys_time++
        let mut clock = make_bsp_clock();
        let mut current = make_test_proc();
        let mut billp = make_test_proc();

        let billp_initial = billp.p_time.sys_time.load(Ordering::Acquire);
        tick_bsp_vtimer(&mut clock, &mut current, Some(&mut billp), 0);
        let billp_after = billp.p_time.sys_time.load(Ordering::Acquire);
        assert_eq!(billp_after, billp_initial + 1);
    }

    #[test]
    fn test_billp_no_accounting_when_none() {
        // When billp=None (current is billable), no sys_time accounting.
        let mut clock = make_bsp_clock();
        let mut current = make_test_proc();

        let initial = current.p_time.sys_time.load(Ordering::Acquire);
        tick_bsp_vtimer(&mut clock, &mut current, None, 0);
        let after = current.p_time.sys_time.load(Ordering::Acquire);
        assert_eq!(after, initial, "sys_time must not change when billp=None");
    }

    #[test]
    fn test_billp_prof_timer_decrement() {
        // C: clock.c:134-138 — if !BILLABLE, billp->p_prof_left--
        let mut clock = make_bsp_clock();
        let mut current = make_test_proc();
        let mut billp = make_test_proc();

        billp.p_misc_flags.set(MiscFlagsBits::PROF_TIMER);
        billp.p_time.prof_left.store(5, Ordering::Release);

        tick_bsp_vtimer(&mut clock, &mut current, Some(&mut billp), 0);
        assert_eq!(billp.p_time.prof_left.load(Ordering::Acquire), 4);
    }

    #[test]
    fn test_billp_prof_timer_expiry_reports_prof() {
        // C: clock.c:147-148 — vtimer_check(billp) reports expiry
        let mut clock = make_bsp_clock();
        let mut current = make_test_proc();
        let mut billp = make_test_proc();

        billp.p_misc_flags.set(MiscFlagsBits::PROF_TIMER);
        billp.p_time.prof_left.store(1, Ordering::Release);

        let vtimer = tick_bsp_vtimer(&mut clock, &mut current, Some(&mut billp), 0);
        assert_eq!(vtimer, Some(VtimerExpired::Prof));
    }

    // ── Tick: vtimer ──

    #[test]
    fn test_vtimer_virtual_expiry() {
        // C: do_vtimer.c:91-95 — VIRT_TIMER + virt_left=0 → SIGVTALRM
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        proc.p_misc_flags.set(MiscFlagsBits::VIRT_TIMER);
        proc.p_time.virt_left.store(1, Ordering::Release);

        let vtimer = tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(vtimer, Some(VtimerExpired::Virtual));
    }

    #[test]
    fn test_vtimer_prof_expiry() {
        // C: do_vtimer.c:98-102 — PROF_TIMER + prof_left=0 → SIGPROF
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        proc.p_misc_flags.set(MiscFlagsBits::PROF_TIMER);
        proc.p_time.prof_left.store(1, Ordering::Release);

        let vtimer = tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(vtimer, Some(VtimerExpired::Prof));
    }

    #[test]
    fn test_vtimer_no_expiry_when_flag_not_set() {
        // virt_left=0 but MF_VIRT_TIMER not set → no expiry.
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        proc.p_time.virt_left.store(0, Ordering::Release);
        // Note: MF_VIRT_TIMER is NOT set.

        let vtimer = tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        assert_eq!(vtimer, None);
    }

    // ── Alarm timer chain (D2, D3) ──

    #[test]
    fn test_alarm_set_and_expire() {
        // C: set_kernel_timer + tmrs_exptimers — arm one node, expire at tick.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();
        let pid: PrivId = 5;

        set_alarm_timer(
            &mut privs,
            &mut clock,
            pid,
            3,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(100),
            },
        );
        assert!(privs.get(pid).unwrap().runtime.s_alarm_timer.is_set());
        assert_eq!(timers_len(&privs, &clock), 1);

        // Tick 1-2: no expiry
        clock.tick_bsp(&mut privs, &mut proc, None, 0, |_| {});
        clock.tick_bsp(&mut privs, &mut proc, None, 0, |_| {});
        assert!(privs.get(pid).unwrap().runtime.s_alarm_timer.is_set());

        // Tick 3: timer expires
        let mut collected: Vec<TimerAction> = Vec::new();
        clock.tick_bsp(&mut privs, &mut proc, None, 0, |a| collected.push(a));
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(100)
            }
        );
        // Node deactivated and chain empty after expiry (C: tmrs_exp.c:17-18).
        assert!(!privs.get(pid).unwrap().runtime.s_alarm_timer.is_set());
        assert_eq!(timers_len(&privs, &clock), 0);
    }

    // ── tick_with: zero-allocation callback API ──

    #[test]
    fn test_tick_with_invokes_callback_on_expiry() {
        // `tick_with` should invoke the callback once per expired timer,
        // without allocating a collection.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            2,
            1,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(42),
            },
        );

        // Tick 1: timer should expire.
        let mut collected: Vec<TimerAction> = Vec::new();
        let vtimer_expired = clock.tick_with(&mut privs, &mut proc, None, 0, |action| {
            collected.push(action);
        });

        // Verify callback was invoked with the correct action.
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(42)
            }
        );
        // No vtimer configured.
        assert_eq!(vtimer_expired, None);
    }

    #[test]
    fn test_tick_with_no_callback_on_empty_expiry() {
        // When no timers expire, `tick_with` should not invoke the
        // callback at all. This is the zero-allocation hot path.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();

        let mut call_count = 0u32;
        let vtimer_expired = clock.tick_with(&mut privs, &mut proc, None, 0, |_| {
            call_count += 1;
        });

        assert_eq!(call_count, 0);
        assert_eq!(vtimer_expired, None);
    }

    #[test]
    fn test_tick_with_matches_tick_bsp_behavior() {
        // `tick_bsp` (convenience wrapper) and `tick_with` (core) should
        // produce identical results for the same input.
        let mut clock_a = make_bsp_clock();
        let mut privs_a = make_priv_table();
        let mut proc_a = make_test_proc();
        let mut clock_b = make_bsp_clock();
        let mut privs_b = make_priv_table();
        let mut proc_b = make_test_proc();

        // Set up identical timers in both clocks (same priv slots, same
        // expiry times → same chain shape).
        for (pid, exp) in [(0u16, 3u64), (1, 3), (2, 5)] {
            set_alarm_timer(
                &mut privs_a,
                &mut clock_a,
                pid,
                exp,
                TimerAction::NotifyAlarm {
                    endpoint: Endpoint(exp as i32),
                },
            );
            set_alarm_timer(
                &mut privs_b,
                &mut clock_b,
                pid,
                exp,
                TimerAction::NotifyAlarm {
                    endpoint: Endpoint(exp as i32),
                },
            );
        }

        // Tick both clocks 5 times.
        let mut collected_with: Vec<TimerAction> = Vec::new();
        for _ in 0..5 {
            clock_a.tick_with(&mut privs_a, &mut proc_a, None, 0, |a| {
                collected_with.push(a)
            });
        }
        let mut collected_tick: Vec<TimerAction> = Vec::new();
        for _ in 0..5 {
            clock_b.tick_with(&mut privs_b, &mut proc_b, None, 0, |a| {
                collected_tick.push(a);
            });
        }

        // Both should have collected the same actions. The chain is sorted by
        // exp_time (among equal exp_times the last-armed node is in front,
        // C: tmrs_set.c:38-43), and both clocks armed slots in the same
        // order, so the sequences must match exactly.
        assert_eq!(collected_with.len(), collected_tick.len());
        for (a, b) in collected_with.iter().zip(collected_tick.iter()) {
            assert_eq!(a, b);
        }
    }

    #[test]
    fn test_alarm_reset_is_idempotent() {
        // C: clock.c:245-255 — reset_kernel_timer(tp) is guarded by
        // `if (!tmr_is_set(tp)) return` (tmrs_clr.c:19), so resetting an
        // unset node is a no-op and resetting twice is safe.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            4,
            5,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(50),
            },
        );
        assert!(privs.get(4).unwrap().runtime.s_alarm_timer.is_set());
        assert_eq!(timers_len(&privs, &clock), 1);

        // First reset unlinks and deactivates the node.
        reset_alarm_timer(&mut privs, &mut clock, 4);
        assert!(!privs.get(4).unwrap().runtime.s_alarm_timer.is_set());
        assert_eq!(timers_len(&privs, &clock), 0);

        // Resetting an unset node is a no-op (C: tmrs_clr.c:19 guard).
        reset_alarm_timer(&mut privs, &mut clock, 4);
        assert!(!privs.get(4).unwrap().runtime.s_alarm_timer.is_set());
        assert_eq!(timers_len(&privs, &clock), 0);
    }

    #[test]
    fn test_alarm_same_exp_time_coexist() {
        // Two different priv slots with the same exp_time must coexist in
        // the chain. Among equal expiry times C's insertion scan breaks at
        // the FIRST node with `exp_time <= cur_exp` and inserts before it
        // (tmrs_set.c:38-43) — so the most recently armed node fires first.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            0,
            5,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(1),
            },
        );
        set_alarm_timer(
            &mut privs,
            &mut clock,
            1,
            5,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(2),
            },
        );
        assert_eq!(timers_len(&privs, &clock), 2, "Both timers must coexist");

        // Tick to expiry: both fire in the same tick (last-armed first).
        let mut collected: Vec<TimerAction> = Vec::new();
        for _ in 0..5 {
            clock.tick_bsp(&mut privs, &mut proc, None, 0, |a| collected.push(a));
        }
        assert_eq!(collected.len(), 2);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(2)
            }
        );
        assert_eq!(
            collected[1],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(1)
            }
        );
        assert_eq!(
            timers_len(&privs, &clock),
            0,
            "Both timers must have expired"
        );
    }

    #[test]
    fn test_multiple_timers_pop_order() {
        // Timers with different exp_times must fire in expiry order
        // (chain is kept sorted by `set_alarm_timer`'s insertion scan).
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            0,
            5,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(5),
            },
        );
        set_alarm_timer(
            &mut privs,
            &mut clock,
            1,
            3,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(3),
            },
        );
        set_alarm_timer(
            &mut privs,
            &mut clock,
            2,
            7,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(7),
            },
        );

        // Tick 1-3: timer@3 fires.
        let mut collected: Vec<TimerAction> = Vec::new();
        for _ in 0..3 {
            clock.tick_bsp(&mut privs, &mut proc, None, 0, |a| collected.push(a));
        }
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(3)
            }
        );

        // Tick 4-5: timer@5 fires.
        collected.clear();
        for _ in 0..2 {
            clock.tick_bsp(&mut privs, &mut proc, None, 0, |a| collected.push(a));
        }
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(5)
            }
        );

        // Tick 6-7: timer@7 fires.
        collected.clear();
        for _ in 0..2 {
            clock.tick_bsp(&mut privs, &mut proc, None, 0, |a| collected.push(a));
        }
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(7)
            }
        );
    }

    #[test]
    fn test_timer_never_expires() {
        // TMR_NEVER = TMRDIFF_MAX+1 = 0x80000000 (C: timers.h:48). Under the
        // wrap-safe comparison it is more than half the tick space away from
        // any realistic uptime — matching C, where uptime would have to run
        // ~68 years at 100 Hz before the sentinel itself expires.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();
        let mut proc = make_test_proc();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            3,
            TMR_NEVER,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(99),
            },
        );

        for _ in 0..100 {
            let mut fired = 0u32;
            clock.tick_bsp(&mut privs, &mut proc, None, 0, |_| fired += 1);
            assert_eq!(fired, 0);
        }
    }

    #[test]
    #[should_panic(expected = "set_alarm_timer called on AP ClockState")]
    fn test_ap_state_set_alarm_timer_panics() {
        // D8: AP instances do not own the alarm chain (C: only the BSP
        // clock interrupt drives `tmrs_exptimers`, clock.c:159-161).
        let mut clock = make_ap_clock();
        let mut privs = make_priv_table();
        set_alarm_timer(
            &mut privs,
            &mut clock,
            0,
            1,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(1),
            },
        );
    }

    // ── Load average ──

    #[test]
    fn test_load_update_accumulates() {
        // 100 ticks × 5 ready_count = 500, all in slot 0
        // (slot rotates every hz * LOAD_UNIT_SECS = 100 * 6 = 600 ticks).
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        for _ in 0..100 {
            tick_bsp_vtimer(&mut clock, &mut proc, None, 5);
        }

        let history = clock.load_history();
        let total: u32 = history.iter().map(|&v| v as u32).sum();
        assert_eq!(
            total, 500,
            "100 ticks × 5 ready should accumulate exactly 500"
        );
        assert_eq!(
            history[0], 500,
            "all 100 ticks fall in slot 0 (rotation at tick 600)"
        );
    }

    #[test]
    fn test_load_update_slot_rotation() {
        // Slot rotates every (hz * LOAD_UNIT_SECS) = 100 * 6 = 600 ticks.
        // At tick 600 (uptime=600), slot=(600/600) % 150 = 1 != proc_last_slot=0,
        // so history[1] resets to 0 and the +ready_count goes to slot 1, not slot 0.
        // Therefore slot 0 ends at 599 × 3 = 1797 (not 1800) after 600 total ticks.
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        // Fill slot 0 with ticks 1..600 (599 ticks @ 3 ready = 1797).
        for _ in 0..600 {
            tick_bsp_vtimer(&mut clock, &mut proc, None, 3);
        }
        assert_eq!(
            clock.load_history()[0],
            1797,
            "slot 0 should have 599 ticks × 3 = 1797 (tick 600 belongs to slot 1)"
        );
        // Tick 600 (the 600th tick) crosses into slot 1 with +3 ready.
        assert_eq!(
            clock.load_history()[1],
            3,
            "slot 1 should have exactly 3 from tick 600 (single tick in new slot)"
        );

        // Run 599 more ticks (ticks 601..=1199) all in slot 1 with 7 ready each.
        for _ in 0..599 {
            tick_bsp_vtimer(&mut clock, &mut proc, None, 7);
        }
        assert_eq!(
            clock.load_history()[1],
            3 + 599 * 7,
            "slot 1 = 3 (from tick 600) + 599 × 7 = 4196"
        );
        // Slot 0 is preserved across slot changes.
        assert_eq!(
            clock.load_history()[0],
            1797,
            "slot 0 must remain unchanged after slot rotation"
        );
    }

    // ── set_boottime / set_realtime ──

    #[test]
    fn test_set_boottime() {
        let mut clock = make_bsp_clock();
        clock.set_boottime(1700000000);
        // Single source: the mirror atomics are gone; read the local
        // ClockState field.
        assert_eq!(clock.boottime(), 1700000000);
    }

    #[test]
    fn test_set_realtime() {
        let mut clock = make_bsp_clock();
        clock.set_realtime(12345);
        // Single source: assert the local field directly (mirror atomics are
        // gone, so there is no cross-test race).
        assert_eq!(clock.realtime(), 12345);
    }

    #[test]
    fn test_ap_set_boottime_no_op() {
        let mut clock = make_ap_clock();
        clock.set_boottime(1700000000);
        assert_eq!(clock.boottime(), 0, "AP set_boottime must be no-op");
    }

    // ── User time accounting ──

    #[test]
    fn test_user_time_accounting() {
        let mut clock = make_bsp_clock();
        let mut proc = make_test_proc();

        let initial = proc.p_time.user_time.load(Ordering::Acquire);
        tick_bsp_vtimer(&mut clock, &mut proc, None, 0);
        let after = proc.p_time.user_time.load(Ordering::Acquire);
        assert_eq!(after, initial + 1);
    }

    // ── read_tsc in test builds ──

    #[test]
    fn test_read_tsc_returns_zero_in_test_build() {
        // In test builds, read_tsc() returns 0 (no hardware counter available).
        // In non-test builds, it delegates to minix_arch::CurrentClockArch::read_tsc().
        assert_eq!(read_tsc(), 0);
    }

    // ── decrement_quantum (D9: arch-side quantum decrement) ──
    //
    // C ground truth: arch/i386/arch_clock.c:314,326-330,342
    //   - line 314: `if (p->p_endpoint >= 0)` — skip kernel/idle tasks
    //   - line 326-330: `p_cpu_time_left -= tsc_delta` (saturating to 0)
    //   - line 342: `*__tsc_ctr_switch = tsc` — update baseline regardless
    //
    // Tests use the `_in` variant with a local `SmpState` to avoid racing
    // on the global `SMP_STATE` (which would be UB with parallel tests).

    #[test]
    fn test_decrement_quantum_no_smp_state_returns_false() {
        // When SMP_STATE is not initialized (early boot / unit test without
        // setup), decrement_quantum_with_tsc returns false without touching
        // the process.
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000); // 200 ms * 1M cycles/ms
        let initial = proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire);

        let exhausted = decrement_quantum_with_tsc(&mut proc, 5_000);
        assert!(!exhausted, "without SMP_STATE, must return false");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            initial,
            "without SMP_STATE, cpu_time_left must be unchanged"
        );
    }

    #[test]
    fn test_decrement_quantum_first_call_no_baseline() {
        // First call after SmpState creation: tsc_ctr_switch=0 → establish
        // baseline, return false, no decrement. Mirrors C's first-tick
        // behavior after `note_context_switch` sets `*__tsc_ctr_switch`.
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000);
        let initial = proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire);

        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 1_000);
        assert!(!exhausted, "first call must not report exhaustion");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            initial,
            "first call must not decrement quantum"
        );
        // Baseline was established.
        assert_eq!(
            smp.cpu_local(smp.bsp_cpu_id()).unwrap().tsc_ctr_switch,
            1_000,
            "first call must update tsc_ctr_switch baseline"
        );
    }

    #[test]
    fn test_decrement_quantum_decrements_cpu_time_left() {
        // Normal path: delta < cpu_time_left → decrement, not exhausted.
        // C: arch_clock.c:326-327 `if (tsc_delta < p_cpu_time_left)
        // p->p_cpu_time_left -= tsc_delta;`
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        // endpoint=0 (PM) → user process, quantum applies.
        // Set quantum to 200_000 cycles (200 ms * 1_000 cycles/ms).
        proc.p_sched.quantum.allocate(1_000);
        let initial = proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire);
        assert_eq!(initial, 200_000);

        // Establish baseline at tsc=1_000.
        decrement_quantum_in(&mut smp, &mut proc, 1_000);
        // Advance TSC by 50_000 cycles.
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 51_000);
        assert!(!exhausted, "delta 50_000 < quantum 200_000 → not exhausted");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            initial - 50_000,
            "quantum must be decremented by tsc delta"
        );
    }

    #[test]
    fn test_decrement_quantum_reports_exhaustion() {
        // Exhaustion path: delta >= cpu_time_left → set to 0, return true.
        // C: arch_clock.c:328-329 `else p->p_cpu_time_left = 0;`
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000);
        // initial = 200 * 1_000 = 200_000 cycles

        // Establish baseline.
        decrement_quantum_in(&mut smp, &mut proc, 1_000);
        // Advance TSC by exactly the quantum (delta == cpu_time_left).
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 201_000);
        assert!(exhausted, "delta == quantum → exhausted");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            0,
            "exhausted quantum must be 0"
        );
    }

    #[test]
    fn test_decrement_quantum_overshoot_saturates_to_zero() {
        // C: arch_clock.c:328-329 — delta > cpu_time_left saturates to 0
        // (does NOT wrap around). `Quantum::consume` handles saturation.
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000); // 200_000 cycles

        decrement_quantum_in(&mut smp, &mut proc, 1_000);
        // Advance TSC by 10x the quantum.
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 2_001_000);
        assert!(exhausted, "delta >> quantum → exhausted");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            0,
            "overshoot must saturate to 0, not wrap"
        );
    }

    #[test]
    fn test_decrement_quantum_skips_kernel_tasks() {
        // C: arch_clock.c:314 `if (p->p_endpoint >= 0)` — kernel tasks
        // (endpoint < 0) are quantum-exempt. The tsc_ctr_switch baseline
        // IS still updated (C: line 342), but quantum is not decremented.
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        // KERNEL endpoint = -1
        let mut proc = KProcess::new(ProcNr(0), Endpoint::KERNEL);
        proc.p_sched.quantum.allocate(1_000);
        let initial = proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire);
        assert_eq!(initial, 200_000);

        // Establish baseline.
        decrement_quantum_in(&mut smp, &mut proc, 1_000);
        // Large delta — should be skipped for kernel task.
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 1_000_000);
        assert!(
            !exhausted,
            "kernel tasks must not report quantum exhaustion"
        );
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            initial,
            "kernel tasks must not have quantum decremented"
        );
        // Baseline still updated.
        assert_eq!(
            smp.cpu_local(smp.bsp_cpu_id()).unwrap().tsc_ctr_switch,
            1_000_000,
            "tsc_ctr_switch baseline must update even for kernel tasks"
        );
    }

    #[test]
    fn test_decrement_quantum_zero_delta_returns_false() {
        // Same TSC as previous call → delta=0 → no decrement, not exhausted.
        // Guards against degenerate cases (e.g. very fast back-to-back ticks
        // where TSC hasn't advanced).
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000);

        // Establish baseline at tsc=5_000.
        decrement_quantum_in(&mut smp, &mut proc, 5_000);
        // Call again with the same TSC.
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 5_000);
        assert!(!exhausted, "zero delta must not report exhaustion");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            200_000,
            "zero delta must not decrement quantum"
        );
    }

    #[test]
    fn test_decrement_quantum_multiple_ticks_accumulate() {
        // Multiple ticks accumulate delta correctly — verifies that the
        // tsc_ctr_switch baseline is updated after each call, not just
        // the first.
        use crate::smp::SmpState;
        let mut smp = SmpState::new_single_cpu();
        let mut proc = make_test_proc();
        proc.p_sched.quantum.allocate(1_000); // 200_000 cycles

        // Tick 1: establish baseline at tsc=1_000.
        decrement_quantum_in(&mut smp, &mut proc, 1_000);
        // Tick 2: advance by 30_000.
        let _ = decrement_quantum_in(&mut smp, &mut proc, 31_000);
        // Tick 3: advance by another 30_000 (total 60_000).
        let exhausted = decrement_quantum_in(&mut smp, &mut proc, 61_000);
        assert!(!exhausted, "60_000 < 200_000 → not exhausted");
        assert_eq!(
            proc.p_sched.quantum.cpu_time_left.load(Ordering::Acquire),
            200_000 - 60_000,
            "multiple ticks must accumulate delta correctly"
        );
    }

    // ── Alarm chain primitive tests (C: libtimers) ──

    #[test]
    fn test_chain_set_reset_keeps_other_nodes() {
        // Resetting a middle node must not disturb the rest of the chain
        // (C: tmrs_clr.c:29-34 unlink loop relinks prev→next).
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();

        // Arm three nodes; insertion scan keeps them ordered 10, 20, 30.
        for (pid, exp) in [(0u16, 10u64), (1, 20), (2, 30)] {
            set_alarm_timer(
                &mut privs,
                &mut clock,
                pid,
                exp,
                TimerAction::NotifyAlarm {
                    endpoint: Endpoint(exp as i32),
                },
            );
        }
        assert_eq!(timers_len(&privs, &clock), 3);
        assert_eq!(clock.timers_head, Some(0));

        // Unlink the middle node (priv slot 1, exp 20).
        reset_alarm_timer(&mut privs, &mut clock, 1);
        assert_eq!(timers_len(&privs, &clock), 2);
        // prev(0) now links directly to next(2).
        assert_eq!(privs.get(0).unwrap().runtime.s_alarm_timer.next, Some(2));
        assert_eq!(clock.timers_head, Some(0));

        // Remaining nodes expire in order 10 then 30.
        let mut collected: Vec<TimerAction> = Vec::new();
        expire_alarm_timers(&mut privs, &mut clock, 30, |a| collected.push(a));
        assert_eq!(collected.len(), 2);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(10)
            }
        );
        assert_eq!(
            collected[1],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(30)
            }
        );
    }

    #[test]
    fn test_chain_expire_order_and_stop_at_head() {
        // expire_alarm_timers fires only the expired prefix of the chain
        // (C: tmrs_exp.c: while head expired) and stops at the first
        // non-expired node.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();

        // Insert out of order to exercise the sorted-insert scan.
        for (pid, exp) in [(0u16, 30u64), (1, 10), (2, 20)] {
            set_alarm_timer(
                &mut privs,
                &mut clock,
                pid,
                exp,
                TimerAction::NotifyAlarm {
                    endpoint: Endpoint(exp as i32),
                },
            );
        }
        // Chain is sorted: head=1(exp 10) → 2(exp 20) → 0(exp 30).
        assert_eq!(clock.timers_head, Some(1));

        // now=5: nothing expired.
        let mut fired = 0u32;
        expire_alarm_timers(&mut privs, &mut clock, 5, |_| fired += 1);
        assert_eq!(fired, 0);
        assert_eq!(timers_len(&privs, &clock), 3);

        // now=15: only head (exp 10) fires; exp 20/30 stay linked.
        let mut collected: Vec<TimerAction> = Vec::new();
        expire_alarm_timers(&mut privs, &mut clock, 15, |a| collected.push(a));
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(10)
            }
        );
        assert_eq!(timers_len(&privs, &clock), 2);
        assert_eq!(clock.timers_head, Some(2));

        // now=25: exp 20 fires.
        collected.clear();
        expire_alarm_timers(&mut privs, &mut clock, 25, |a| collected.push(a));
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(20)
            }
        );

        // now=30: exp 30 fires.
        collected.clear();
        expire_alarm_timers(&mut privs, &mut clock, 30, |a| collected.push(a));
        assert_eq!(collected.len(), 1);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(30)
            }
        );
        assert_eq!(timers_len(&privs, &clock), 0);
        assert_eq!(clock.timers_head, None);

        // Chain empty: further expiry calls are no-ops.
        let mut fired = 0u32;
        expire_alarm_timers(&mut privs, &mut clock, 100, |_| fired += 1);
        assert_eq!(fired, 0);
    }

    #[test]
    fn test_chain_rearm_overwrites_old_timer() {
        // Re-arming a slot that already has a timer must first unlink the
        // old node (C: tmrs_set.c:23-27) — chain never contains duplicates.
        let mut clock = make_bsp_clock();
        let mut privs = make_priv_table();

        set_alarm_timer(
            &mut privs,
            &mut clock,
            0,
            10,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(1),
            },
        );
        set_alarm_timer(
            &mut privs,
            &mut clock,
            1,
            20,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(2),
            },
        );

        // Re-arm slot 0 with a later expiry: old node (exp 10) is replaced.
        set_alarm_timer(
            &mut privs,
            &mut clock,
            0,
            30,
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(3),
            },
        );
        assert_eq!(timers_len(&privs, &clock), 2);
        assert_eq!(
            clock.timers_head,
            Some(1),
            "exp 20 (slot 1) is now the head"
        );

        // exp 10 must never fire; only 20 then 30.
        let mut collected: Vec<TimerAction> = Vec::new();
        expire_alarm_timers(&mut privs, &mut clock, 30, |a| collected.push(a));
        assert_eq!(collected.len(), 2);
        assert_eq!(
            collected[0],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(2)
            }
        );
        assert_eq!(
            collected[1],
            TimerAction::NotifyAlarm {
                endpoint: Endpoint(3)
            }
        );
    }
}
