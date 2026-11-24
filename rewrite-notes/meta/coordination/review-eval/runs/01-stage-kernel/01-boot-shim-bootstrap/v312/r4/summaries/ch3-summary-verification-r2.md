DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3
VERDICT: FAITHFUL

核对对象：`ch3-summary.md` 的修订版。摘要第 3 行 INPUT-SHA256 与切片一致（`sha256sum` = `e9f24e0609f67911648256b035481c27ce2646a4c087133764292208d325a8f1a`），说明修订针对本切片。前次两项阻断项均已修复，未引入影响下游的实质错误。

## 前次阻断项一（计数）：已修复

- 摘要第 49 行现为「换手由一次 bump 池初始化、三次 `PT_ALLOC` 注册（shim 与接收镜像各一份，经 `is_registered()` 守卫；VM 侧 `vm_pt_alloc` 一次）与一次 VM `PT_FREE` 归还钩子注册组成」。
- 与切片第 339 行「换手由一次初始化、三次 `PT_ALLOC` 注册与一次 VM `PT_FREE` 归还钩子注册组成」一致；切片第 345 行的代码同时含 `register(crate::alloc_page::vm_pt_alloc)` 与 `register_free(crate::alloc_page::vm_pt_free)`，切片第 347 行也明确注册槽同时服务 `boot_pt_alloc` 与 `vm_pt_alloc`。
- 结论：`vm_pt_alloc` 不再缺席，换手终态（VM 启动后页表页由 VM 自己的分配器提供）不再被误导。

## 前次阻断项二（未决机制边界）：已补

- 摘要第 90 行现为「深拷不变量只有真机读数支撑；页表不重放与复用清零两条机制候选都未排除，N-5 探针为 print-only，结论由第 5 章给（§3.2.4，第 269–271 行）」，位于「下游可依赖的边界」段。
- 与切片第 269 行（`[预防性不变量]` 与两组真机读数）、第 271 行（两条候选「两者都未排除（`[观测]`；结论见 §5.3）」、N-5 为 print-only 不参与 PASS 判据）一致。下游第 5 章作者现在拿得到这条明确委派，不会误以为机制已定。

## 其余抽检（一致，抽样覆盖各节）

- 第 9–12 行：五条生产腿、三形态、§3.1.1 唯一权威表、计数换算基准（切片第 15、55–59、383、523 行）。
- 第 23–28 行：16→13→14→10 字段链、22 为 C 累计退场数、六类台账、v10 四成员删除与 wire 后果 160→128 / 20×72=1440 / 2144→3584（切片第 85、99、100 行）。
- 第 31–32 行：v10 信封 128 B、分区偏移 256/2304/6400/6784/6848/7872、`WIRE_END=7872`、`WIRE_SOURCES_END=29184`、`ARENA_CAP=32768`（切片第 227、250–263 行）。
- 第 46 行：7→8 释放 16 B + `free_upper_idx` 8 B = 24 B、信封 184→160（切片第 315 行）。
- 第 49 行后半：槽为「写一次」、重写是 bug（切片第 347 行）。
- 第 73–76 行：逐腿门链顺序、`check_boot_postconditions` 只剩一条断言、直核可信链断言、五类错误落点（切片第 560–565 行）。
- 第 82 行：`GET_KINFO` 48 B 七字段布局与替代通道（切片第 179–185 行）。
- 第 91 行：`new_from_page(root_page, channel: PteChannel)` 三通道内容与切片第 495 行一致（节号问题见下）。

## 非阻断观察（不影响 FAITHFUL 判级）

- 摘要第 91 行把新补的 `new_from_page` 三通道标为「§3.4.3，第 495 行」，但切片第 495 行位于 §3.6（§3.4.3 的范围是第 356–376 行，§3.6 是第 459–538 行）；行号准确、节号错位，建议改为「§3.6，第 495 行」（同一 `PteChannel` 事实在切片第 509 行另有锚点）。
- 摘要第 88 行「I1–I4 宿主证据」引「§3.8，第 582 行」，而切片第 582 行只提 I1；I4 的 §5.1 委派在切片第 541 行，门链名单权威在切片第 535 行（§5.4）。可补锚，不构成错误。
- 摘要第 49 行的「三次」按切片第 339 行的括号口径适用于跨镜像腿；直核面没有 shim，只有接收镜像的一次注册。摘要未带这个限定语，但已注明「§3.4.2，第 335–347 行」作为细节出处，下游可回查。

## Replay

1. `cd /home/xzhao/github/minix-rs && sha256sum tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-5fc84ca3.md`
   输出：`e9f24e0609f67911648256b035481c27ce2646a4c087133764292208d325a8f1a`，与摘要第 3 行一致。
2. `cd /home/xzhao/github/minix-rs && rg -n 'PT_ALLOC|PT_FREE|vm_pt_alloc' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/summaries/ch3-summary.md`
   输出含第 49 行「三次 `PT_ALLOC` 注册（…；VM 侧 `vm_pt_alloc` 一次）」，前次的「两次」错误已消失。
3. `cd /home/xzhao/github/minix-rs && rg -n '三次 `PT_ALLOC` 注册|三次 PT_ALLOC' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-5fc84ca3.md`
   输出第 339 行，含「三次 `PT_ALLOC` 注册」与随后的「以下按跨镜像腿计」限定。
4. `cd /home/xzhao/github/minix-rs && rg -n 'N-5|未排除|new_from_page' rewrite-notes/meta/coordination/review-eval/runs/01-stage-kernel/01-boot-shim-bootstrap/v312/r4/summaries/ch3-summary.md`
   输出含第 90 行未决边界与第 91 行 `new_from_page` 三通道条目。
5. `cd /home/xzhao/github/minix-rs && rg -n '^### 3\.[4-7]|PteChannel' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-5fc84ca3.md`
   输出显示 §3.6 起于第 459 行、§3.7 起于第 539 行，而 `PteChannel` 见第 495 行——即该行属 §3.6，印证非阻断观察第一条。
