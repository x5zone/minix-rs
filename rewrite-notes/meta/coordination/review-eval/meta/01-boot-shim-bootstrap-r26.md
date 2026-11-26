# 01 · boot-shim-bootstrap · R26 流程评估（P-META）

- 审计日期：2026-11-10
- 审计者：P-META（独立流程评估；只读，唯一写入是本文件）
- 审计对象：`rewrite-notes/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/` 的 `loop.md` R26 小节、`metrics.md` R26 块、`defect-ledger.md` R26 表；面板原始输出 `tmp/review-eval/01-stage-kernel/01-boot-shim-bootstrap/panel/round26/`
- 规范依据：`prompt/review-rules/review-evals.md` 的 §4.0b、§4.0c、§4.0d、§5、§6A、§9；`prompt/review-rules/review-panel.md` §4.6 的 P-META brief
- 结论摘要：总体 `IMPROVED`；运行质量 `NOT PASS`；严格抽样一致 `27/31 = 87.1%`，低于 90% 阈值

## 一、执行摘要

R26 的内容质量明显高于 R25：37 条可修行（①、④、⑥）没有一条使用模板串，每个根因都有独立的处置与复验文字；设计角色交出 12 条结构性发现，没有一条停在命名或注释层；读者三个角色合计 36 条发现，每条都带原文摘录与读者验收清单条目。机械门的模板审计对 R26 零报警，而 R24 与 R25 分别有 114 条与 97 条同文处置。这些都是可复现的进步。

但这一轮不能判 `PASS`，有四类硬问题。

第一，轮次没有真正关闭。`python3 tools/eval-trace-check.py <run-dir> --round R26` 退出码为 1，`round-closure` 报 `Round 26 缺少收口小节: ### L6、### L6.5`；`loop.md` 的 R26 小节止于 `### R26 §8`（`loop.md:1487-1491`），而 `loop.md:1485` 已经写 `CONVERGED`。V3 的 §4.0b 第 4 条把 `### L6`、`### L6.5` 与 `eval-trace-check.py` 退出码 0 列为轮关闭条件，V3 对 R26 没有历史豁免（`tools/eval-trace-check.py:1043` 的注释写明这一点）。这是提前宣告收敛，不是收尾遗漏。

第二，11 条设计发现以“用户批准 2026-11-10（代理裁决）”记成 `②` 转出（`defect-ledger.md:1946-1957`）。`②` 的合法前提是用户明确批准（`review-evals.md` §4.1a、§4g）；“代理裁决”四个字本身就承认批准不是用户给的。`DECISIONS.md` 里没有对应的八字段判决行，`OPEN-DEBT.md` 与 `follow-ups.md` 也没有登记这 11 项。更严重的是 §4.1 写得很直接：P-DESIGN 的可实施改进记 `⑥` 本轮实施，“未实施不得记 FP 或 ②”。设计角色对这 11 项中的多数写的是“接受”，并给出了很小的改动代价（例如 DESIGN-D2-03 是一个枚举加三处写点，DESIGN-D2-06 是三行签名改动），把它们整批推到 R27 不符合全修原则。

第三，台账有三处“已修”与事实不符。`CLAIM-06` 在面板里是四个独立缺陷（窗口 API、`FreeRangeSet::cut` 签名、U-Boot 表长度、`bump` 三字段，见 `refute.md:100-115`），台账只给了一行 `RD-R26-01`，处置只覆盖窗口 API；另外三项在正文里已经改掉（`01-boot-shim-bootstrap.md:3059`、`:1512`、`:2387`），但没有台账行、没有证据、没有复验。`READER-B-06` 的第三项（§7.5 被称为“权威索引”而 §7.5 自己写“不保证穷举”）没有修，正文仍在（`:2226`、`:3050`、`:3500`）。`FACT-B-04` 的第二个脱字符仍然没有对齐“=”（`01-boot-shim-bootstrap.md:423`，详见第五节抽样表第 27 行）。

第四，证据强度参差。37 条可修行里，35 条的复验只写“grep 某串 1 命中”，没有给出目标文件；我按台账记录重放时，`RD-R26-26` 的记录串在正文零命中（正文写的是“只有在固件未置 SMEP/SMAP 的前提下才无实效”，`01-boot-shim-bootstrap.md:2878`）。读者与设计行全部用“冷读确认”收尾，没有一条写 V3.0 规则 R-21 要求的 `CLOSED` 或 `STILL-BROKEN` 判决；机械门 `COLD_READ_TOKEN_RE` 只要求出现“冷读”二字（`tools/eval-trace-check.py:739`），所以这类自述回执可以机械通过。`loop.md:1476` 声称六门 QEMU“R26 收口后重跑”，但 `tmp/review-eval/.../logs/` 只有 round22 到 round25 的日志，没有 round26 的任何文件。

## 二、覆盖

### 2.1 计数与身份

我用脚本解析 R26 台账表（`defect-ledger.md:1907-1957`），逐行按顿号拆分 `发现 ID`，结果如下。

| 检查项 | 结果 | 判定 |
|---|---|---|
| 台账行数 | 49 | 与 `唯一根因数 49` 一致 |
| 面板发现 ID 总数 | 59 | 与 `发现总数 59` 一致 |
| 59 个 ID 是否全部在台账 | 59/59，无缺失 | 通过 |
| 台账是否有孤儿 ID | 0 | 通过 |
| 发现 ID 是否重复 | 0 | 通过 |
| 根因 ID 是否唯一 | 49 个 `RD-R26-01` 到 `RD-R26-49`，无重复 | 通过 |
| `origin` 是否全为 R26 | 49/49 为 `R26` | 通过 |
| 严重度分布（按发现计） | P0 4、P1 20、P2 29、P3 6 | 与 `loop.md:1451-1452` 的角色计数可对上 |

