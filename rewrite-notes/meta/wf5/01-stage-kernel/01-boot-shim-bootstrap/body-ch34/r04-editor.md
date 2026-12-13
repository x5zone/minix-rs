<!-- wf5 {"body_sha": "10582f886d000c16bed96cbcd85bc50685b5d22f49824cf2b5e2beacce18b94d", "commit": "b063e933f5ed5825f115c4178fea4618eef8cd59", "dispatch": "ses_wf501bootbodych304editor0c8ea78dc78e", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/artifact/body-ch34-1dd36563.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/editor.prompt.md": 1.0}, "role": "editor", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.3 — 大纲要求讲 authority 的 wire tag 0/1 与未知值拒绝，正文只给了 0/1 映射，没讲非 0/1 会被 `BadRamAuthority` 整包拒绝。 — 在 `RamAuthority` 段后补一句：接收侧把非 0/1 的 `ram_authority` 当 `BadRamAuthority` 拒绝（fail-closed）。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P2] §4.2 — 九个动作漏了 `preflight_dtb` 一步，也未讲 `load_boot_modules_into`/`find_platform_sources_into`/`collect_param_buf_into` 取数与 `fill_*` 提交的两层关系。 — 动作 8 补 `preflight_dtb`（`NeedBiggerBuffer` 时扩大缓冲重试），表后补一句取数/提交分工。 — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明
- [P3] §3.5 — `（P-6-A）` 是读者无法解析的设计编号。 — 删掉括注，或换成一句普通理由。
- [P3] §4.1 — `落盘入口` 与中文通行的“写入磁盘”同形，表里指的却是 `.bss` 落地区。 — 改为 `落地区入口` 或 `存储入口`。

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 RESOLVED — F-1020918fdce0 — "四个类型不合并：`BootReport` 尚未宣称 RAM 权威，`KernelInfo` 在构造时绑定 `authority`；合并会让 `authority_has_source_record` 退化成自洽检查。"
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 RESOLVED — F-9a785cb126d0 — "**为什么不用 `Cow`**：`Cow` 的 `to_mut`/`make_mut`/`From` 会在调用点把 U-Boot 借用通路静默变成堆拷贝"
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 RESOLVED — F-c4fa5c34ee0c — "U-Boot shim 的准备段在 [os/boot-shim/src/uboot_main.rs:fn uboot_main](os/boot-shim/src/uboot_main.rs) 中按顺序执行：`parse_hex_arg` 解析 argv，`install_dtb_ptr` 装 DTB 指针，`build_shim_table` 自建 MNXBOOT1 表，`install_boot_file_table` 装表地址；argv 缺失、表项路径或槽位越界均在读取前 fail-closed。"
- §4.2 OPEN — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 RESOLVED — F-ee7a0669c67a — "生产/测试段装载分界：`load_segments_into_buffer` 只在测试里编译，生产走 `load_segments_into_phys_memory`；越界段与低于 `buf_base` 的段各有夹具。"
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 可删句: §4.6 第 5 段「没有从内存图切兜底区间的路径，后果是 fail-closed 停机」与 §3.4.2 末段几乎逐字重复，可删 §4.6 那句并回指 §3.4.2。
- 深度判定: Ch3 覆盖设计取舍、Ch4 按五条发送路径落到代码与落地区，除 §3.3/§4.2 两处外未见结构性缺讲。
- 结构判定: Ch3 有失败对照与小结（§3.8）、Ch4 有实现小结（§4.9），两章都未见参考手册化。

SUBAGENT WORK END
