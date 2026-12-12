<!-- wf5 {"body_sha": "5690cfe405c333179bc326d4644e4bf6d9c47a9b0335f3d05f2d401d33270084", "commit": "0b8f20ba559f6bd319b32fc0e05d3c1e8b71870c", "dispatch": "ses_wf501bootbodych109refere89bece10a17f", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/artifact/body-ch12-1f9a7801.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/reference.prompt.md": 1.0}, "role": "reference", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则、outline-ch12:§构件声明、fact:fact#F1
- §1.0 OK — outline-ch12:§1.0、fact:fact#F3
- §1.1 OK — outline-ch12:§1.1、fact:fact#F1
- §1.2 RESOLVED — F-eee6628fdcd6 — "[`BOARDVARNAME`](minix3/minix/include/minix/const.h)）由构造侧（产生者，`pre_init`）在交接前写入"
- §1.3 OK — outline-ch12:§1.3、fact:fact#F1
- §1.4 OK — outline-ch12:§1.4、outline-ch12:§Ch1 大纲（理论）
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）、outline-ch12:§2.0
- §2.0 OK — outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — outline-ch12:§2.1、fact:fact#F2
- §2.2 RESOLVED — F-4303cc8a1251 — "未列字段按篇章归属处理：链接布局/ELF/高半归 [02 篇](02-higher-half-kernel.md)"
- §2.3 OK — outline-ch12:§2.3、fact:fact#F2

## Probes
- 缺数字: §1.2 I2 / image[] — 正文只给 `sizeof(kinfo.boot_procs) == sizeof(image)`，未给条目数 `NR_BOOT_PROCS`（= NR_TASKS + LAST_SPECIAL_PROC_NR + 1）与字节数，核对具体数量要回 param.h。
- 回读: §2.3 的「对应不变量」列只写 I1–I4 编号，单独打开本节需回跳 §1.2 才能取到名称与破坏形态；这是索引表的设计（§2.3 开头已声明行序），主线查证不受阻。
- 结构判定: §1.2/§1.4/§2.0/§2.1/§2.2/§2.3 六张表分工清楚（判据、概念自检、两次复制、I4→I2→I3 顺序、字段映射、代码清单）；随机打开 §2.1，I4 的 NULL 链能在一次回跳内定位。

SUBAGENT WORK END