面板侧计数也对得上：FACT-A 1 加 FACT-B 4 等于 5；READER-A 9 加 READER-B 12 加 READER-C 15 等于 36；REFUTE 6 条主张；DESIGN-D2 12 条；合计 59（`loop.md:1447`、`:1451`）。

### 2.2 十次同根合并的合理性

59 个发现压成 49 个根因，多出 10 个 ID，来自 7 个多 ID 行。

| 行 | 合并的发现 | 是否同一根因 | 判定 |
|---|---|---|---|
| `RD-R26-01` | FACT-B-01、CLAIM-06 | 否。窗口 API 只是 CLAIM-06 四个子项之一 | 不合理，见 2.3 |
| `RD-R26-03` | FACT-B-02、READER-C-11 | 是，同一张 `k_initial_stktop` 归属表行 | 合理 |
| `RD-R26-07` | READER-A-02、READER-C-14 | 是，同一句“与 D1 并列”的悬空引述 | 合理 |
| `RD-R26-09` | READER-A-04、READER-B-05、READER-C-15 | 大体是同一族（过程词与图例覆盖），但处置只覆盖“本轮” | 部分合理，见 2.3 |
| `RD-R26-10` | READER-A-05、READER-B-06、READER-C-08 | 是同一类（悬空指针），但包含六处不同位置 | 部分合理，见 2.3 |
| `RD-R26-17` | READER-B-03、READER-C-09、READER-C-10 | 是，同一个“生产腿/腿”术语口径 | 合理 |
| `RD-R26-35` | CLAIM-02、CLAIM-03 | 是，反证报告自己写明同根（`refute.md:56`） | 合理 |

结论：7 组里 4 组干净，1 组部分合理，2 组不合理。`RD-R26-10` 的六处指针里，五处修了，一处（`READER-B-06` 的 §7.5“权威索引”）没修，但整行记成已修。

### 2.3 覆盖上的两个实质缺口

**缺口一：CLAIM-06 被当成一个根因。** 面板原文把四件事并列：`assert_boot_windows_addressable` 不存在、`FreeRangeSet::cut` 的签名不是 `(start, len)`、U-Boot 表里存的是槽容量而不是文件长度、交接载荷有 `bump_base`/`bump_next`/`bump_end` 三个字段而不是只传 `bump_next`（`refute.md:105-108`）。这四件事的机制、修复位置、验证方式都不同，按 `review-evals.md` §4.0c“一行一个根因”应当拆成四行，或者在保留单行时用 `dup-of` 子行逐项留证据。台账只有一行，处置只写“五处旧 API 改为 `BootWindows::check` 到 `CheckedWindows`”，另外三项的修复在正文里能查到，但账本上没有处置、没有证据、没有复验。这使 `唯一根因数 49` 至少低估 3，`① 11` 至少低估 3。

**缺口二：两条“已修”行只修了一部分。**

- `RD-R26-09` 的处置写“正文‘本轮’改为时态中性；§1.4 图例覆盖 F-R/DESIGN/D/D2/BOOT-SCOPE/Phase”。我重放的结果是：“本轮”只剩两处，一处是图例自己说“正文不再用‘本轮’做时间锚点”（`01-boot-shim-bootstrap.md:147`），一处是“根本轮不到执行”（`:862`），都不算过程词；但同一行合并进来的 READER-A-04 与 READER-B-05 点名的“用户裁决”仍在 `:3260` 与 `:3321`，“审计后”仍在 `:1458`。面板的最小修复明确写了要删掉“用户裁决”。
- `RD-R26-10` 的处置列了五件事：M4 改指 §5.2.3、M2 分工就地写清、PM 篇标“尚未生成”、TODO-07 补五案、`push %eax` 补 `head.S:84`。这五件都做了。但 READER-B-06 还有第三项：§3.10 与 §4.9 把 §7.5 叫“权威索引”，而 §7.5 自己写“不保证穷举”。这一项没有出现在处置里，正文也没有改。

## 三、证据

### 3.1 ①、④、⑥ 的行级证据

R26 的 37 条可修行全部有独立的处置与复验文字。`--audit-templates` 对 R26 零报警，说明没有“按面板最小修复落地（文档/代码/测试）”这类模板串；这与 R24 的 114 条、R25 的 97 条同文处置形成直接对照。这一点判为通过。

但“有行级证据”与“可重放”是两件事。我按台账的复验文字逐条重放文档侧的旧串，结果如下。

| 证据形态 | 行数 | 说明 |
|---|---|---|
| 复验含 `cargo test` 或测试名 | 2 | `RD-R26-34`、`RD-R26-43` |
| 复验是 `grep` 且给出目标文件 | 0 | 没有一条写出 `path` 或 `文档路径` |
| 复验是 `grep` 但没有目标文件 | 35 | 形如 `grep -n "某串" 1 命中；冷读确认…` |
| 复验含“冷读”字样 | 37 | 全部 |
| 复验含 `CLOSED` 或 `STILL-BROKEN` | 0 | V3.0 规则 R-21 要求读者与设计行写这个判决 |

我实际重放了 33 条文档旧串。其中 32 条在正文里能找到对应文字，1 条找不到：`RD-R26-26` 记录的串是“只有固件未置 SMEP/SMAP”，正文是“只有在固件未置 SMEP/SMAP 的前提下才无实效”（`01-boot-shim-bootstrap.md:2878`）。另外有 4 条第一次重放时因我的 shell 引号处理失败，改用模式文件后全部命中，不计入缺口。

