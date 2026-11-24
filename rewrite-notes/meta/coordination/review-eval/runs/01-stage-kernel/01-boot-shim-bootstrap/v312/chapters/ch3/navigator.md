DOC: 01-boot-shim-bootstrap.md
CHAPTER: Ch3 Rust 设计决策
HARD-REJECTIONS: 0
VERDICT: PASS（可导航）

核对一：`createpde` 链接与锚点
- ch3:349、ch3:357 的链接文字已是 `createpde`；全篇无 `memory.c:createpde` 作链接文字。
- `tools/anchor-resolve.sh --check tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3.md`：两处均 `minix3/minix/kernel/arch/i386/memory.c:createpde → resolved @ minix3/minix/kernel/arch/i386/memory.c:69（createpde (C)）`；汇总 `anchors=30 resolved=30 zero-def=0 multi-def=0`。

核对二：02 篇 §2.2/§2.4/§2.5/§3.6/§4.5 指路
- §2.2：ch3:155、493（两份 `pg_utils.o`）；02 §2.2「两段式布局：unpaged 段与高半段」存在。
- §2.4：ch3:155（与 §2.2 同句、02 作用域）、349、493（`pagedir`）；02 §2.4「建表五步与位表」存在。
- §2.5：ch3:296（`k_initial_stktop`）；02 §2.5「`k_initial_stktop` 落在哪一段」存在。ch3:294 裸 §2.5 指 Ch2 §2.5（`_kern_size`），ch3:298 的 §2.5.1 指 Ch2 §2.5.1（「还引导段」行），均与 Ch2 对得上，不混指 02。
- §3.6：ch3:485（Direct Map 在跳转前完成）；02 §3.6「自举根与映射建立的设计（J3）」存在。
- §4.5：ch3:55、300、302、418、448、483、521、524；02 §4.5「从装载到 `kmain` 的完整路径」与 §4.5.1「跨镜像交接与直核自引导」（含「架构 × 链」五行表、两处实现现状）存在。
- 未发现指针落空。

核对三：章末交接
- ch3:578（小结末条）「关键行与实现走读见第 4 章」；Ch4 标题为「## 4. 实现详解」（`head -3 ch4.md`）。
- 同向声明见 ch3:19（§3.1 开头）。

输入纪律：仅本章切片、Ch2 摘要、契约 §一/§三/§五；未读他篇全文、源码、历史报告；锚点经工具解析。
范围外注记（不计本章判定，不展开）：02 篇 §4.5.1 把计数权威回指「01 篇的 3.7 节」，而计数表在 Ch3 §3.6（§3.7 是所有权与门链），疑为 02 篇侧旧节号。
