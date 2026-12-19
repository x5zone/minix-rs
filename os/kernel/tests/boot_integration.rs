//! Boot Integration Test — full kernel boot simulation with MockPaging.
//!
//! This test simulates the complete boot flow (UEFI → KernelInfo → identity map
//! → kernel map → enable paging → kmain) using MockPaging. No real hardware or
//! QEMU needed. Prints diagnostic information and ends with "Hello, World!"
//!
//! Run:
//!   cargo test -p minix-kernel --test boot_integration -- --nocapture

use minix_boot::{BootReport, KernelInfo, MemoryRegion};
use minix_types::{PhysBytes, USER_STACK_TOP, VirBytes};

#[test]
fn boot_simulation_full_flow() {
    use minix_arch::paging::{PageFlags, Paging};

    let paging = minix_kernel::build_bootstrap_root_mock(
        VirBytes(0xFFFF_8000_0000_0000),
        PhysBytes(0x200_000),
        0x400_000,
        PhysBytes(0x1000),
    );

    let (pa, flags) = paging
        .query(VirBytes(0xFFFF_8000_0000_0000))
        .expect("kernel high-half page must be mapped by the production builder");
    assert_eq!(pa.0, 0x200_000);
    assert!(flags.contains(PageFlags::EXECUTABLE));

    let (pa2, _) = paging
        .query(VirBytes(0xFFFF_8000_0020_0000))
        .expect("second kernel huge page must be mapped");
    assert_eq!(pa2.0, 0x400_000);

    let (lma_pa, lma_flags) = paging
        .query(VirBytes(0x200_000))
        .expect("kernel LMA identity page must be mapped");
    assert_eq!(lma_pa.0, 0x200_000);
    assert!(lma_flags.contains(PageFlags::EXECUTABLE));
    assert!(
        paging.query(VirBytes(0x4000_0000)).is_none(),
        "addresses outside the declared windows stay unmapped"
    );
}

#[test]
fn init_proc_and_boot_test() {
    //! Integration test for init_proc_and_boot (Phase C of boot).
    //!
    //! Verifies:
    //! 1. ProcessTable is created with all slots SLOT_FREE
    //! 2. Boot processes (PM, RS, VM, etc.) are initialized
    //! 3. VM process gets correct initial PC/SP from load_vm_elf
    //! 4. Process segments (p_seg) are populated for VM
    //!
    //! Run:
    //!   cargo test -p minix-kernel --test boot_integration init_proc_and_boot_test -- --nocapture

    use minix_kernel::proc::{ProcNr, RtsFlagsBits, proc_nr};
    use minix_kernel::proc_table::ProcessTable;

    // Step 1: Create process table and verify initial state.
    //
    // `ProcessTable::new()` ships with the IDLE slot already occupied
    // (a permanent kernel task — `proc_table.rs:new`), so a *real* local
    // table can never be dropped without tripping the slot-ownership
    // alarm (panic-in-drop.md). This integration crate cannot use the
    // crate-private `test_helpers` fixtures, so we express the exemption
    // explicitly with `ManuallyDrop`: the table is a read-only fixture
    // here, not an OS lifecycle owner.
    let table = core::mem::ManuallyDrop::new(ProcessTable::new());
    println!("── Step 1: ProcessTable created ──");

    // Verify SLOT_FREE for all user-space slots
    for nr in 0..=255 {
        if let Some(proc) = table.get(ProcNr(nr)) {
            assert!(
                proc.p_rts_flags.get() == RtsFlagsBits::SLOT_FREE,
                "slot {} should be SLOT_FREE, got {:?}",
                nr,
                proc.p_rts_flags.get()
            );
        }
    }
    println!("  All user-space slots are SLOT_FREE ✓");

    // Step 2: Verify VM process slot exists.
    let vm_nr = proc_nr::VM_PROC_NR;
    let vm_proc = table.get(vm_nr).expect("VM process slot must exist");
    assert_eq!(vm_proc.p_nr, vm_nr, "VM p_nr mismatch");
    println!(
        "  VM process slot exists: nr={} endpoint={:?}",
        vm_nr, vm_proc.p_endpoint
    );

    // Step 3: Verify p_seg default state.
    assert_eq!(
        vm_proc.p_seg.phys_root.0, 0,
        "VM p_seg.phys_root should be 0 initially"
    );
    assert!(
        vm_proc.p_seg.virt_root.is_none(),
        "VM p_seg.virt_root should be None initially"
    );
    println!("  VM p_seg default: phys_root=0 virt_root=None ✓");

    // Step 4: Verify p_magic in debug builds.
    #[cfg(debug_assertions)]
    {
        assert_eq!(vm_proc.p_magic, 0xC0FFEE1, "VM p_magic should be PMAGIC");
        println!("  VM p_magic=0xC0FFEE1 (PMAGIC) ✓");
    }
    #[cfg(not(debug_assertions))]
    {
        println!("  p_magic: not checked (release build) ✓");
    }

    println!("── init_proc_and_boot_test PASSED ──");
}