结论：证据在“语义上存在”，但“命令 + 输出”的可重放性不足。35 条没有目标文件的 grep 不能算 L1 证据，只能算 L2 手工检索。`review-evals.md` §4.0d 要求“可重放的复验（旧串全篇 grep 归零 / 测试名 + 输出 / 源码逐字对照 / 冷读回执）”，当前多数行只做到了“旧串命中数”这一半。

### 3.2 读者与设计行的冷读回执

37 条可修行全部写“冷读确认”，但没有一条给出回执的形式：谁读的、读了哪一段、结论是 `CLOSED` 还是 `STILL-BROKEN`、有没有留下独立文件。`tmp/review-eval/.../logs/` 没有 round26 的冷读记录，`panel/round26/` 的七份文件时间戳在 04:56 到 05:32 之间，而 `loop.md`、`defect-ledger.md`、`metrics.md` 的修改时间是 05:51，说明修复与“冷读”发生在面板之后，由主 agent 自己完成。

这与 V3 的 `G4` 要求不一致。`review-evals.md` §4.0e 写“清单内项目全部修完并由冷读者复读改动段，才算 `G4` 通过”；§6A 的 `G4` 写“改动段冷读回执齐全”。当前的回执是主 agent 在台账里自述的一句话，不是冷读者的回执。同 agent 的局限在这一层没有被任何机制抵消。

### 3.3 FP 的反证

`RD-R26-37`（CLAIM-05）记 `FP`，证据列写“`paging.rs` 的 supports_huge_page/错误集；文档 2888；源码/测试反证”。面板原文的结论是“反证失败（主张成立）”，并逐项排除了 `NotSupported`、`InvalidAddress`、`AlreadyMapped`、`NotMapped`、`PermissionDenied`，只剩 `AllocationFailed`（`refute.md:82-96`）。我核对了正文 `01-boot-shim-bootstrap.md:2884`，它确实把“唯一可达失败是 `AllocationFailed`”与“不把它说成可以接受”都写清了。这个 `FP` 成立，但它成立的方式是“反证报告没能推翻文档”，不是“文档给出了源码反证”。证据列是指针，不是原文；按 §4.1 的严格要求（“必须写源码、测试或文档原文的反证”）只能算勉强合格。

### 3.4 ② 的批准与去向

11 条 `②` 行（`RD-R26-38` 到 `RD-R26-42`、`RD-R26-44` 到 `RD-R26-49`）的处置都是同一句式：“② 用户批准 2026-11-10（代理裁决）；去向 R27 design/code batch：某件具体改动”。逐项看：

- 批准主体：括号里的“代理裁决”与前面的“用户批准”互相矛盾。`DECISIONS.md` 的最新条目是 D-039（R25），没有 R26 的判决行；`OPEN-DEBT.md` 与 `follow-ups.md` 的最后修改时间分别是 11 月 9 日 19:54 与 23:13，都早于 R26。
- 去向：只写“R27 design/code batch”，没有目标篇目、验收判据或负责人。§8 第 12 条明确说“只写 code batch、闭环轮不合格”。
- 分类：这 11 项全部是 P-DESIGN 的可实施改进，按 §4.1 应记 `⑥`；其中 DESIGN-D2-03、D2-04、D2-06 的改动代价分别是一个枚举加三处写点、删三个成员加一行赋值、一个签名加三个调用点，没有跨 crate 协调的必要。

按 §4g，未获用户明确批准的 `②` 按未修计，阻断收敛。当前这 11 条既没有用户批准，也没有进入 `OPEN-DEBT.md`，所以 `未闭环: 0` 不成立。

### 3.5 机械门与日志

- `loop.md:1474` 声称 anchor 103/103、doc-code-map 52/52、style/ref/structure/density/citation 全 PASS。我没有重跑这五门，因为本轮审计是只读流程评估，重跑文档门属于内容验证；这一项按“未独立验证”记录。
- `loop.md:1475` 声称宿主 kernel mock 865+8。我用仓库规定的权威配方重跑：`docker run --rm -v "$PWD:/work" -w /work/os -m 2g minix-ci:1.94 cargo test -j 1 -p minix-kernel --features mock`，读数为 `865 passed; 0 failed; 8 ignored`，与台账一致。宿主原生 `cargo test` 在默认 2 MiB 测试线程栈下会栈溢出，加大 `RUST_MIN_STACK` 后又在 `proc_table` 的一个析构 panic 上中止；这是宿主环境差异，不是台账缺陷，但也说明“865+8”这个读数必须带配方才有意义。
- `loop.md:1476` 声称六门 QEMU“R26 收口后重跑”。`logs/` 目录只有 `round22-*` 到 `round25-*` 共 18 个文件，没有任何 round26 文件；`tmp/` 下也没有对应的 R26 QEMU 日志。这是 Gate 证据缺失：声称跑了，但没有可查的输出。
- 本轮没有任何提交。`git log` 的 HEAD 是 `3f0a466ed`（V2.4 规则提交），文档、台账、`loop.md`、`metrics.md`、`os/kernel/src/lib.rs` 全部处于未提交状态（`git status --porcelain`）。§4.0d 要求“批与批之间 commit”，49 个根因一批做完且不提交，使 certify 的基线无法用 commit 锚定。
- `runs/.../suggestions.md` 不存在。七份面板报告合计给出 3 + 3 + 5 + 8 + 10 + 3 + 6 条 `SUGGESTION` 或“拒绝修改的残留”，按 §4.0c 应记入 `suggestions.md`，当前一条也没有落盘。

## 四、交叉校验

### 4.1 机械门读数

