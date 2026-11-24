# D01 未收敛报告（D-123/D-124 定向修复后）

DOC: 01-boot-shim-bootstrap.md
DOC-SHA256: fc18ff08e0a63fbfced707c7fc1363a41794b58d1bf9f61bb1dfc9d74f319c9e
STATUS: NOT CONVERGING
DATE: 2026-11-25

## 结论

D-123 的 Ch3 结构重写与 D-124 的 Ch1 定向事实修正都已完成，原先的阻断有所改善；但章级六视角仍未建立 6/6，不能更新冻结、不能进入确认轮、不能宣告 `CONVERGED`。D-123/D-124 已用尽，不再开第三次 exception。

## 已完成的修复

- Ch3：重写 §3.0 入口，只保留“五条生产腿 = 三跨 + 两直核”一个计数；在章首先定义 `BootReport`、`BootStorage`、wire、arena、`KernelInfo`、`land_and_store`；补“五行主线”；重写失败对照与最小示例；把 3.2.1 拆成五个 `#####` 子节；修正 `land_and_store` 与 `kind` 的口径；把 Ch3 的源码链接统一为 `[full/path:symbol](full/path)`；修正列指针、三个“5”的对账、manifest 行数与“三个基址/两条基址”。
- Ch1：按 D-124 定向修 1.1/1.2/1.5/1.6：I1 改为“发送侧地址可作临时定位符、复制完成后不得再解引用，物理/虚拟失败面不同”；角色按 C x86 / C ARM / Rust 路径分记；镜像位置分 C 侧链接布局与 Rust 跨镜像记录字段；删掉 Ch1 的 `BootReport`、`wire`、`kern_*`、`reserved_regions`、`setup_mbi`、`E820`、`cut_memmap` 等实现标识符，恢复 Ch1 抽象级契约；统一“发布/交接时序”定义。
- 最后一项：把 Ch3 的六个关键名字从 §3.0 移到 §3.1，N.0 只剩问题入口与前置概念，`tutorial-rubric-check` 与 `chapter-contract-check` 仍 PASS；但这次移动后的最终切片没有再次跑六视角。
- 机械门：`chapter-contract-check` 对 Ch1/Ch3 均 PASS；`doc-publication-check`、`tutorial-rubric-check`、`doc-ref-check`、`doc-structure-check`、`anchor-resolve` 全绿。

## 仍未建立的部分

- Ch1 的六份报告已在最终切片 c94a8db8 上全部 `HARD-REJECTIONS: 0`，Ch1 达到 6/6。
- Ch3 的 instructional 已在 4911fffa 上重跑，`HARD-REJECTIONS: 0`；但随后的单元复审又发现 3.5 的真实事实错误：发送侧 `run_self_boot` 的流程清单里写了“`KernelInfo` 组装”，与“发送侧只构造 `BootReport`、接收侧构造 `KernelInfo`”相反。该句已在 fc18ff08 上改为“`BootReport` 组装；`KernelInfo` 由随后的 `arch_boot` 在接收侧构造”。因此 Ch3 的六份报告仍绑定在修复前切片上，最终 6/6 未建立。
- 当前 `review-units.py stats`：`frozen=50/63`、`t1_pending=0`、`t2_pending=11`、`t3=FAIL`。Ch1/Ch3 的 13 个受影响单元已按正文变化解冻，等待新的单元级复核。
- `CHAPTER-FREEZE.md` 没有更新为当前正文的冻结凭证。
- 没有 `chapter-review`、`summary-faithful`、`chapter-freeze` 事件覆盖当前正文。
- 没有开始确认轮，没有 `confirmation` 事件，没有 `gate --pass`。

## 为什么不继续

- D-123 与 D-124 分别只授权一次 Ch3 结构重写与 Ch1 定向事实修正；两者都已使用。再开一轮就是第三次 exception，规则不允许。
- 章级六视角的最后一轮在 D-123/D-124 授权范围内已经做了两次：第一次暴露 Ch3 初学者阻断，第二次暴露 Ch1 理论事实阻断，第三次又暴露编辑器阻断。每次修复都引入新的复核面；继续在同一个篇上打补丁，成本已经超过“整节重写”的边界，且没有收敛证据。
- 按 V3.8，修改轮达到上限仍未收敛时只能记 `NOT CONVERGING`，不能用新的局部补丁无限延长。

## 当前状态

- 正文 sha256：`fc18ff08e0a63fbfced707c7fc1363a41794b58d1bf9f61bb1dfc9d74f319c9e`，2063 行。
- 单元账户：50/63 冻结，13 个 Ch1/Ch3 单元待复核。
- 章级：未冻结，未确认，未 gate。
- 机械门全绿，但机械门不等于章级 6/6。

## 建议

1. **接受 `NOT CONVERGING`**：D01 停在当前状态，D02 继续 `BLOCKED`；不再用 exception 延长。
2. 或由作者另立一次**专门的编辑/契约收口批**（只处理六视角剩余的 HARD 与确认轮，不再改教学结构）；该批需要新的明确授权与新的轮次预算。

在上述裁决之前，不修改 `minix3/`、02/03 stage，不新增 defer，不把未修项塞进 `STOPPED-LIST`。

## 证据

- 机械门：`chapter-contract-check.py`（Ch1/Ch3 PASS）、`doc-publication-check.py --gate`、`tutorial-rubric-check.py`、`doc-ref-check.sh`、`doc-structure-check.py`、`anchor-resolve.sh --check`。
- 六视角报告：`.../v312/chapters/ch1/`、`.../v312/chapters/ch3/`（含 editor/g18 的 HARD 报告与后续机械修复记录）。
- 单元账户：`rewrite-notes/meta/review/state/01-stage-kernel/01-boot-shim-bootstrap.yaml`。
- 事件账本：`rewrite-notes/meta/review/events.csv`。
- D-123/D-124：`rewrite-notes/meta/coordination/review-eval/DECISIONS.md`。
