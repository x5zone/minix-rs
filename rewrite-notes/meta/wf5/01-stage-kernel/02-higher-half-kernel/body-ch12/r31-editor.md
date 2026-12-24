<!-- wf5 {"body_sha": "dc722d45ac56e48d0f3a302894047cfff28063bcb6a5e046a1d370fcd6f2eabc", "commit": "a0787e3e7f5baae72924b80bc922070623b1fdb2", "dispatch": "ses_wf502highebodych131editor98ff433aa9b9", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/artifact/body-ch12-1e248517.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/editor.prompt.md": 1.0}, "role": "editor", "round": "r31", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.0 — 页目录的首次定义写成“存放页表项或大页项的表”，易与页表项（PTE）混淆，且与后文“页目录条目”用词不一致 — 改为“存放页目录项（指向页表或直接映射大页）的表” — 依据: outline-ch12:§1.0
- [P3] §2.3 — 第 298 行括注重复第 251 行已给出的低半临时栈定义（`head.S` 的 `.data` 段里 `load_stack` 到 `load_stack_start` 的 4096 字节） — 删去该括注，保留“只供 `pre_init` 调用期间使用，`pre_init` 返回后不再作为 `kmain` 的栈”即可 — 依据: outline-ch12:§2.3、fact:fact#F3

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§本质 / 大纲原则
- §1.0 OK — 对照 outline-ch12:§1.0、outline-ch12:§构件声明
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、fact:fact#F1、fact:fact#F3
- §1.3 OK — 对照 outline-ch12:§1.0、outline-ch12:§构件声明
- §1.4 OK — 对照 outline-ch12:§1.2、outline-ch12:§构件声明
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:pre
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.4、outline-ch12:§2.3、fact:fact#F2、fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7、fact:fact#F2
- §2.8 OK — 对照 outline-ch12:§2.8、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4

## Probes
- 可删句: §2.5 第 540 行“文件头注释讲的是 text 段常量放在文件开头，好让只读第一个扇区的监视器读到；两处说的不是同一个位置”是旁支考据，删去不影响 `k_initial_stktop` 落段论证。
- 结构判定: Ch1 用四时刻与 J1–J4 建模，Ch2 用必要链接脚本/C/汇编讲清理论，未保留失败对照构件，未命中参考手册化。
- 回读: 从 §1.1 四时刻到 §2.8 小结，J1–J4 的 C 落点与 fact#F1–F4 逐项对应，交叉引用编号均落在现稿小节。
- 取证腔: §2.5 的三处证据表与 §2.4.1 的头文件注释勘误略带勘验口吻，但服务于主线论证，不妨碍阅读。
- 未读懂处: 无；§2.4 的 PSE 先于 PG 与 §2.3 的相对 call 位移推导均可回读源码核实。

SUBAGENT WORK END
