DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3
VERDICT: DEFICIENT

核对对象：`ch3-summary.md` 的 2026-11-25 01:51:27 版本（17492 B）。摘要第 3 行 INPUT-SHA256 与切片一致（`sha256sum` = `e9f24e0609f67911648256b035481c27ce2646a4c087133764292208d325a8f1a`），说明摘要针对本切片；锚点绝大多数精确到行，但有一处会误导下游的计数错误，以及一处未进下游边界的未决判据，故判 DEFICIENT。

## 阻断项一（错误）：摘要第 49 行少算一次 `PT_ALLOC` 注册

- 摘要第 49 行：「换手由一次 bump 池初始化、两次 `PT_ALLOC` 注册（shim 与接收镜像各一份，经 `is_registered()` 守卫）与一次 VM `PT_FREE` 归还钩子注册组成」。
- 切片第 339 行：「换手由一次初始化、三次 `PT_ALLOC` 注册与一次 VM `PT_FREE` 归还钩子注册组成」。
- 切片第 345 行（「VM 初始化」一行）的代码同时含 `register(crate::alloc_page::vm_pt_alloc)` 与 `register_free(crate::alloc_page::vm_pt_free)`；第 347 行也明确「Rust 的注册槽同时服务内核自举页表（`boot_pt_alloc`）与 VM 页表（`vm_pt_alloc`）」。
- 影响：摘要漏掉 VM 侧 `vm_pt_alloc` 的注册，等于把换手说成「shim 与接收镜像各注册一次」，下游会误以为 VM 启动后页表页仍由 boot bump 分配器提供，与换手终态相反；摘要第 84 行「注册槽加 bump 分配器」也因此不完整。
- 最小修法（只改摘要第 49 行，不动章节）：「换手由一次 bump 池初始化、三次 `PT_ALLOC` 注册（shim 与接收镜像各一份，经 `is_registered()` 守卫；VM 侧 `vm_pt_alloc` 一次）与一次 VM `PT_FREE` 归还钩子注册组成」。

## 阻断项二（缺失，下游边界）：§3.2.4 的未决机制与 §5.3 交接未进摘要

- 切片第 269 行把深拷结论标为 `[预防性不变量]`，第 271 行写明两条机制候选（页表不重放 / 复用清零）「两者都未排除（`[观测]`；结论见 §5.3）」，且 `test-kernel-map` 的 N-5 探针是 print-only、不参与 PASS 判据。
- 摘要第 33 行只保留真机读数与后果；第 86–89 行的「下游可依赖的边界」也没有 §5.3。下游第 5 章作者拿不到这个明确委派的判据，且会以为机制已定。
- 最小修法：在「下游可依赖的边界」补一条：「深拷不变量只有真机读数支撑；页表不重放与复用清零两条机制候选都未排除，N-5 探针为 print-only，结论由 §5.3 给（§3.2.4，第 269–271 行）」。

## 次要缺口（建议一并补，不单独据此定级）

- 第 495 行 `new_from_page(root_page, channel: PteChannel)` 的三通道（`Identity`/`KernelDm`/`VmDm`）是页表写入口的设计契约，摘要未提。建议在 §3.6 段或边界段加一句。
- 第 88 行的锚点 `ch3-5fc84ca3.md:582` 只支撑 I1 宿主证据；「I1–I4 宿主证据、各腿门脚本」还应补第 541 行（§5.1 的 I4 行）与第 535 行（真机门链成员以 §5.4 为权威）。

## 已核对且一致的主要项（抽样）

- 第 15 行五条生产腿与三形态；第 55–59 行接线状态表；第 523 行计数换算基准。
- 第 85、100 行字段计数链与 v10 wire 后果（160→128、20×72=1440、2144→3584、9→10）。
- 第 227、252–261 行信封 128 B、分区偏移、`WIRE_END=7872`、`WIRE_SOURCES_END=29184`、`ARENA_CAP=32768`。
- 第 315 行 7→8 释放 16+8=24 B、信封 184→160。
- 第 560–561 行逐腿门链顺序；第 565 行五类错误落点。

## Replay

1. `cd /home/xzhao/github/minix-rs && rg -n 'PT_ALLOC|register_free|vm_pt_alloc|vm_pt_free' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-5fc84ca3.md`
   输出含第 339 行「三次 `PT_ALLOC` 注册」与第 345 行 `register(crate::alloc_page::vm_pt_alloc)` / `register_free(crate::alloc_page::vm_pt_free)`。
2. `cd /home/xzhao/github/minix-rs && rg -n 'PT_ALLOC|PT_FREE' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/summaries/ch3-summary.md`
   输出含摘要第 49 行「两次 `PT_ALLOC` 注册」。
3. `cd /home/xzhao/github/minix-rs && rg -n '结论见 §5.3|N-5|预防性不变量' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-5fc84ca3.md`
   输出含第 269 行 `[预防性不变量]` 与第 271 行「两者都未排除（`[观测]`；结论见 §5.3）」。
