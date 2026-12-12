<!-- wf5 {"body_sha": "caf263ace944a85c9797984140384f6fa7932c66060436eb9e2aa279cdd29224", "commit": "91fa15336acbd651d65f0df7c3dfaa28446d789a", "dispatch": "ses_wf501bootbodych110referea4214a982ea7", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r10-cc8085af/artifact/body-ch12-93c56f9c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r10-cc8085af/reference.prompt.md": 1.0}, "role": "reference", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- （无）

## Verdicts
- §1 OK — outline-ch12:§构件声明、outline-ch12:§本质 / 大纲原则、fact:fact#F1
- §1.0 OK — outline-ch12:§1.0、outline-ch12:§构件声明
- §1.1 OK — outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — outline-ch12:§1.3、fact:fact#F1、fact:fact#F2
- §1.4 OK — outline-ch12:§1.4、outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — outline-ch12:§2.3、fact:fact#F2

## Probes
- 缺数字: §1.2 I2 — 只写 `sizeof(kinfo.boot_procs) == sizeof(image)`，未给数组条目数（两数组同为 `NR_BOOT_PROCS`，17 项）；要数字得回 param.h。
- 回读: 无强制回读；§2.2 与 §2.3 以 I1/I2/I4 编号索引，跳读者回 §1.2 一跳即可取全名。
- 速查: 三对象、四不变量、两实一示意路径、字段投影四张表齐备，§2.3 五步清单可独立核对。
- 结构判定: 表驱动并逐表回指，未出现要翻三节才能拼出答案的小节。

SUBAGENT WORK END
