<!-- wf5 {"body_sha": "f2dcc7ae5b92e4d66351612d4803cbd2c25f4e0e75f622408dc03007da92d3f4", "commit": "31628bd1805153724a06db4c8e3a4736f80c19d7", "dispatch": "ses_wf502highescope02scope79ea455a1f9b", "reads": {"prompt/briefs/scope-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/scope/r02-28d01e3e/scope-auditor.prompt.md": 1.0}, "role": "scope-auditor", "round": "r02", "rules": "cfea16e1578182cf", "unit": "scope", "upstream": {}} -->
## Findings
- [P2] scope#本篇主线 — ML-3 把 Direct Map 写进本篇主线，但 C 内核里没有 direct map 概念（`pg_utils.c:267` 的 `pg_map` 是临时窗口），07-cross-space-init 的 ML-3 已认领 `DirectMapArch`，rerank 也把 Direct Map 归跨空间篇（K-109），两篇会重复写。 — 从 ML-3 删掉「Direct Map」，或在排除范围明文写「Direct Map 的运行期消费归 07 篇」并只保留恒等映射与高半的建立。 — 依据: scope#ML-3, scope#排除范围
- [P2] scope#排除范围 — 「进程/调度/IPC 归后续篇」没有指名具体篇目，排除范围不指名去处等于半丢失。 — 改成具体篇目：进程表 06、调度 10/11、IPC 12；尚未建 scope 的篇目用 rerank 编号指代。 — 依据: scope#排除范围

## Verdicts
- pre OK — pre, scope#本篇主线
- scope#本篇主线 OPEN — 依据: scope#ML-3, scope#排除范围
- scope#rerank 来源 OK — pre, scope#本篇主线
- scope#纳入范围 OK — pre, scope#本篇主线
- scope#排除范围 OPEN — 依据: scope#排除范围, pre
- scope#越界检查 OK — pre, scope#本篇主线

## Probes
- 最强边界风险: `kmain` 同时出现在 01、02、03、05 的锚点里；仍成立，因为各篇只认领同一入口的不同切片（01 交接载荷接收、02 跳入与控制流、03 `cstart` 内部、05 三行初始化次序），且 01/03 的排除范围明文把镜像四时刻与高半机制让给 02。
- 双篇同主题: 02#ML-3 的 Direct Map 与 07#ML-3 的 `DirectMapArch` 是唯一的主线主题重叠；07 未列锚点，故不构成同锚点重复，但下游会两边重复写。
- 锚点存在性: `main.c:115 kmain`、`head.S:68 multiboot_init`、`pre_init.c:217 pre_init` 三处均在 minix3 源中定位到。
- rerank 覆盖核对: K-025..K-029（恒等映射/高半/切栈/链接脚本/ELF 装载）归本篇，K-109（Direct Map）归跨空间篇；ML-1、ML-2 与前者相合，ML-3 的 Direct Map 与后者相抵。
- 排除范围: 01 的交接载荷指名；进程/调度/IPC 只写「后续篇」，未指名篇目。
- 越界检查: scope 未写入 Rust 设计取舍或 `[ARCH:]` 条目，只要求三架构语义同一。

SUBAGENT WORK END