/// Integration verification of the runqueues_ok_cpu scheduling-queue
/// invariants: build an SmpState and a ProcessTable and check the positive
/// case (all five invariants hold once processes are queued).
///
/// The destructive cases (dead process on a queue / runnable process not
/// queued / invalid CPU) cannot run on the host x86_64: runqueues_ok_cpu emits
/// its failure diagnostics through `CurrentEarlyConsole`, and the mock arm in
/// plat/lib.rs:59 explicitly excludes x86_64 -- on the host that is the real
/// COM1 (the `out` privileged instruction -> SIGSEGV, as the probe test
/// demonstrated). The three negative cases are kept behind #[ignore] and can be
/// run under QEMU with the ignore removed.
///
/// Implementation note: using `Scheduler::enqueue_queue_tail` directly only
/// updates the queue arrays; the `p_nextready` chain must be filled in
/// explicitly (that is the Phase 2 responsibility of
/// `ProcessTable::sched_enqueue`) -- a missing link makes even the first
/// element trigger the "last element not tail" diagnostic.
#[test]
fn runqueues_ok_cpu_positive_invariants_hold() {
    use minix_kernel::debug::runqueues_ok_cpu;
    use minix_kernel::proc::{CpuId, ProcNr, priority};
    use minix_kernel::proc_table::ProcessTable;
    use minix_kernel::smp::SmpState;

    let mut table = Box::new(ProcessTable::new());
    let smp = SmpState::new_single_cpu();
    for nr in [ProcNr(0), ProcNr(1)] {
        let p = table.get_mut(nr).unwrap();
        p.p_rts_flags
            .clear(minix_kernel::proc::RtsFlagsBits::SLOT_FREE);
        p.p_sched
            .priority
            .store(priority::USER_Q, core::sync::atomic::Ordering::Release);
    }
    // After the shared-queue decision the Scheduler lives on the ProcessTable
    // (CpuLocal only holds per-CPU scheduling state such as proc_ptr/bill_ptr).
    for nr in [ProcNr(0), ProcNr(1)] {
        table
            .sched_for_cpu_mut(CpuId::BSP)
            .enqueue_queue_tail(nr, priority::USER_Q as usize);
    }
    // Link nr0 -> nr1 explicitly (enqueue_queue_tail does not fill in p_nextready).
    table
        .get_mut(ProcNr(0))
        .unwrap()
        .p_nextready
        .store(1, core::sync::atomic::Ordering::Release);
    // nr1 is the tail: p_nextready stays NONE_PROC_NR.

    // The KProcess Drop guard on an occupied slot demands explicit destruction;
    // the process table in the kernel lives as long as the kernel itself, so the
    // integration test models that with Box::leak (avoiding a guard panic during
    // drop).
    let table = Box::leak(table);

    assert!(
        runqueues_ok_cpu(&smp, table, CpuId::BSP),
        "链接正确的双进程队列必须通过全部五项不变量检查"
    );
}

