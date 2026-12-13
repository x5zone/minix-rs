<!-- wf5 {"body_sha": "8542b3a2aeb040d6dbcd6c5802385b6c246aa24a03dbb1854a2a9be7f370250e", "commit": "b063e933f5ed5825f115c4178fea4618eef8cd59", "dispatch": "ses_wf501bootbodych304instru4d6b008fd5fc", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/artifact/body-ch34-1dd36563.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §4.1 — 「落盘入口」这一列名与全文的「落地区」「落点」指同一件事却换了名字，而且「落盘」在中文里读作写磁盘，该列的值实际是写内核 `.bss` 的 `store_boot_report`/`store_kernel_info`。 — 最小修法：把列名与正文两处「落盘入口」改成「落地区入口」或「落点」。
- [P3] §4.1 — 「直核面的入口参数见 §3.6 与 §4.4」的回指在 §3.6 压缩后不再落位：§3.6 只剩路径分组，DTB `/chosen` 表址通道与 a2 通道退役的说明全文没有落点。 — 最小修法：回指改为 §4.3A/§4.4，或在 §4.3A 的 `fdt_table_pa`/`select_boot_table` 处补一句表址来源（`opensbi,boot-file-table`；a2 不再使用）。
- [P3] §3.5 — §3.5.1 新增段带入三个没有落点的名字：`P-6-A` 是设计文档内部编号，`PlacementPool` 首次出现既无定义也无代码锚点，同一 backing 概念在本段写作「背衬」而全文其余处写作 `backing`。 — 最小修法：删编号括注，给 `PlacementPool` 一句定义或锚点，并统一用 `backing`（或统一译名）。

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch2. 四条不变量
- §3.3 RESOLVED — F-a2f4e2cb17c0 — "覆盖审计是设计侧 I2 的判据，且审计与投影同一取整：声明保留向外取整到整页，固件前缀保留 `push_span` 的内向取整，再逐段链接。"
- §3.3 RESOLVED — F-e1b4fa3d7f1e — "另一条三架构差异是地址上限：C 的 i386/earm 两个 32 位端口用 `LIMIT 0xFFFFF000` 截在 4 GiB，Rust 三架构保留 4 GiB 以上；两边实现各异，语义同一。"
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 RESOLVED — F-f4cca327416b — "**为什么不用 `Cow`**：`Cow` 的 `to_mut`/`make_mut`/`From` 会在调用点把 U-Boot 借用通路静默变成堆拷贝；`FileBytes` 没有变异 API，“借用期背衬不得覆盖”与“UEFI 必读进堆”两条合同只在构造点可见（P-6-A）。"
- §3.6 RESOLVED — F-8b59d5b37a15 — "三条 v1 路径的发送侧复用同一个公开入口 `enter_kernel_image_v1`；直核面与 U-Boot shim 的入口、自建表与 `medany` 细节分别见 §4.1、§4.3A 与 §4.6，本节不重列。"
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 RESOLVED — F-6288306cec27 — "U-Boot shim 的准备段在 [os/boot-shim/src/uboot_main.rs:fn uboot_main](os/boot-shim/src/uboot_main.rs) 中按顺序执行：`parse_hex_arg` 解析 argv，`install_dtb_ptr` 装 DTB 指针，`build_shim_table` 自建 MNXBOOT1 表，`install_boot_file_table` 装表地址"
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 RESOLVED — F-04c019cb5963 — "取件的共用部分在 [loader.rs](os/boot-shim/src/loader.rs) 的 `load_kernel_with_loader_gated`"
- §4.3 RESOLVED — F-d906f8735c3c — "生产/测试段装载分界：`load_segments_into_buffer` 只在测试里编译，生产走 `load_segments_into_phys_memory`；越界段与低于 `buf_base` 的段各有夹具。"
- §4.3 RESOLVED — F-f2031cedf05b — "两种 `FileLoader` 实现与 `FileBytes` 的差异、U-Boot 表构建的细节在 §3.5.1 已给出；本节只保留共用 loader 的装载行为与生产/测试入口。"
- §4.3A OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 未落地前置: §4.1 的 `uboot_main` 准备段里，`MNXBOOT1` 首次出现没有定义（它是 `BootFileTable` 的魔数标识），读者要等到 §4.3A 的覆盖表或 §3.5.1 的 `build_shim_table` 段才有上下文。
- 结构判定: 全章按五条路径 → 两种接收面 → 六个落地区 → 换手的顺序推进；§4.3A 位于 §4.3 与 §4.4 之间，几何 → 摆件 → 填表 → 发布的顺序与大纲一致。
- 未读懂处: 无（一次通读，没有需要回读的段落）。

SUBAGENT WORK END