```
$ python3 tools/eval-trace-check.py rewrite-notes/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap --round R26
[PASS] panel: 面板报告解析到 59 条发现（含轮次子目录）
[PASS] loop-sections: loop.md 九个固定标题齐全
[FAIL] round-closure: Round 26 缺少收口小节: ### L6、### L6.5
[PASS] ledger: 台账解析到 1821 条处置
[PASS] coverage: 所有面板发现都有处置行
[PASS] coverage: 台账没有孤儿行
[PASS] metrics: 发现总数与处置之和一致（59）
[PASS] metrics: metrics 各分档与台账本轮逐 ID 聚合一致
[PASS] metrics: 未闭环 = 0，本轮可关闭
[PASS] edition-trial: edition V3.0 试验窗口 1/3
汇总: PASS 9 / WARN 0 / FAIL 1
结论: FAIL
EXIT=1
```

`--audit-templates` 的 21 条 FAIL 全部落在 R3、R15、R16、R24、R25，R26 零命中。

### 4.2 metrics 与台账的逐 ID 聚合

| 键 | metrics 声明 | 台账逐 ID 聚合 | 判定 |
|---|---|---|---|
| 发现总数 | 59 | 59 | 一致 |
| 唯一根因数 | 49 | 49 | 一致（但 CLAIM-06 的子根因被压掉，见 2.3） |
| 本轮新准入 | 49 | 49（49 行 origin 全为 R26） | 一致（跨轮身份缺失，见 7.3） |
| certify 新准入 | 0 | 无 certify 面板或日志可核 | 声明，不可核 |
| 重复合并 | 10 | 10（7 个多 ID 行，多出 10 个 ID） | 一致 |
| 自引入 | 2 | 台账无“自引入”列，loop 与 metrics 都没有点名 | 不可核 |
| 处置 | ① 11 / ② 11 / ④ 35 / ⑤ 0 / ⑥ 1 / FP 1 | 完全相同 | 一致 |
| 未闭环 | 0 | 台账按“已修”声明聚合为 0；实际有 3 个根因行存在残留 | 不一致，见第五节 |
| 轮型 | full | loop §0 写 full | 一致 |
| edition | V3.0 | `WORKFLOW-VERSIONS.md:206` 的 V3.0 | 一致 |
| re-litigation | 0 | 未见命中冻结决策的发现 | 一致 |
| adjacent 阻塞 | 0 | 未见相邻项被当阻塞 | 一致 |
| 重构 | 提出 12 / 接受 12 / 实施 1 / 登记 11 | 12 条 DESIGN 发现，D2-06 实施，其余 11 条转出 | 数字自洽，但“接受 12”与“实施 1”的落差正是 ② 问题 |

`发现总数 = ① + ② + ④ + ⑤ + ⑥ + FP = 11 + 11 + 35 + 0 + 1 + 1 = 59`，这一条恒等式成立。问题不在算术，在分类与状态的真实性。

## 五、抽样复判

### 5.1 抽样方法

- P0 与 P1 全部复判：按台账严重度列，P0 4 条、P1 20 条，合计 24 条，覆盖 16 个根因行。
- 未闭环全部复判：台账声明为 0，没有可抽的行；复判改为验证“声明为已修但实际未修”的行，结果并入下面的表。
- P2 与 P3 按固定间隔抽样：把 35 条 P2/P3 发现按 ID 排序，每隔 5 条取 1 条，取第 5、10、15、20、25、30、35 条，得到 7 条，占 20%。

合计 31 条。判定分两栏：`记录一致` 指台账行是否忠实反映面板原文与它声称的处置；`处置合规` 指处置是否符合 V3 规则。

### 5.2 抽样表

