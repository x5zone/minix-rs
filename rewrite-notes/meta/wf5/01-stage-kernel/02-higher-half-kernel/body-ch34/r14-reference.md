<!-- wf5 {"body_sha": "f04e99d512536cdbb8e4c02219a9e7969456624cf6456212dac8c08a22b6f572", "commit": "276cec058ebc5dcee39ff23e5a1cc20ce5b0607b", "dispatch": "ses_wf502highebodych314referea588d068b094", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r14-7566b399/artifact/body-ch34-8cb8e6ec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r14-7566b399/reference.prompt.md": 1.0}, "role": "reference", "round": "r14", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings

- [P3] §3.0 — 缩写表把 `RamAuthority` 的定义节写成 §3.7/§4.5，但 §3.7 全节没有出现它（全章只在 §4.1 的 `KERNEL_ENTRY_ANCHOR` 签名与 §4.5 的自引导调用里命中） — 定义节改为 §4.1/§4.5。
- [P3] §4 — 章首段把调用顺序写成「装载、建根、校验、进入高半」，但直核路径是 `arch_boot_finish` 先校验、`arch_boot_impl` 再建根（§4.5 路径块），只有 v1 路径才是建根在校验之前，且换栈跳转没有出现在这句里 — 删去统一顺序、改为指向 §4.6 的阶段表，或按两条路径分别写。
- [P3] §4.3 — `BOOT_IDENTITY_MAP_END` 的唯一权威锚点写成 [`minix-arch`](os/arch/src/lib.rs)：可见文本是 crate 名而不是符号名，点进去落在 crate 根文件，参考读者还要再搜常量 — 改成 [`BOOT_IDENTITY_MAP_END`](os/arch/src/lib.rs)。
- [P3] §4.5 — §4.5.1 里「构建形态的落点见本节上表」的「上表」有两张候选（「架构 × 链」交接表与 riscv64 产物表），读者无法确定该查哪张 — 点名其中一张，例如「见本节『架构 × 链』表」。

## Verdicts

- §3 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, fact:fact#F1
- §小结 OK — outline-ch34:§构件声明, code:§Ch3. 决策清单
- §术语 OK — outline-ch34:§构件声明, code:§Ch3. 决策清单
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）, §4
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch2. 四条不变量
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch3. 决策清单
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch2. 四条不变量
- §小结 OK — code:§Ch4. 衔接声明
- §术语 OK — code:§Ch4. 衔接声明

## Probes

- 缺数字: §3.0 缩写表未收 J1–J4：四条不变量在本切片只有落点（§3.1/§3.3/§3.5/§3.6/§3.8），没有各自的定义句；定义在同篇 §1.2，表里缺一条指针。
- 回读: §3.4 的「见下文 2 MiB 分支的注释」实际要回到上方代码摘录才能对号，「下文」方向相反。
- 回读: §3.7 的前置条件按「第 1、2、5 行」引用，但表行没有编号，读者要自己数。
- 回读: §4.3 的「因果见本节『两处实现约束』」在引用处四十多行之后才出现，前后要跳两次。
- 结构判定: §3/§4 的标题层级与全篇目录一致（§3.0–§3.8、§4.0–§4.6，章末小结/术语与 §失败现场 同级）。

SUBAGENT WORK END