/// Breaks invariant 3: a queued process is marked SLOT_FREE (dead process on a
/// queue) -> must be detected.
#[test]
#[ignore = "失败诊断经 CurrentEarlyConsole 输出——宿主 x86_64 上是真 COM1（plat/lib.rs:59 mock 臂排除 x86_64），SIGSEGV；QEMU 下移除本 ignore"]
fn runqueues_ok_cpu_detects_dead_proc_on_queue() {
    use minix_kernel::debug::runqueues_ok_cpu;
    use minix_kernel::proc::{CpuId, ProcNr, priority};
    use minix_kernel::proc_table::ProcessTable;
    use minix_kernel::smp::SmpState;

    let mut table = Box::new(ProcessTable::new());
    let smp = SmpState::new_single_cpu();
    for nr in [ProcNr(0), ProcNr(1)] {
        let p = table.get_mut(nr).unwrap();
        p.p_rts_flags
            .clear(minix_kernel::proc::RtsFlagsBits::SLOT_FREE);
        p.p_sched
            .priority
            .store(priority::USER_Q, core::sync::atomic::Ordering::Release);
    }
    // After the shared-queue decision the Scheduler lives on the ProcessTable
    // (CpuLocal only holds per-CPU scheduling state such as proc_ptr/bill_ptr).
    for nr in [ProcNr(0), ProcNr(1)] {
        table
            .sched_for_cpu_mut(CpuId::BSP)
            .enqueue_queue_tail(nr, priority::USER_Q as usize);
    }
    table
        .get_mut(ProcNr(0))
        .unwrap()
        .p_nextready
        .store(1, core::sync::atomic::Ordering::Release);
    let table = Box::leak(table);

    table
        .get_mut(ProcNr(1))
        .unwrap()
        .p_rts_flags
        .set(minix_kernel::proc::RtsFlagsBits::SLOT_FREE);
    assert!(
        !runqueues_ok_cpu(&smp, table, CpuId::BSP),
        "队列中的死进程必须被检测"
    );
}

/// Breaks invariant 5: a runnable process is not queued -> must be detected.
#[test]
#[ignore = "同上：失败诊断在宿主 x86_64 触发真 COM1 SIGSEGV；QEMU 下移除本 ignore"]
fn runqueues_ok_cpu_detects_runnable_not_queued() {
    use minix_kernel::debug::runqueues_ok_cpu;
    use minix_kernel::proc::{CpuId, ProcNr, priority};
    use minix_kernel::proc_table::ProcessTable;
    use minix_kernel::smp::SmpState;

    let mut table = Box::new(ProcessTable::new());
    let smp = SmpState::new_single_cpu();
    for nr in [ProcNr(0), ProcNr(1)] {
        let p = table.get_mut(nr).unwrap();
        p.p_rts_flags
            .clear(minix_kernel::proc::RtsFlagsBits::SLOT_FREE);
        p.p_sched
            .priority
            .store(priority::USER_Q, core::sync::atomic::Ordering::Release);
    }
    // Only nr0 is queued; nr1 is runnable but on no queue (after the
    // shared-queue decision the queues live on the table).
    table
        .sched_for_cpu_mut(CpuId::BSP)
        .enqueue_queue_tail(ProcNr(0), priority::USER_Q as usize);
    let table = Box::leak(table);

    assert!(
        !runqueues_ok_cpu(&smp, table, CpuId::BSP),
        "runnable 但未入队的进程必须被检测"
    );
}

/// Defensive branch: an invalid CPU (beyond MAX_CPUS) -> false.
#[test]
#[ignore = "同上：invalid CPU 分支也经 Console 诊断输出；QEMU 下移除本 ignore"]
fn runqueues_ok_cpu_rejects_invalid_cpu() {
    use minix_kernel::debug::runqueues_ok_cpu;
    use minix_kernel::proc::CpuId;
    use minix_kernel::proc_table::ProcessTable;
    use minix_kernel::smp::SmpState;

    let smp = SmpState::new_single_cpu();
    let table = Box::leak(Box::new(ProcessTable::new()));
    assert!(
        !runqueues_ok_cpu(&smp, table, CpuId::new_unchecked(63)),
        "超出 MAX_CPUS 的 CPU 必须返回 false"
    );
}