| 序号 | 发现 | 严重度 | 台账行 | 记录一致 | 复判依据 |
|---|---|---|---|---|---|
| 1 | FACT-B-01 | P0 | `RD-R26-01` | 一致 | `rg -n "assert_boot_windows_addressable" os` 只命中 `os/kernel/src/lib.rs:903` 的注释；正文 0 命中；`struct CheckedWindows` 在 `lib.rs:1191`，`fn check` 在 `:1196` |
| 2 | CLAIM-06 | P0 | `RD-R26-01` | 不一致 | 面板四个子项，台账只处置窗口 API；`cut` 签名、U-Boot 表长度、`bump` 三字段在正文已改但无台账行与证据 |
| 3 | CLAIM-02 | P0 | `RD-R26-35` | 一致 | `.design/01-design.v3.md:8` 有“## R26 裁决：本快照的七项条款已被后续实现取代”；严重度由面板的“阻断 P1”升为 P0，台账未写升级理由 |
| 4 | CLAIM-03 | P0 | `RD-R26-35` | 一致 | 同上；反证报告自己写明与 CLAIM-02 同根（`refute.md:56`） |
| 5 | FACT-A-01 | P1 | `RD-R26-02` | 一致 | 正文“七个语义字段”1 命中；`kinfo.rs` 的 `_padding` 与 48 字节断言存在 |
| 6 | READER-A-01 | P1 | `RD-R26-06` | 一致 | 正文“执行序：框 2”1 命中 |
| 7 | READER-A-05 | P1 | `RD-R26-10` | 一致 | 正文“原始读数在 §5.2.3”1 命中 |
| 8 | READER-B-06 | P1 | `RD-R26-10` | 不一致 | 前两项已修（`01-boot-shim-bootstrap.md:3258` 的五案、`:1376` 的 `head.S:84`）；第三项未修，`:2226`、`:3050` 仍称 §7.5 为“权威索引”，`:3500` 仍写“不保证穷举” |
| 9 | READER-C-08 | P1 | `RD-R26-10` | 一致 | 与第 7 行同一处修复 |
| 10 | READER-B-02 | P1 | `RD-R26-16` | 一致 | 正文“6 → 6b → 7”1 命中 |
| 11 | READER-B-03 | P1 | `RD-R26-17` | 一致 | `01-boot-shim-bootstrap.md:1919` 新增“生产腿”判据：主线 3 加辅助/测试 2 |
| 12 | READER-C-09 | P1 | `RD-R26-17` | 一致 | 与第 11 行同一处修复 |
| 13 | READER-C-10 | P1 | `RD-R26-17` | 一致 | `:1477` 改为“两个 boot-shim 实现族（UEFI 与 U-Boot；UEFI 族含 x86_64/aarch64 两条链）”；`:2481` 改为“boot-shim 三条链” |
| 14 | READER-B-08 | P1 | `RD-R26-20` | 一致 | 正文“boot2 的交棒契约不在本篇取证范围”1 命中 |
| 15 | READER-C-01 | P1 | `RD-R26-25` | 一致 | 正文“没有可单独界定、分页后不再需要的段”1 命中 |
| 16 | READER-C-02 | P1 | `RD-R26-26` | 一致（记录串有误） | 正文“只有在固件未置 SMEP/SMAP 的前提下才无实效”（`:2878`）；台账记录串“只有固件未置 SMEP/SMAP”0 命中，不可逐字重放 |
| 17 | READER-C-03 | P1 | `RD-R26-27` | 一致 | 正文“每张进程根都携带内核半区”1 命中 |
| 18 | READER-C-06 | P1 | `RD-R26-30` | 一致 | 正文“不要把它们当成可复算的地址证据”1 命中 |
| 19 | READER-C-07 | P1 | `RD-R26-31` | 一致 | 正文“早期 `build_kernel_info` 的调用点（riscv64 链）”1 命中 |
| 20 | DESIGN-D2-01 | P1 | `RD-R26-38` | 记录一致，处置违规 | 面板写“需裁决（倾向接受）”，台账记 `②` 转 R27；“代理裁决”不是用户批准；按 §4.1 应记 `⑥` |
| 21 | DESIGN-D2-02 | P1 | `RD-R26-39` | 记录一致，处置违规 | 面板写“需裁决（倾向接受，随下一次 wire 版本号递增执行）”；台账 `②` |
| 22 | DESIGN-D2-03 | P1 | `RD-R26-40` | 记录一致，处置违规 | 面板写“接受”，代价是一个枚举加三处写点；台账 `②` |
| 23 | DESIGN-D2-04 | P1 | `RD-R26-41` | 记录一致，处置违规 | 面板写“接受”，代价是删三个成员加一行赋值；台账 `②` |
| 24 | DESIGN-D2-05 | P1 | `RD-R26-42` | 记录一致，处置违规 | 面板写“需裁决”，建议分两步；台账 `②` |
| 25 | DESIGN-D2-09 | P2 | `RD-R26-46` | 记录一致，处置违规 | 面板写“接受（分批）”；台账 `②` 转 R27 |
| 26 | DESIGN-D2-12 | P2 | `RD-R26-49` | 记录一致，处置违规 | 面板写“接受（低优先）”，代价是可见性与注释级；台账 `②` |
| 27 | FACT-B-04 | P3 | `RD-R26-05` | 不一致 | 正文 `:423` 的第二个脱字符在第 14 个码位（指向“B”），而该行文字说“p 落在第二条记录的第二个字符 =”（“=”在第 16 个码位）；台账复验“冷读按图复算 p=5”恰好证明图停在 p=5，没有验证目标位置 |
| 28 | READER-A-09 | P3 | `RD-R26-14` | 一致 | 正文“节选，止于 `call pre_init`”1 命中 |
| 29 | READER-B-07 | P2 | `RD-R26-19` | 一致 | 正文“ARM 的 `overlaps` 节选”1 命中 |
| 30 | READER-C-04 | P2 | `RD-R26-28` | 一致 | 正文“这条 `assert` 只覆盖 `add_memmap` 这一半”1 命中 |
| 31 | READER-C-15 | P2 | `RD-R26-09` | 不一致 | C-15 点名的“本轮”实例已改；同一合并行覆盖的“用户裁决”仍在 `:3260` 与 `:3321`，“审计后”仍在 `:1458` |

### 5.3 一致性读数

- 严格记录一致：27/31 = 87.1%。
- 如果把 7 条“记录一致但处置违规”的 `②` 行也计为不一致（因为“用户批准（代理裁决）”本身是不实陈述）：22/31 = 71.0%。
- 两种算法都低于 90%，按 `review-evals.md` §5.4 与 §9，本轮判 `NOT PASS`。

不一致的 4 条是：CLAIM-06（子根因被吞）、READER-B-06（第三项未修）、FACT-B-04（脱字符仍错位）、READER-C-15（合并行未覆盖“用户裁决”）。

## 六、九问

