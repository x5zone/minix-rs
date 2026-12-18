<!-- wf5 {"body_sha": "90123a64e329ecb8d323d79503c1f0b50541d4a7ba70ad414716e8284d6d5e29", "commit": "c8c3a655299a7d5c16518e7b643a94429f272c5d", "dispatch": "ses_wf502highefact01factaf365fb5fb344", "reads": {"prompt/briefs/fact-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/fact/r01-8b387dae/fact-auditor.prompt.md": 1.0}, "role": "fact-auditor", "round": "r01", "rules": "cfea16e1578182cf", "unit": "fact", "upstream": {"scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] fact#F1 — F1 只把 `kernel.lds` 的 `.text`/`.data` AT() 对账写成事实，ML-2 点名的「镜像尾」没有落成事实：`.bss` 末尾的 `__k_unpaged__kern_size`/`_kern_size` 与 `_end` 是 `pg_mapkernel` 的映射长度来源（`kern_kernlen = &_kern_size`）。 — 在 F1 补一条：`.bss` 段内 `__k_unpaged__kern_size = . - _kern_vir_base`、`_kern_size = __k_unpaged__kern_size`、段末 `_end = .`，并注明 `pg_utils.c` 用 `&_kern_size` 作 `kern_kernlen`；同时给该条加 `覆盖: ML-2`。 — 依据: scope:scope#本篇主线
- [P3] fact#F4 — `marks[MARK_DATA]` 的记录漏了 `marks[MARK_DATA] == 0` 的前提，C 源只在首个数据段写入。 — 写成「首个数据段（`marks[MARK_DATA]` 为 0 时）记录 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`」。

## Verdicts
- pre OK — 对照: scope:pre
- fact#F1 OPEN — 依据: scope:scope#本篇主线
- fact#F2 OK — 对照: scope:scope#本篇主线
- fact#F3 OK — 对照: scope:scope#本篇主线
- fact#F4 OK — 对照: scope:scope#本篇主线

## Probes
- 最强事实风险: F4 的 `marks[MARK_DATA]` 实际只在首个数据段（该槽仍为 0 时）写入，若被读成「每个数据段都更新」会失真；但「数据段装载地址被记录」这一主张本身成立（loadfile_elf32.c:325-326）。
- 未读懂处: 无；六份必读材料均已从头到尾读完。
- 逐条核对表: 4 节共 9 条断言，见下表。

| # | fact 节/条 | 断言原文（压缩到一句） | 锚点 | C 源实测 | 判定 |
|---|---|---|---|---|---|
| 1 | F1-1 | `_kern_phys_base`/`_kern_vir_base` 双基址与 `AT()` 给出链接/装载两种身份 | `minix3/minix/kernel/arch/i386/kernel.lds` | kernel.lds:4-6 定义 0x00400000/0xF0400000 与 `_kern_offset`；25-32 各段 `AT(ADDR(..) - _kern_offset)` | 正确 |
| 2 | F1-2 | `.text`/`.data` 布局与 `_kern_vir_base` 偏移决定符号值与物理摆放对账 | `kernel.lds:SECTIONS` | kernel.lds:12-37：`.text : AT(ADDR(.text) - _kern_offset)`、`.data ALIGN(4096) : AT(ADDR(.data) - _kern_offset)` | 正确（`.bss`/镜像尾未写，见 P2） |
| 3 | F2 | 入口 `%eax` 放 magic、`%ebx` 放 multiboot_info 地址 | `head.S:multiboot_init` | head.S:75-76 `push %ebx`（multiboot information struct）、`push %eax`（magic number）；pre_init.c:217 形参 `(u32_t magic, u32_t ebx)` | 正确 |
| 4 | F3-1 | `pre_init` 的 `pg_identity`/`pg_mapkernel` 与 `vm_enable_paging` 建立恒等映射与高半 | `pre_init.c:pre_init`、`pg_utils.c:vm_enable_paging` | pre_init.c:231-234 依次调用 `pg_identity`、`pg_mapkernel`、`pg_load`、`vm_enable_paging`；pg_utils.c:162-184 恒等 4MB 映射、186-202 高半映射、204-245 开分页 | 正确 |
| 5 | F3-2 | `head.S` 末段换栈跳 `kmain` 进入高半 | `head.S` 末段 | head.S:84-87 `mov $k_initial_stktop, %esp`、`push %eax`、`call kmain` | 正确 |
| 6 | F4-1 | 只处理 `PT_LOAD` 且带 `PF_W`/`PF_X` 的段 | `loadfile_elf32.c:loadfile` | loadfile_elf32.c:311-313 `p_type != PT_LOAD` 或 `(p_flags & (PF_W\|PF_X)) == 0` 即 continue；x86 未定义 `MD_LOADSEG`（默认 0，无旁路） | 正确 |
| 7 | F4-2 | 用 `p_vaddr` 作读入目标 | `loadfile_elf32.c:loadfile` | loadfile_elf32.c:336 `READ(fd, phdr[i].p_vaddr, phdr[i].p_filesz)`；x86 `_STANDALONE` 下 `READ` 经 `LOADADDR` 变换 | 正确 |
| 8 | F4-3 | 数据段记录 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)` | `loadfile_elf32.c:loadfile` | loadfile_elf32.c:325-326 仅当 `marks[MARK_DATA] == 0` 且 `IS_DATA(phdr[i])`；`IS_DATA` 即 `p_flags & PF_W` | 正确（漏「仅首个」限定，见 P3） |
| 9 | F4-4 | `internalize_phdr` 按 32/64 位宽度拷贝 `p_vaddr`/`p_paddr` | `loadfile_elf32.c:internalize_phdr` | loadfile_elf32.c:160-177：32 位 `I32`、64 位 `I64` 处理 `p_vaddr` 与 `p_paddr` | 正确 |

SUBAGENT WORK END
