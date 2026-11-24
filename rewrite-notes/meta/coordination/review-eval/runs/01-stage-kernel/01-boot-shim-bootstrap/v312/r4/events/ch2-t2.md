DOC: 01-boot-shim-bootstrap.md
CHAPTER: 2
UNIT 2.0: PASS — 问题入口（7）、前置概念（13）、本章路线（23）三段齐全；路线对 §2.1–§2.8 的映射与正文标题一一对应；三类数据落点（17–19）与 §2.3/§2.4/§2.5 的实际归属一致。`[ch2-eab75a56.md:5]`
UNIT 2.1: PASS — 识别头（magic/checksum/flags/五个 `.long`）、寄存器约定、指令表、模块上限 20/19、boot2 与 GRUB 的分工、assert/panic 分工均自洽；M=12 → 下标 12 与 §2.5/§2.8 一致；20−1=19、40−16=24 的算术正确。`[ch2-eab75a56.md:25]`
UNIT 2.2: PASS — 汇编节选与“设栈/清状态/传参”三段解释一致；栈对齐算术已复核：3 次 push + 返回地址 = 16 字节，入口 `%esp ≡ 0 (mod 16)`，SysV 要求入口 ≡12，补一次 push 到 20 字节才满足；两条 `push` 对调的后果（`magic` 收到 `ebx`）与 cdecl 参数顺序一致。`[ch2-eab75a56.md:74]`
UNIT 2.3: PASS — “整份拷贝 → 三类载荷落成 kinfo”的阶梯清楚；五个字段的两类来源（126–129）与 `bootstrap_len`/unpaged（131）自洽；`mb_set_param` 的 off-by-one 从代码片段推导到两张表（159–161、167–172），结论“键不重复只在首条可靠”与两表逐行吻合。`[ch2-eab75a56.md:106]`
UNIT 2.4: PASS — 细档/粗档两来源、`add_memmap` 的截断/满槽/空洞/取整、`mmap_size` 是遍历边界、`mem_high_phys` 是历史最大值、`kernel_may_alloc` 的归属切换、`alloc_lowest` 的“长度当结束地址”错位及四前提“第三行常态”、`pg_alloc_page` 从最高下标取页、VM 的 16 条截断，整条论证内部一致；0x1001/0x2000、0x400123/0x401F00、40−16=24 的算术正确。`[ch2-eab75a56.md:187]`
UNIT 2.5: PASS — 半开区间 `[start,end)` 与 `mod_end-1` 的翻译同引用的两个宏一致；“内核当第 M+1 个模块”的动机、检查/切除交错、缺 `-1` 的相切误报、“去掉 overlaps 账不坏但字节会被覆盖”三条互相支撑；ARM 闭区间变体（§2.7）回指正确。`[ch2-eab75a56.md:270]`
UNIT 2.6: PASS — 三层表（次序/条数/区间）的判据、失败现场、诊断入口与 §2.1/§2.5 一一对应；20（数组容量）与 12（`NR_BOOT_MODULES` 名单长度）明确分开；“参数缓冲装不下不在这三层”与 §2.3 的静默丢弃一致。`[ch2-eab75a56.md:318]`
UNIT 2.7: PASS — x86/ARM 同名入口、栈放置、`argc`/`argv` 与 magic/ebx、`kinfo` 返回路径（`%eax` 压栈 vs `r0`）、`setup_mbi` 自造结构、ARM 闭区间 `overlaps` 变体均自洽；8 MiB 槽距、每模块留一页、0x82000000−0x80200000=0x1E00000=30 MiB 的算术正确，相切例外已标 `[观测]`。`[ch2-eab75a56.md:340]`
UNIT 2.8: PASS — 主链（375）、`kinfo` 五组记录（377–383）、D1–D5 证据归属（D1/D2/D4 在本章，D3/D5 在 02 篇）、换栈落点、I1–I4 对账均与 §2.3–§2.7 一致；“交付物没有单独总量字段”与 `mmap_size`/零长空洞语义吻合。`[ch2-eab75a56.md:373]`
grep -n '^UNIT 2\.' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/unit-audit/ch2-final.md