| 问 | 结论 | 证据与理由 |
|---|---|---|
| 1 Detection | PASS | 本轮抓到 4 条 P0、20 条 P1。最有价值的是 `assert_boot_windows_addressable` 的漂移：R25 收口批把代码改成 `BootWindows::check`，文档没回填，R26 的面板在正文五处抓到（`refute.md:105`、`fact-b.md:29`）。设计合同与文档相反（CLAIM-02/03）也是新发现。仍漏的盲区：没有任何角色检查 `②` 的批准主体、批次数与 `L6` 收口，这些只能由 meta 发现；跨轮根因身份没有建立（见 7.3） |
| 2 Precision | PASS | 59 条里 `FP` 1 条（1.7%），`re-litigation` 0，`adjacent 阻塞` 0。没有角色或类别的误报模式。读者角色的 36 条都有原文摘录，不是猜测 |
| 3 Design quality | PASS | 12 条设计发现全部是结构性：派生字段（D2-02）、死抽象与三处容量模型（D2-04）、五种一次性存储实现（D2-09）、未类型化的跨 crate 边界（D2-10）、哨兵返回值（D2-07）、同构流程壳（D2-05）。没有一条停在命名或注释。另有 6 条“拒绝修改”逐条给了理由与反例，这是设计角色成熟的标志 |
| 4 Independence | PASS | 读者三份报告都声明未读源码、未读其他角色输出（`reader-c.md:3`、`reader-a.md:3`），行号与引文可逐字对；`refute.md:3` 声明未读历史评审；`design-d2.md:11-20` 独立复核出 trait-audit 的四行过期数据。CLAIM-02/03 的设计合同矛盾是独立发现，不是复述主 agent 的结论。局限是同模型冷启动，见第十节 |
| 5 Scope discipline | FAIL | 11 条 P-DESIGN 发现以 `②` 转出，其中多数面板写的是“接受”，代价很小；§4.1 明确“未实施不得记 FP 或 ②”，§4g 要求用户明确批准。`DECISIONS.md`、`OPEN-DEBT.md`、`follow-ups.md` 都没有承接。`adjacent 阻塞` 与 `re-litigation` 本身是 0，问题出在把“本轮该做的设计改动”当成“相邻范围” |
| 6 Teaching quality | CONCERN | 36 条读者发现全部进入台账，采纳率 100%，没有纯文风噪声（`GB/GiB`、`本文/本篇` 这类偏好留在 `SUGGESTION`，没有冒充缺陷），这一点好。但两条合并行只修了一部分（`RD-R26-09`、`RD-R26-10`），`FACT-B-04` 的教学图仍然错位；37 条“冷读确认”没有一条是独立冷读者写的，教学闭环的证据强度不足 |
| 7 Cost | CONCERN | 7 个面板角色、约 3 小时、59 条发现，比 R25 的 124 条少一半，单位发现的成本在下降；但 11 条（19%）转出、0 次提交、token 未采集，收益递减的判断缺少成本侧数据。R26 的 59 条里有 49 条是“新准入”，在第 26 轮仍全部算新，说明身份模型没有跨轮复用，长期成本会失真 |
| 8 Trace integrity | FAIL | `--round R26` 退出码 1（缺 `L6`/`L6.5`）；`未闭环 0` 与实际残留不符；`②` 的批准主体自相矛盾且无判决账；`CLAIM-06` 三个子根因无行；`自引入 2` 无点名；QEMU 六门无日志；无批次提交；无 `suggestions.md`；35 条复验没有目标文件。九项里这是问题最集中的一项 |
| 9 开放题 | 回答见下 | 本轮最值得、但工作流仍看不见的一件事：设计快照不是评审对象，只是评审输入 |

第 9 问的回答：`.design/01-design.v3.md` 的七项条款与文档、代码相反，这不是 REFUTE 刻意去找的，而是它被要求把设计快照当输入读，顺手对出来的（`refute.md:36`、`:53`）。也就是说，设计快照从 R23 到 R25 一直漂移，三轮的面板都没有把“设计快照与文档、代码三方一致”当成检查项。工作流有文档门、有代码测试门、有引文门，唯独没有“设计合同门”。这一条比任何单条 P1 都值得升版处理：它让“设计合同”在评审里既当判据又免检。

## 七、结论

### 7.1 总体结论

`IMPROVED`，运行质量 `NOT PASS`。

`IMPROVED` 的依据是可复现的三组读数：严格抽样一致率从 R25 的 67.8%（40/59）升到 87.1%（27/31）；R26 的模板串为零，而 R24 与 R25 分别是 114 条与 97 条；设计角色 12 条发现全部是结构性，且有 6 条带理由的拒绝项。`NOT PASS` 的依据是 87.1% 低于 90%，以及第一节列出的四类硬问题。

### 7.2 必须修的残留项

按严重度排列。前四项不修，R26 不能算关闭。

1. **补 `### L6` 与 `### L6.5`，并重跑轮次门。** 目标文件 `loop.md` R26 小节。`L6` 记录本次 meta 的 `IMPROVED / NOT PASS` 与 `BLIND-SPOT-DELTA`，`L6.5` 写资源重读三问三去处。修完必须让 `python3 tools/eval-trace-check.py <run-dir> --round R26` 退出码为 0。在此之前 `loop.md:1485` 的 `CONVERGED` 应改为“certify 完成，待收口”。
2. **处理 11 条 `②`。** 二选一：取得用户明确批准，并在 `DECISIONS.md` 落八字段判决行（`decision_id`、`reviewer_verdict`、`user_decision`、`reason`、`scope`、`status`、`evidence`、`reopen_condition`），同时在 `OPEN-DEBT.md` 或 `follow-ups.md` 写明目标篇目、负责人、截止轮次与验收判据；或者按 §4.1 改记 `⑥`，本轮实施其中代价最小的几项（DESIGN-D2-03、D2-04、D2-06 已在做，D2-01、D2-10、D2-11、D2-12 的代价都在一个结构体或一个签名级别）。“代理裁决”不能继续写成“用户批准”。
3. **拆开 `CLAIM-06`。** 在 `defect-ledger.md` 为 `cut` 签名、U-Boot 表长度、`bump` 三字段各补一行根因，或在 `RD-R26-01` 下用 `dup-of` 子行逐项给处置与复验。三处正文已经改好，缺的是账本。
4. **修完两条“已修”行。** `RD-R26-10` 的 READER-B-06 第三项：把 §3.10 与 §4.9 的“权威索引”改成“速查表”，或删掉 §7.5 的“不保证穷举”并补全。`RD-R26-09` 的“用户裁决”与“审计后”：删掉或改成时态中性的表述。改完把 `未闭环` 从 0 改成真实值，再回到 0。
5. **重做 `FACT-B-04` 的字节图。** 把第二个脱字符移到“=”下方（当前在“B”），或把图注改成“这里画的是上一步落点 B，下一步才到 =”。重做后让冷读按图逐字符复算一次，而不是只写“p=5”。
6. **补 R26 的 QEMU 日志，或撤回声明。** 如果六门确实重跑了，把日志放到 `logs/round26-*` 并在 `loop.md:1476` 写出路径；如果没有重跑，把该句改成“沿用 R25 收口批读数，本轮未重跑”。
7. **补 `suggestions.md`。** 把七份面板的 `SUGGESTION` 与设计角色的六条“拒绝修改的残留”逐条落盘，给位置、建议、为什么暂不修。这是 §4.0c 的合法出口，也是下一轮 edition 边界的素材。
8. **点名“自引入 2”。** 在 `metrics.md` 或台账里写清是哪两条、由哪次修复引入、证据是什么。当前只有一个数字，无法复核。
9. **让复验可重放。** 至少给 ① 行的 grep 补上目标文件路径，并把 `RD-R26-26` 的记录串改成正文原句。35 条无路径的 grep 在严格意义上只是 L2 证据。
10. **补批次提交。** 49 个根因一次做完且不提交，certify 的基线只能靠工作树。至少把文档修复、代码修复、轨迹修复分成三个提交，并在台账里回指提交号。

