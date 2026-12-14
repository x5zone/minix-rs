<!-- wf5 {"body_sha": "99baa5b689ab7e1a9607edf70975185c3c2b54ee5a708084d08e6e2f0ea636fb", "commit": "fc8ec35ec275b4fd3a7654cd90da619af386c715", "dispatch": "ses_wf501bootbodych306refere93dbab973ed9", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/artifact/body-ch34-823c8c83.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/reference.prompt.md": 1.0}, "role": "reference", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — §3.2.2 的十条参数分歧与「C 侧至少四个活读取点」都把 C 行为写成无锚点的裸文字，十条表甚至没有点名对应的 C 函数 `mb_set_param`，参考读者无法从对照表跳到两侧实现核对 — 在 §3.2.2 首段补 `[mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c)` 与 `[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs)` 锚点，并给 `dmp_kernel.c`/`procfs/root.c`/`pci.c` 与 VM 四个读取点各加 `[symbol](path)` — 依据: outline-ch34:§3.2, fact:fact#F1
- [P3] §3.2 — `cttyline`/`cttybaud` 的处置在 §3.2.2 首段与 §3.2.2.1 末段各写一遍，同一结论出现两次 — 删去 §3.2.2 首段那句，只在 §3.2.2.1 的「另外两处」保留 — 依据: outline-ch34:§3.2
- [P3] §4.1 — `BOOT_PT_BUMP_PAGES` 与 `PT_BUMP_PAGES` 只给数值 1024/256，没有定义处锚点，速查预算常量时只能全仓搜索 — 分别补 `[BOOT_PT_BUMP_PAGES](os/boot-shim/src/lib.rs)`、`[PT_BUMP_PAGES](os/kernel-image/src/bootface_common.rs)` — 依据: outline-ch34:§4.1
- [P3] §4.3 — 「越界段与低于 `buf_base` 的段各有夹具」没有夹具名，参考读者无法直接定位用例 — 写出 `test_load_segments_into_buffer_too_small_writes_nothing` 与 `test_load_segments_into_buffer_skips_segments_below_the_base` 两个名字 — 依据: outline-ch34:§4.3
- [P3] §4.7 — C 函数列的 `multiboot_init`/`pre_init`/`get_parameters` 等没有 C 源链接，对照表只有 Rust 列可跳 — 给 C 列各锚到 `minix3/minix/kernel/...` 的对应文件 — 依据: outline-ch34:§4.7, fact:fact#F1

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch1. 核心抽象；章首段把四个问题、三个接收对象与两类 I1–I4 的编号分界说清。
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4；Multiboot/bootargs 边界与架构层/通用层分工可查。
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5；两表语义、`SourceRecord` 11 字段与 authority 过滤可查。
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单；bump 换手与 `free_upper_idx` 退场可查。
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单；`FileLoader`/`FileBytes` 与依赖方向可查。
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单、fact:fact#F3；五条路径与 3+2 分组可查。
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量；门链表与失败类可查。
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量；四类反例与本章小结可查。
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明；章首给出阅读顺序与三个实现助手释义。
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明；入口表、寄存器约定与 Step 0–4 可查。
- §4.2 OK — 对照 outline-ch34:§4.2；九动作表、五步判定与两道内联闸可查。
- §4.3 OK — 对照 outline-ch34:§4.3、fact:fact#F1；共用 loader 流程与生产/测试装载分界可查。
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A、code:§Ch4. 衔接声明；四步准备段与覆盖表可查。
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象；发送视图、字段来源与接收构造可查。
- §4.5 OK — 对照 outline-ch34:§4.5；六个 store、名字池与容量依据在一张表内可查。
- §4.6 OK — 对照 outline-ch34:§4.6；arena 生命周期合同与运行期字段偏移可查。
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1；C 函数落点与判定图例可查。
- §4.8 OK — 对照 outline-ch34:§4.8；DM 保证边界与两条路径链可查。
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明；归章判据与三条内部边界可查。

## Probes
- 缺数字: §4.3「越界段与低于 `buf_base` 的段各有夹具」未给夹具名，实际是 `test_load_segments_into_buffer_too_small_writes_nothing` 与 `test_load_segments_into_buffer_skips_segments_below_the_base`。
- 回读: §4.5 六个落地区的容量要回读 §3.2.3.1 才能对上 wire 分区；§3.7 的门链要回读 §4.4.1 才补全窗口上限与 strict 模块名核对。
- 速查项: 一条路径的接线状态、入口与 store 入口分居 §3.1.1、§3.6、§4.1 三张表，没有单行汇总。
- 结构判定: Ch3 用一个 §3.2 挂五个 #### 子节，按标题跳查可行；Ch4 的入口表与九动作表分工清楚，未读到必须从头重读的节。
- 可删句: §3.2.2 首段的 `cttyline`/`cttybaud` 句与 §3.2.2.1 末段重复。

SUBAGENT WORK END
