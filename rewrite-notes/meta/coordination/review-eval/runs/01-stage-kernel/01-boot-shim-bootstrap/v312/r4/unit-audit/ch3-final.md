DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3

UNIT 3: PASS — Chapter boundary and ladder hold: §3.0 states the problem, §3.1–§3.7 carry the design decisions, §3.8 closes with the required artifacts; line-level walkthrough and gate evidence are delegated to Ch4/Ch5 rather than absorbed. `[ch3-5dabf222.md:19]`
UNIT 3.0: PASS — 腿/五条生产腿/v1/直核/三形态 are defined before use, and the 三组/六条链/四条有门链的腿 pointers route to the §3.6 conversion table; "02 篇" is disambiguated. `[ch3-5dabf222.md:15]`
UNIT 3.1: PASS — The replacement table and §3.1.1 status table agree with the five-leg count; §3.1.1 is explicitly the sole authority and separates the unwired riscv64 UEFI-shim path from the five production legs. `[ch3-5dabf222.md:53]`
UNIT 3.2: PASS — The field ledger reconciles 16→13→14→10 to 10 current fields while keeping the 22 C-field retirements separate; wire arithmetic 160→128 B and partitions 7872/29184/32768 (2144→3584 B margin) reconcile. `[ch3-5dabf222.md:85]`
UNIT 3.3: PASS — SourceRecord's 11 fields = 3+3+3+2; RamAuthority and the coverage-audit terms are defined before use and cross-linked to §3.2.1. `[ch3-5dabf222.md:279]`
UNIT 3.4: PASS — Six C conclusions, the 6-page→3-level argument, the three-row handover table (1 init + 3 PT_ALLOC + 1 PT_FREE), and the 184→160 envelope arithmetic reconcile; TTBR0/TTBR1/Sv39/satp are defined in §3.4.3 before §3.6 uses them. `[ch3-5dabf222.md:339]`
UNIT 3.5: PASS — The four manifest dependency lists support the stated one-way direction; 7 cfg attributes (6 uefi + 1 opensbi) and the two 32 MiB PlacementPool ranges reconcile. `[ch3-5dabf222.md:441]`
UNIT 3.6: PASS — Four-entry skeleton + prepare_boot = five Ch4 entries; the five-leg / three-form / six-chain / four-gated-leg / five-machine-gate counts reconcile in the conversion table. `[ch3-5dabf222.md:527]`
UNIT 3.7: PASS — The store/validate order is stated as opposite for the two families consistently with §3.7's bullets; six payload classes for U-Boot/direct cores vs five for UEFI (four fill_* calls) reconcile. `[ch3-5dabf222.md:551]`
UNIT 3.8: PASS — Failure contrast, minimal example, five summary bullets, and five-term glossary match earlier units; the five-leg list and the direct-core/v1 gate-order summary agree with §3.6/§3.7. `[ch3-5dabf222.md:586]`