### 7.3 结构性观察（不要求本轮修，供 edition 边界）

**跨轮根因身份没有真正建立。** V3.0 的 R-15 要求 `根因 ID` 跨轮不变、复发只更新 `last_seen`。R26 之前的历史台账里 `RD-` 出现 0 次，R26 之后出现 49 次，`last_seen` 出现 0 次。于是第 26 轮报告“本轮新准入 49”，等于说这一轮的全部根因都是第一次出现。这在第 26 轮是不可信的：例如 `assert_boot_windows_addressable` 的漂移是 R25 收口批的代码改动造成的，至少应当能与 R25 的 `DESIGN-02` 建立 `last_seen` 关系。身份模型只在单轮内生效，跨轮仍然是“每轮新编号”，`本轮新准入` 这个指标因此失去了区分“新问题”与“老问题没修干净”的能力。

**冻结决策可以被同一轮的收口批静默反转。** 这是 R25 的遗留，不是 R26 的新违规，但它是 R26 那条 P0 的直接原因。`DECISIONS.md:114` 的 D-035（R25 DESIGN-02）明确裁决“保留现状：两处成对调用 `assert_boot_windows_addressable`……不引入 `CheckedWindows` 新类型”，理由是“留待出现第三调用者再升级”。R25 收口批却在同一轮把 DESIGN-02 按 `CheckedWindows` 实施了（`loop.md:1394`），没有新的判决行，也没有更新 D-035 的 `implementation_status`。代码改名后文档没有回填，于是 R26 的 FACT-B-01 与 CLAIM-06 抓到的五处旧 API 就是这次静默反转的下游。判决账的意义是“用户裁决不得被覆盖”，这里发生的是“实现覆盖了裁决”，而且没有人记录。R26 的 `自引入 2` 很可能就包含这一条，但台账没有点名。

**机械门比规则文本松。** R-21 要求读者与设计行写 `CLOSED` 或 `STILL-BROKEN`，`COLD_READ_TOKEN_RE` 只要求出现“冷读”（`tools/eval-trace-check.py:739`）；`②` 的检查只要求出现“用户批准”与日期，看不出“代理裁决”（`:1106`、`:1346`）。规则想要的是判决与主体，门检查的是关键词。R26 的两处主要问题正好从这个缝里过去。

**设计快照没有门。** 见第六节第 9 问。

## 八、BLIND-SPOT-DELTA

- 新增盲区 B-R26-01：**设计合同免检**。`.design/*.md` 是评审输入，不是评审对象；设计快照与文档、代码的三方一致性没有机械门，也没有角色负责。证据：`.design/01-design.v3.md:8` 的 R26 取代节是 REFUTE 顺手发现的，此前 R23 到 R25 三轮未发现。
- 新增盲区 B-R26-02：**关键词门替代判决门**。`COLD_READ_TOKEN_RE` 接受“冷读”二字，`②` 检查接受“用户批准”四字；规则文本要求的是 `CLOSED`/`STILL-BROKEN` 判决与真实批准主体。证据：`tools/eval-trace-check.py:739`、`:1106`、`:1346`，以及 R26 的 37 条“冷读确认”与 11 条“用户批准（代理裁决）”全部通过机械门。
- 新增盲区 B-R26-03：**多子项发现被单行吞掉**。`CLAIM-06` 的四个子项压成一行，机械门只查 ID 覆盖，查不出子项缺失。证据：`refute.md:105-108` 与 `defect-ledger.md:1909` 的对比。
- 关闭盲区：R25 的“模板复验”盲区在 R26 关闭。`--audit-templates` 对 R26 零命中，37 条可修行全部有独立文字。
- 仍 OPEN：R25 的“同 agent 冷读不等于异构评审”仍 OPEN。R26 的 37 条冷读全部是主 agent 自述，没有独立冷读文件。
- 仍 OPEN：R25 的“③ 延期桶改名为 ②”风险仍 OPEN。V2.3 删掉了 ③，R26 用 `②` 承接了 11 条本应 `⑥` 的设计项，形态变了，机制没变。

## 九、建议变更

每条给案例 ID、目标文件、期望效果、回归风险、替代或合并的旧装置。

