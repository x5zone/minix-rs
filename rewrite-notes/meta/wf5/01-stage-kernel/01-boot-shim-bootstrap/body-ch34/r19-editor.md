<!-- wf5 {"body_sha": "542bb4cb3f2f2306dc8de5dcdd88458bb74141847ebcba7383c7990eaceeee8d", "commit": "9e7859fd7581080b3fe08f2e0c6a3fbe5b36b819", "dispatch": "ses_wf501bootbodych319editorf05fb599bff0", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/artifact/body-ch34-1fd5047d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/editor.prompt.md": 1.0}, "role": "editor", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.4 — 「`freepde_start`的借槽机制」缺一个空格，与全文代码段后留空格的排印不一致。最小修法：改为「`freepde_start` 的借槽机制」。
- [P3] §3.4 — 三处源码链接的可见文本是完整路径加 `fn`（`os/arch/src/arch/pt_alloc.rs:fn register`、`os/arch/src/arch/pt_alloc.rs:fn alloc_pt_page`、`os/kernel/src/boot_alloc.rs:fn alloc`、`os/kernel/src/lib.rs:fn boot_validate_and_prepare`），路径挤进正文且带冒号；同型还出现在 §4.2（`prepare_and_enter_kernel_image`）与 §4.2.1（`adjudicate`/`classify`）。最小修法：可见文本只留符号名、路径只放链接目标，如 `[register](os/arch/src/arch/pt_alloc.rs)`。
- [P3] §3.4 — 括注「（即 wire/`KernelInfo` 侧的 `freepde_start`）」与前文同名重复，没有给出新信息。最小修法：删括注，或写明 C 字段与 wire 字段的关系，而不只是重复名字。
- [P3] §4.1 — 指路成环：「直核面的入口参数见 §4.4 的 `memmap` 行（`a0`/`a1` 的来源在那里给出）」指向 §4.4，而 §4.4 的 `memmap` 行又写「见 §4.1」，两处都没有说明 `a0`/`a1` 由谁给出。最小修法：在本节一句说清来源（OpenSBI 按 RISC-V 启动约定传 boot hart id 与 DTB 地址；aarch64 的 `DTB_PA` 是链接期常量），并删 §4.4 的回指。

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch1. 核心抽象
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4、code:§Ch4. 衔接声明
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 RESOLVED — F-4200bc19334d — "投影与来源审计有三条判据"
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch4. 衔接声明
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch2. 四条不变量
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch3. 决策清单
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §3.5.2 的「复核否定项：`os/kernel/Cargo.toml` 的依赖表里没有 `boot-shim` 与 `uefi`。」与上一条依赖表结论重复，可删。
- 结构判定: 两章各按章型组织（Ch3 设计取舍、Ch4 实现），未把 Ch1 的构件套到 Ch4；构件声明的小结与失败对照逐项落地。

SUBAGENT WORK END
