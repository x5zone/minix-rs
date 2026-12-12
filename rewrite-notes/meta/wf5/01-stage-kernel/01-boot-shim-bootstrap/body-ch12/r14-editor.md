<!-- wf5 {"body_sha": "9cad5615f8f4104ea06bfe52e5bc42493178e7650ac230e370c011a4771daacb", "commit": "ea05681897273aaaf02945dffcde1f8bd26d1d8e", "dispatch": "ses_wf501bootbodych114editord69a1156aa74", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/artifact/body-ch12-8111fe3b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/editor.prompt.md": 1.0}, "role": "editor", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §2.1 — 两处 `BKL_LOCK()` 锚点指向 `smp.c` 使用点，定义在 `spinlock.h` — 链接改指 `spinlock.h`，与 §2.3 一致 — 依据: outline-ch12:§2.1

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F1, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5, fact:fact#F1
- §2.3 RESOLVED — F-e7fdcb557224 — "三个对象的窗口是：`kinfo`/`kmessages` 从暂存到 `.usermapped`"

## Probes
- 可删句: §1.1 末段「三个对象的产生者与窗口差异已在上文逐项说明，这里只留一条线索：复制先于使用（§1.2 的 I1），字段级对应见 §2.2」——重复上文并提前拆 §1.2，删去后 §1.2 直接承接更紧。
- 回读: §1.4 自检表与 §2.3 清单分工清楚；§2.2 字段表密度最高，但每行有判据与后果，回读 §2.1 时不需要额外术语表。
- 结构判定: Ch1 以三对象/四不变量/三路径收束，Ch2 以两次复制→I4→I2→I3 落地；章首承接与两处小结都在本章角色内，未发现构件功能越界。

SUBAGENT WORK END