1. **案例 CLAIM-06、DESIGN-D2-01..12。目标文件 `prompt/review-rules/review-evals.md` §4.1 与 `tools/eval-trace-check.py`。** 把“P-DESIGN 可实施项未实施不得记 ②”从文字变成机械检查：`②` 行的 `处置` 若同时含 `DESIGN` 或 `design-d2` 且不含 `cross-crate`，判 FAIL；`②` 行必须带 `decision_id`，且该 ID 能在 `DECISIONS.md` 找到八字段行。期望效果：`②` 只能承接真正跨 crate 或经用户裁决的项。回归风险：历史轮次的 `②` 行没有 `decision_id`，需要给 R26 之前的历史行豁免。替代或合并：合并 V3.0 的 R-21 关键词检查，不再新增独立门。
2. **案例 R26 的 37 条“冷读确认”。目标文件 `tools/eval-trace-check.py` 的 `COLD_READ_TOKEN_RE`。** 把正则收紧为 `CLOSED|STILL-BROKEN`，并要求同轮存在独立的冷读文件（例如 `tmp/review-eval/<stage>/<doc>/certify/round<N>-cold-read.md`）。期望效果：冷读从自述变成可查的回执。回归风险：历史轮次会大面积 FAIL，需要 `--round` 只查当前轮。替代或合并：替代当前只认“冷读”二字的宽松正则。
3. **案例 CLAIM-02/03。目标文件 `prompt/review-rules/review-process.md` 的 Step 0 或 `prompt/review-rules/review-panel.md`。** 增加“设计快照三方一致”检查项：面板开跑前，主 agent 必须核对 `.design/*.md` 的每条决策与文档、代码是否一致，不一致的要么更新快照，要么在快照里写取代节。期望效果：设计合同不再免检。回归风险：设计快照数量多，逐条核对成本高；可以先只查 `01-design.v3` 这类当前生效快照。替代或合并：并入 Step 0 硬阻断预检，不新增独立角色。
4. **案例 `CLAIM-06`、`RD-R26-10`。目标文件 `prompt/review-rules/review-panel.md` §5。** 要求面板的每条 `FINDING` 只能有一个根因；含多个子项的发现必须拆成多条，或在 `问题` 字段用编号列出子项，主 agent 归因时逐子项建行。期望效果：机械门能按子项核对覆盖。回归风险：面板条目数会增加，读者角色的 20% 抽样成本上升。替代或合并：替代当前“一条 FINDING 一个 ID”的宽松约定。

## 十、局限声明

**同 agent 验证 + 已重放命令。** 本次审计由与被审轮次同一模型的冷启动子 agent 完成，共享模型级盲区，不能替代异构评审。下述命令在本仓当前工作树上实际执行过，输出已写入本报告；未执行的检查逐项标注。

已重放的命令与读数：

```
python3 tools/eval-trace-check.py <run-dir> --round R26
  → PASS 9 / FAIL 1（round-closure），退出码 1
python3 tools/eval-trace-check.py <run-dir> --round R26 --audit-templates
  → 21 条 FAIL 全在 R3/R15/R16/R24/R25，R26 零命中
rg -n "assert_boot_windows_addressable" os
  → 只有 os/kernel/src/lib.rs:903 的注释
rg -c "assert_boot_windows_addressable" rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
  → 0
grep -n "fn store_kernel_info" os/kernel/src/lib.rs
  → 1441: pub fn store_kernel_info(kernel_info: &KernelInfo) -> &'static KernelInfo
grep -n "ptr::copy" os/kernel/src/lib.rs
  → 1436、1494（另有 1425/1433/1453/1490 的注释）
33 条文档旧串重放（按台账复验列）
  → 32 条命中，1 条（RD-R26-26）记录串与正文不符
docker run --rm -v "$PWD:/work" -w /work/os -m 2g minix-ci:1.94 \
  cargo test -j 1 -p minix-kernel --features mock
  → 865 passed; 0 failed; 8 ignored
wc -l 与 sha256sum rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md
  → 3519 行 / 21f83af80ea1337cd190c4a1dda3287f7a186704cad34097951fa1ca52935e88
git log -5 --oneline 与 git status --porcelain
  → HEAD 3f0a466ed；R26 的文档、台账、loop、metrics、代码全部未提交
```

未独立验证的项：

- 文档五门（anchor、doc-code-map、style、ref、structure、density、citation）没有重跑。它们属于内容正确性验证，不是本次流程评估的职责；`loop.md:1474` 的读数按“未独立验证”记录。
- QEMU 六门没有重跑，也没有日志可查。这是第三节记录的 Gate 证据缺口，不是我的验证结论。
- boot-shim、minix-boot、minix-types、minix-vm、minix-arch 的宿主测试没有重跑。我只重跑了 `minix-kernel --features mock`，因为 ⑥ 的代码改动在 `os/kernel/src/lib.rs`。
- 宿主原生 `cargo test` 与 docker 权威配方的差异：宿主默认 2 MiB 测试线程栈会让 `misc::tests::test_dispatch_trace_getuser_priv_struct` 栈溢出；加大 `RUST_MIN_STACK` 后又在 `proc_table::tests::test_process_misc_flags_clears_sc_defer` 的析构 panic 上中止。docker 配方下 865 通过、0 失败，与台账一致。这个差异记录在此，避免后续读者把宿主读数当成台账错误。

抽样比例与一致性：P0/P1 24/24（100%），P2/P3 7/35（20%），合计 31 条；严格记录一致 27/31 = 87.1%，低于 90%，按规范写 `NOT PASS`。本报告不把“同 agent 评估通过”写成“工作流已被独立证明”。
