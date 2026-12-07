<!-- wf5 {"body_sha": "319e577ecc601213c1a4d3d7dd709c9c5f465795ae1c72ba0158104ebc455043", "commit": "c66b79959049389fdeb46398203e533072832e53", "dispatch": "ses_wf501bootbodych102refereb4beb54dccd9", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r02-8e6e1077/artifact/body-ch12-46984ef5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r02-8e6e1077/reference.prompt.md": 1.0}, "role": "reference", "round": "r02", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — “这份暂存 `kinfo`不再作为后续依据”中 inline code 与中文间缺空格，与同段“暂存 `kinfo`；”用全角标点的写法不一致 — 补空格为“暂存 `kinfo` 不再作为后续依据”

## Verdicts
- §1 RESOLVED — F-0a59811f61eb — "不取决于跳转指令本身，而取决于跳转之后内核还能不能拿到正确的数据"
- §1.0 OK — §1, §1.0, outline-ch12:§1.0
- §1.1 OK — §1, §1.1, outline-ch12:§1.1
- §1.2 OK — §1, §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — §1, §1.3, outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — §1, §1.4, outline-ch12:§1.4
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — §2, §2.0, outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — §2, §2.1, outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — §2, §2.2, outline-ch12:§2.2, fact:fact#F5
- §2.3 RESOLVED — F-39ea25226a4c — "前两步是 §2.0 的复制，其后三步按 `minix3/minix/kernel/main.c:kmain` 的代码出现顺序排列（I4 → I2 → I3）"

## Probes
- 缺数字: §1.2 — I2 只给 `sizeof(kinfo.boot_procs)==sizeof(image)` 判据式，未给两数组实际元素个数/字节数，读者要定量需翻 param.h 与 table.c
- 回读: §2.2 — 字段表“构造/接收”列需回读 §2.0–§2.1 才定位两次 memcpy 落点，但表内已给 I1/I2/I4 回指，跳转可承受
- 结构判定: §1.3/§1.4/§2.2/§2.3 — 四节各有一页速查表（三架构对照/自检/字段映射/五步清单），效率读者单节内即可定位答案

SUBAGENT WORK END
