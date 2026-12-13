<!-- wf5 {"body_sha": "fa1cd4c7afb7e1cdcac0bdd7bc7d3de88933c3e47104b7949ae66a5f9478ec97", "commit": "5c857c65a288cf511c4cf897b5b7d7f6082b6d79", "dispatch": "ses_wf501bootoutline05designa4810882bad5", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r05-143990d3/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r05", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §构件声明 — 构件声明把 Ch3 的决策口径限定在 P-1–P-8（含 P-6-A/P-6-B），但冻结设计的 decision 表还有 P-9（模块长度裁到最后一个 PT_LOAD 文件末，C 报整个模块文件跨度），大纲全篇没有 P-9 的落点，Ch3/Ch4 会漏掉这条可观察的 C/Rust 差异。 — 第 3 行术语口径与 Ch3 小结两处改成 P-1–P-9，并在 §3.5 或 §4.2 ⑤ 补 P-9 的决策、[ARCH] 标签与 `load_boot_modules_into` 锚点。 — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- [P1] §3.2 — 字段台账把小节里的 `memmap`/`module_list`/`param_buf`/`bootstrap_*` 去向写成 GET_IMAGE/GET_MONPARAMS/GET_KMESSAGES，但源码里 GET_IMAGE 返回 `image[]`（boot_procs 与模块位置）、GET_MONPARAMS 返回 `param_buf`、GET_KMESSAGES 返回 kmess 环，三者都不提供 `memmap`；`bootstrap_*` 在 Rust 的 `KernelInfo` 里根本没有字段（C 的回收路径在 Rust 退场）。 — 把这句改成逐字段去向：`param_buf`→GET_MONPARAMS、模块位置/名字→GET_IMAGE、`kmessages`→GET_KMESSAGES；`memmap` 留内核内部（`vm_handoff`）、`bootstrap_*` 写「退场」。 — 依据: code:§Ch3. 决策清单, fact:fact#F1
- [P2] §3.2 — 十条可观察分歧里的「空值」在 C `mb_set_param` 与 `normalize_param_buf` 两边都不是分歧（两边都接受并写出 `key=`）；真正的分歧是「空键」（C 接受 `=value`，Rust 以 `position('=') > 0` 拒绝）。 — 把「空值」改成「空键」并给出 C/Rust 行为对；若原意是 `cttybaud` 空值走 `atoi("")`，则并入上一条「去专用字段」。 — 依据: code:§Ch3. 决策清单
- [P2] §3.5 — 设计 P-6-A 的「保留显式 `FileBytes`、不换 `Cow`」及其否决理由没有进本节：本节只问「所有权策略由谁决定」，读者学不到为什么不用 `Cow`（`to_mut`/`make_mut`/`From` 会让 U-Boot 借用通路静默变成堆拷贝）。 — 在 §3.5 讲什么/教学要点补 P-6-A 的备选方案与否决理由（锚 `FileBytes`），并把「能说明为什么保留显式载体」写进学会什么。 — 依据: code:§Ch3. 决策清单
- [P2] §4.6 — 本节只写接收侧（`BUMP_NEXT` 固定偏移、`resume_boot_pt_alloc` 续游标），没有写发送侧在哪里把这四个 runtime 标量写进 wire；设计 Ch4 点名的交付点 `enter_kernel_image_v1`（内部经 `patch_runtime_fields_in` 写 `root_page`/`bump_base`/`bump_next`/`bump_end` 并建 bootstrap root）在全篇没有锚点。 — 在 §4.6 的代码锚点加 `os/kernel/src/lib.rs:enter_kernel_image_v1` 与 `os/libs/minix-boot/src/handoff_v1_write.rs:patch_runtime_fields_in`，并在讲什么/教学要点补一句发送侧写入点（§4.2 ⑨ 可顺带点名）。 — 依据: code:§Ch4. 衔接声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F4
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.1 OK — 对照 code:§Ch3. 决策清单, fact:fact#F4, fact:fact#F1
- §3.2 OPEN — 依据: code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — 对照 code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OK — 对照 code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OPEN — 依据: code:§Ch3. 决策清单
- §3.6 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.7 OK — 对照 code:§Ch2. 四条不变量, fact:fact#F2
- §3.8 OK — 对照 code:§Ch2. 四条不变量, code:§Ch1. 核心抽象
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- §4.1 OK — 对照 code:§Ch4. 衔接声明, code:§Ch2. 四条不变量
- §4.2 OK — 对照 code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- §4.3 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.4 OK — 对照 code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §4.5 OK — 对照 code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §4.6 OPEN — 依据: code:§Ch4. 衔接声明
- §4.7 OK — 对照 code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F2
- §4.8 OK — 对照 code:§Ch4. 衔接声明
- §4.9 OK — 对照 code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明

## Probes
- 结构判定: 全篇按「本质→构件声明→Ch3 决策→Ch4 实现→审查」组织，失败对照只在 Ch3.8，Ch4 不重复，节序与设计 Ch1–Ch4 的抽象→不变量→决策→衔接一致。
- 回读: §3.7 的门链与 D-I4 四段逐条对位；§4.2 的九个动作与 `prepare_and_enter_kernel_image` 的实际顺序（ELF→span→root/bump→段拷贝→模块→平台/参数→arena→EBS→后置校验）一致。
- 锚点核对: §3.2、§3.3、§4.5、§4.6 的符号在 os/ 中均可定位（`KinfoStruct`、`SourceRecord`、六个 landing store、`BUMP_NEXT`）。
- 未读懂处: 无；§3.4 的 bump 换手与 §4.6 的 arena 落点靠「机制对象不进 wire、标量进 wire」可以闭合。
- 可删句: 无；P-7 与十条参数分歧各自承担字段台账与参数规约两个不同教学点。

SUBAGENT WORK END
