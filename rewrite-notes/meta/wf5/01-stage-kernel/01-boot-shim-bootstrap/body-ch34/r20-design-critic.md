<!-- wf5 {"body_sha": "729c01e29671c8bae3fda8a033513e925c6dc5bd62cd78da6b0effea30ec8196", "commit": "fe70978cd5cc57aab610f95d2a250be9e9fc79be", "dispatch": "ses_wf501bootbodych320design586c5ca51182", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/artifact/body-ch34-ba38fa23.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
# design-critic · 01-boot-shim-bootstrap · body-ch34 · r20-533cb9e2

## Findings
- [P3] §3.2 — 「前导空白…在 C 的值里保留」不完全成立：C 只把空格当分隔符并跳过空格，只有 tab/CR/LF 会保留，且可能落在键里（如 `"\tkey=value"` 的键是 `"\tkey"`）而不只在值里。 — 最小修法：改为「非空格前导空白（tab/CR/LF）在 C 的记录里保留，Rust 分词时丢弃」。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单, fact:fact#F1, §3.1, §3.2
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F4, §3.6
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象, fact:fact#F1（P3 记录见 Findings）
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5, §3.2
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单, fact:fact#F5, §3.2
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明, §3.5
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单, §3.1
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量, §3.2
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量, §3.2
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明, §4.1
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明, §3.4
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明, fact:fact#F3
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单, §3.5
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明, fact:fact#F4
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象, §3.7
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明, §3.2
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明, §3.4
- §4.7 OK — outline-ch34:§4.7, code:§Ch4. 衔接声明, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明, §4.1
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明, §3.8

## Probes
- 设计依据核对: 抽查的常量、函数名与测试名（ARENA_CAP/WIRE_SOURCES_END、六个 store 容量、BOOT_PT_BUMP_PAGES=1024、PT_BUMP_PAGES=256、KinfoStruct 32 B、SourceRecord 11 字段、test_load_boot_modules_into_trims_elf_to_file_end 等）都能在冻结代码里找到一一对应。
- 三架构对照: §3.3、§3.4.3、§3.6 的差异叙述都落在「实现各异、语义同一」上，没有只并列三套机制而不说共同语义。
- ARCH 三处一致: 文档里的 [ARCH] 标签与 code:§Ch3. 决策清单 的 P-6/P-7/P-8/P-9、以及代码里的同名 [ARCH] 注释内容一致。
- C 事实抽查: add_memmap 的 4 GiB LIMIT 与独立取整、PG_PAGETABLES=6、earm 24×1 KiB、mb_set_param 的删旧后追加、MAXMEMMAP=40 与 NR_MEMS=16 均与 minix3 源相符。
- 未读懂处: 无。

SUBAGENT WORK END
