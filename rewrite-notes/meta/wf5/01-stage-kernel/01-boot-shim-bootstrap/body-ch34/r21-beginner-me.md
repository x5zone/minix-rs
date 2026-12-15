<!-- wf5 {"body_sha": "c2754a1c52a34e1964a222f5982a714db69276f0bd985cad9d22d7c1b5cee0e4", "commit": "89a4bd4d4b8043bb29695dfa0bae03a458cc6b73", "dispatch": "ses_wf501bootbodych321beginnc561c53d6277", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
- [P3] §3.2 — 「本篇不带限定词的 `v9`/`v10` 一律指 wire 信封版本」里的 `v9` 在本篇从未出现，读者会以为漏读了一节。最小修法：删去 `v9` 只留 `v10`，或写明 `v9` 出现在哪一章。
- [P3] §3.2 — `conventional` 首次出现（§3.2.4 的 `res=127 zeroed=127` 段）以及 §3.3 的多处使用都没有行内解释，初学者不知道它就是固件声明的可用 RAM。最小修法：首次出现处写「conventional（固件声明的可用 RAM）」。
- [P3] §3.4 — §3.4.3 的「PATCH 载荷也不带槽号」里 `PATCH` 在本篇没有定义（后文只有 `patch_runtime_fields_in`）。最小修法：改成「运行期补写的信封字段（`root_page` 与 bump 三件套，见 §3.2.3.1）也不带槽号」。
- [P3] §3.4 — §3.4.1「VMA=LMA 的 QEMU 测试内核同样如此」的「同样如此」可指前句的链接布局，也可指冒号后的结论；按前者读会得到「VMA=LMA 却全在高半」的矛盾。最小修法：写成「VMA=LMA 的 QEMU 测试内核同样不存在这样的内核段」。
- [P3] §4.5 — 「`MEMMAP_REGION_STORE_LEN = 128` 直接定义在 `MEMMAP_REGION_STORE_LEN`」是同义自指，读不出本意。最小修法：改为「128 是直接给定的常量，定义在 [globals.rs](os/kernel/src/globals.rs)」。

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单、fact:fact#F1
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch1. 核心抽象
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch2. 四条不变量
- §3.5 OK — 对照 outline-ch34:§3.5
- §3.6 OK — 对照 outline-ch34:§3.6
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6
- §4.7 OK — 对照 outline-ch34:§Ch4 大纲（实现）、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§Ch4 大纲（实现）
- §4.9 OK — 对照 outline-ch34:§Ch4 大纲（实现）

## Probes
- 未读懂处: §3.4.3 `PATCH 载荷` 未定义，无法确定它指运行期字段补写还是另一份载荷。
- 回读: §4.5 容量依据段，`MEMMAP_REGION_STORE_LEN = 128 直接定义在 MEMMAP_REGION_STORE_LEN` 须回读两次才能猜出本意。

SUBAGENT WORK END
